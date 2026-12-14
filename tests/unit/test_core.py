from arithmos.process import compatibility
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from arithmos.bench import benchmark
from arithmos.ledger import Ledger, Statement, advance, audit, create, graph
from arithmos.mathcore import Formula, fixed_divisor, scan, triage
from arithmos.verify import bundle, verify


def sample(c=[0, 0, 1], m=4, s=1, **kw):
    return create(
        Statement(
            original="α\n  ",
            source="fixture",
            formula=Formula(coeff=c, modulus=m, step=s),
        ),
        **kw,
    )


class TestCore(unittest.TestCase):
    def test_lock(self):
        p = sample()
        p["statement"]["original"] = "α"
        with self.assertRaises(ValueError):
            audit(p)

    def test_domain(self):
        with self.assertRaises(ValueError):
            Formula(coeff=[True], modulus=2)
        with self.assertRaises(ValueError):
            Formula(coeff=[1], modulus=0)
        with self.assertRaises(ValueError):
            Formula(coeff=[1], modulus=2, step=2).audit(1)

    def test_dependency(self):
        p = sample()
        p["claims"] = {
            "A": dict(text="a", dependencies=["target"]),
            "B": dict(text="b", dependencies=["A"]),
        }
        advance(p)
        self.assertEqual(graph(p)["review"], ["A", "B"])
        p["claims"]["A"]["dependencies"] = ["B"]
        with self.assertRaises(ValueError):
            graph(p)
        p["claims"]["A"]["dependencies"] = ["Z"]
        with self.assertRaises(ValueError):
            graph(p)

    def test_bad_proof(self):
        p = sample()
        p["status"] = "LIBRARY_DERIVATION"
        with self.assertRaises(ValueError):
            audit(p)

    def test_missing_premise(self):
        p = sample()
        self.assertFalse(p["triage"]["closed"])
        self.assertEqual(p["triage"]["edges"][3]["missing"], "2 divides n")
        self.assertTrue(sample(s=2)["triage"]["closed"])

    def test_equivalence(self):
        t = sample([0, -1, 1], 2)["triage"]
        self.assertTrue(t["edges"][0]["equivalent"])
        self.assertFalse(t["edges"][2]["equivalent"])
        e = sample([0, 0, 1], 2, 2)["triage"]["edges"][3]
        self.assertTrue(e["forward"])
        self.assertFalse(e["reverse"])

    def test_composition(self):
        p = sample([0, -1, 0, 1], 6)
        advance(p)
        self.assertEqual(p["status"], "LIBRARY_DERIVATION")

    def test_refute(self):
        p = sample()
        advance(p)
        self.assertEqual(p["witness"]["n"], 1)
        p["witness"]["value"] = 5
        with self.assertRaises(ValueError):
            audit(p)

    def test_limits(self):
        p = sample([0, 17], 17, profile="ULTRA_LOW", budget=9)
        self.assertEqual(advance(p), 8)
        self.assertEqual(advance(p), 1)
        with self.assertRaises(ValueError):
            advance(p)

    def test_discover(self):
        p = sample([0, -1, 0, 0, 0, 1], 5, goal="DISCOVER")
        advance(p)
        self.assertEqual(
            fixed_divisor(Formula(coeff=[0, -1, 0, 0, 0, 1], modulus=5))[
                "fixed_divisor"
            ],
            30,
        )
        p = sample([0, -1, 0, 0, 0, 0, 0, 1], 14, goal="DISCOVER")
        advance(p)
        self.assertEqual(p["discovery"]["fixed_divisor"], 42)
        p["discovery"]["fixed_divisor"] = 84
        with self.assertRaises(ValueError):
            audit(p)

    def test_sweep(self):
        for m in range(2, 25):
            for s in (1, 2, 3, 5):
                for c in ([0, -1, 1], [0, 0, 1], [0, -1, 0, 1], [1, -2, 1], [0, 0, 0]):
                    f = Formula(coeff=c, modulus=m, step=s)
                    valid = all(f.audit(i * s) % m == 0 for i in range(m))
                    self.assertEqual(scan(f, 0, m)[1] is None, valid)
                    self.assertEqual(fixed_divisor(f)["fixed_divisor"] % m == 0, valid)
                    if triage(f)["closed"]:
                        self.assertTrue(valid)

    def test_rollback(self):
        l = Ledger(":memory:")
        with l.db:
            l.db.execute("BEGIN IMMEDIATE")
            l.save("a", sample(), "new", True)
        with self.assertRaises(RuntimeError), l.db:
            l.db.execute("BEGIN IMMEDIATE")
            p = l.load("a")
            advance(p)
            l.save("a", p, "test")
            raise RuntimeError
        self.assertEqual(l.load("a")["cursor"], 0)
        l.db.execute("UPDATE history SET hash='bad'")
        with self.assertRaises(ValueError):
            l.load("a")

    def test_bench(self):
        self.assertTrue(all(r["correct"] for r in benchmark()["records"]))

    @unittest.skipUnless(shutil.which("lean"), "Lean unavailable")
    @compatibility()
    def test_lean(self):
        p = sample()
        advance(p)
        self.assertEqual(len(verify(p)["logs"]), 2)

    @compatibility()
    def test_replay(self):
        with tempfile.TemporaryDirectory() as d:
            p = sample()
            advance(p)
            path = Path(d, "out.zip")
            bundle(p, path)
            with zipfile.ZipFile(path) as z:
                z.extractall(d)
            subprocess.run(
                [sys.executable, "-m", "arithmos.cli", "--legacy", "replay", "state.json"],
                cwd=d,
                check=True,
                capture_output=True,
            )

    def test_campaign(self):
        with tempfile.TemporaryDirectory() as d:

            def run(*a):
                return json.loads(
                    subprocess.check_output(
                        [sys.executable, "-m", "arithmos.cli", "--legacy", "--db", d + "/db", *a]
                    )
                )

            for k in ["a", "b"]:
                run("project", "create", k, "--file", "examples/recovery.json")
            run("campaign", "create", "pool", "--members", "a", "b", "--budget", "10")
            run("campaign", "resume", "pool")
            self.assertEqual(run("campaign", "resume", "pool")["remaining"], 0)
            self.assertEqual(run("packet", "b")["tested"], 2)
            self.assertEqual(run("research", "resume", "b")["tested"], 17)
            run("checkpoint", "create", "b")
            run("checkpoint", "restore", "b", "--rev", "3")
            self.assertEqual(
                run("packet", "b")["formula_status"], "RESIDUE_CERTIFICATE"
            )

    def test_literature(self):
        from arithmos.sources import literature

        self.assertEqual(len(literature("hensel")["matches"]), 1)
        self.assertEqual(literature("absent")["status"], "STATUS_UNCERTAIN")
        r = literature("hensel")["matches"][0][0]
        self.assertTrue(
            literature("hensel", [r, dict(r, statement="conflicting")])["conflict"]
        )

    def test_skill(self):
        with tempfile.TemporaryDirectory() as d:
            script = [sys.executable, "install_skill.py", "--legacy", "--repo", d]
            subprocess.run(script, capture_output=True, check=True)
            self.assertNotEqual(
                subprocess.run(script, capture_output=True).returncode, 0
            )
            root = Path(d, ".agents/skills/arithmos")
            self.assertEqual(len(list((root / "references").glob("[0-9][0-9].md"))), 21)
            if shutil.which("arithmos"):
                self.assertIn(
                    "sqlite",
                    json.loads(
                        subprocess.check_output([root / "scripts/run.sh", "doctor"])
                    ),
                )

    @unittest.skipUnless(shutil.which("lean"), "Lean unavailable")
    @compatibility()
    def test_positive(self):
        for p in (
            sample([0, -1, 0, 1], 6),
            sample(s=2),
            sample([0, -1, 0, 0, 0, 0, 0, 1], 14, goal="DISCOVER"),
        ):
            advance(p)
            self.assertTrue(all("sorry" not in log for log in verify(p)["logs"]))

    def test_reject_injected_correspondence(self):
        p = sample()
        p["correspondence"] = "VERIFIED"
        with self.assertRaises(ValueError):
            audit(p)
