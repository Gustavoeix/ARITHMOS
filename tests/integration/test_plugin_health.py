import json
import importlib
import pkgutil
import runpy
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from arithmos import modules

ROOT = Path(__file__).resolve().parents[2]


class Health(unittest.TestCase):
    def setUp(self):
        self.build = runpy.run_path(str(ROOT / "scripts/package_v2.py"))
        self.health = runpy.run_path(
            str(ROOT / "skills/arithmos-discovery/scripts/health.py")
        )
        self.meta = json.loads((ROOT / "plugin.json").read_bytes())
        self.files = self.build["resources"]()
        self.files.pop("assets/integrity.json")

    def test_missing_wrong_case_invalid_yaml_or_encoding(self):
        validate = self.health["validate"]
        original = self.files.pop("SKILL.md")
        for key, body in [
            ("skill.md", original),
            ("SKILL.md", b"\xef\xbb\xbf" + original),
            ("SKILL.md", b"\xff"),
            ("SKILL.md", original.replace(b"name:", b"wrong:")),
            ("SKILL.md", original.replace(b"strategos.md", b"Strategos.md")),
            ("SKILL.md", original.replace(b"hermes.md", b"../hermes.md")),
        ]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate({**self.files, key: body}, self.meta)

    def test_cycle_and_incomplete_bundle(self):
        validate = self.health["validate"]
        for wrong in [dict(version="2.0.0"), dict(name="other"), dict(description="")]:
            with self.assertRaises(ValueError):
                validate(self.files, dict(self.meta, **wrong))
        self.files["references/strategos.md"] += b"\n[Self](strategos.md)"
        with self.assertRaisesRegex(ValueError, "circular"):
            validate(self.files)
        del self.files["scripts/aion.py"]
        with self.assertRaisesRegex(ValueError, "missing"):
            validate(self.files)

    def test_distributions(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for file in self.build["build"](root):
                name = file.split("-")[-1][:-4]
                dest = root / name
                with zipfile.ZipFile(root / file) as archive:
                    archive.extractall(dest)
                (script,) = dest.rglob("health.py")

                def run(*args):
                    return subprocess.run(
                        [sys.executable, "-I", "-S", script, *args],
                        cwd=dest,
                        capture_output=True,
                        text=True,
                    )

                r = run()
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                report = json.loads(r.stdout)
                self.assertEqual(
                    report["distribution"], "skill" if name == "skill" else "plugin"
                )
                self.assertEqual(report["version"], self.meta["version"])
                self.assertEqual(len(report["protocols"]), 15)
                self.assertEqual(report["host_execution"], "unconfirmed")
                self.assertNotEqual(run("missing", "original").returncode, 0)
                a = script.with_name("aion.py")
                a.write_bytes(a.read_bytes() + b"\n# unexpected change")
                broken = run()
                self.assertNotEqual(broken.returncode, 0)
                self.assertIn("checksum", broken.stdout)

    def test_module_exports(self):
        found = []
        for item in pkgutil.iter_modules(modules.__path__):
            if item.ispkg:
                mod = importlib.import_module("arithmos.modules." + item.name)
                found.append(item.name)
                for name in mod.__all__:
                    self.assertTrue(hasattr(mod, name), name)
        self.assertEqual(len(found), 20)

    def test_chatgpt_entry_isolation(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self.build["build"](root)
            with (
                zipfile.ZipFile(root / "arithmos-3.0-plugin.zip") as full,
                zipfile.ZipFile(root / "diagnostics/entry-only.zip") as minimal,
            ):
                entry = "skills/arithmos-discovery/SKILL.md"
                self.assertEqual(minimal.namelist(), ["plugin.json", entry])
                self.assertEqual(full.read("plugin.json"), minimal.read("plugin.json"))
                self.assertNotEqual(self.meta["name"], "arithmos-discovery")
                self.assertIn(b"CEDAR-6P9", minimal.read(entry))
                self.assertIn(b"LIME-8K4", full.read(entry))
                self.assertNotIn(b"STRATEGOS-302-7Q", full.read(entry))
                self.assertIn(
                    b"STRATEGOS-302-7Q",
                    full.read("skills/arithmos-discovery/references/strategos.md"),
                )
                self.assertTrue(minimal.read(entry).isascii())
                self.assertTrue(full.read(entry).isascii())
                self.assertNotIn(b"](", minimal.read(entry))
            with zipfile.ZipFile(root / "arithmos-3.0-marketplace.zip") as z:
                spec = json.loads(z.read(".agents/plugins/marketplace.json"))[
                    "plugins"
                ][0]
                self.assertEqual(spec["name"], self.meta["name"])
                base = spec["source"]["path"].removeprefix("./")
                self.assertEqual(json.loads(z.read(base + "/plugin.json")), self.meta)
                self.assertIn(base + "/" + entry, z.namelist())

    def test_manual_edition(self):
        with tempfile.TemporaryDirectory() as td:
            self.build["build"](td)
            guide = Path(td, "ARITHMOS-ChatGPT.md").read_bytes()
            self.assertIn(b"MANUAL", guide)
            self.assertNotIn(b"](references/", guide)
            for name, data in self.files.items():
                if name.startswith("references/"):
                    self.assertIn(data, guide)
