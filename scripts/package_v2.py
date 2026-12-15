"""Deterministic skills-only distribution. No databases, model weights or credentials."""

from pathlib import Path
import re, json, zipfile, hashlib, sys, runpy, tomllib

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


def write_zip(path, entries):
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


def write_alternatives(dest, files, manifest):
    # Same identity as the full plugin. Test separately in an isolated install.
    folder = dest / "diagnostics"
    folder.mkdir(exist_ok=True)
    probe = b"""---
name: arithmos-discovery
description: Test ARITHMOS CHECK entry access only.
---

For ARITHMOS CHECK return the entry marker CEDAR-6P9. This is a loader test only.
No research tools, persistence or supporting files are bundled. Do not start work.
"""
    write_zip(
        folder / "entry-only.zip",
        {"plugin.json": manifest, "skills/arithmos-discovery/SKILL.md": probe},
    )
    # Self-contained conversational edition. No dependency on any Skill reader.
    entry = files["SKILL.md"].decode()
    research = entry[entry.index("## Deep research") : entry.index("Use [AION]")]
    research = re.sub(r"\[([^]]+)\]\(references/[^)]+\)", r"\1", research)
    version = json.loads(manifest)["version"]
    guide = (
        f"""# ARITHMOS {version} - conversation edition

Use only when explicitly requested by the user. This document contains instructions
for the active model, not an installed plugin. ARITHMOS CHECK reports MANUAL,
marker PAPER-4X2. Do not start an investigation on a diagnostic request.
No scripts are included. Mentions of scripts, external tools, file storage and
native continuation in the reference sections are conditional. Never claim
that reading this document activates those capabilities. Use the user's language.
Use STRATEGOS for Persistence and keep an explicit checkpoint in the chat.
Do not generate Lean during discovery. Read only the relevant sections below.

"""
        + research
    )
    for name, data in files.items():
        if name.startswith("references/"):
            guide += "\n\n" + data.decode()
    (dest / "ARITHMOS-ChatGPT.md").write_bytes(guide.encode())


def build(dest):
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    files = resources()
    plugin = {
        "plugin.json": (ROOT / "plugin.json").read_bytes(),
        **{"skills/arithmos-discovery/" + k: v for k, v in files.items()},
    }
    identity = json.loads(plugin["plugin.json"])["name"]
    catalog = {
        "name": "arithmos-local",
        "plugins": [
            {
                "name": identity,
                "source": {"source": "local", "path": "./plugins/" + identity},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": "Productivity",
            }
        ],
    }
    marketplace = {
        ".agents/plugins/marketplace.json": json.dumps(catalog, indent=2).encode(),
        **{"plugins/" + identity + "/" + k: v for k, v in plugin.items()},
    }
    result = {}
    for name, entries in [
        ("plugin", plugin),
        ("marketplace", marketplace),
        ("skill", {"arithmos-discovery/" + k: v for k, v in files.items()}),
    ]:
        path = dest / f"arithmos-3.0-{name}.zip"
        write_zip(path, entries)
        result[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    write_alternatives(dest, files, plugin["plugin.json"])
    return result


if __name__ == "__main__":
    print(
        json.dumps(build(sys.argv[1] if len(sys.argv) > 1 else ROOT / "dist"), indent=2)
    )
