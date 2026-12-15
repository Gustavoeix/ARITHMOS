"""Deterministic skills-only distribution. No databases, model weights or credentials."""

from pathlib import Path
import json, zipfile, hashlib, sys, runpy, tomllib

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/arithmos-discovery"


def resources():
    health = runpy.run_path(str(SKILL / "scripts/health.py"))
    manifest = json.loads((ROOT / "plugin.json").read_bytes())
    if (
        manifest["version"]
        != tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
    ):
        raise ValueError("version drift")
    files = {
        p.relative_to(SKILL).as_posix(): p.read_bytes()
        for p in [
            SKILL / "SKILL.md",
            *sorted((SKILL / "references").glob("*.md")),
            SKILL / "scripts/health.py",
        ]
    }
    for name in health["SCRIPTS"]:
        if name != "health":
            files[f"scripts/{name}.py"] = (
                ROOT / f"src/arithmos/{name}.py"
            ).read_bytes()
    index = health["validate"](files, manifest)
    files[health["INDEX"]] = json.dumps(index, sort_keys=True).encode()
    return files


def build(dest):
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    files = resources()
    plugin = {
        "plugin.json": (ROOT / "plugin.json").read_bytes(),
        **{"skills/arithmos-discovery/" + k: v for k, v in files.items()},
    }
    catalog = {
        "name": "arithmos-local",
        "plugins": [
            {
                "name": "arithmos-discovery",
                "source": {"source": "local", "path": "./plugins/arithmos-discovery"},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": "Productivity",
            }
        ],
    }
    marketplace = {
        ".agents/plugins/marketplace.json": json.dumps(catalog, indent=2).encode(),
        **{"plugins/arithmos-discovery/" + k: v for k, v in plugin.items()},
    }
    result = {}
    for name, entries in [
        ("plugin", plugin),
        ("marketplace", marketplace),
        ("skill", {"arithmos-discovery/" + k: v for k, v in files.items()}),
    ]:
        path = dest / f"arithmos-3.0-{name}.zip"
        with zipfile.ZipFile(path, "w") as z:
            for k, v in entries.items():
                info = zipfile.ZipInfo(k)
                info.external_attr = 0o100644 << 16
                z.writestr(info, v, compress_type=zipfile.ZIP_DEFLATED)
        with zipfile.ZipFile(path) as z:
            if (
                z.testzip()
                or z.namelist() != list(entries)
                or any(z.read(k) != v for k, v in entries.items())
            ):
                raise ValueError("archive verification failed")
        result[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


if __name__ == "__main__":
    print(
        json.dumps(build(sys.argv[1] if len(sys.argv) > 1 else ROOT / "dist"), indent=2)
    )
