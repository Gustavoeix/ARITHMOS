"""Offline self-test of a trusted, extracted ARITHMOS distribution."""

import hashlib
import json
import re
import runpy
import sys
import tempfile
from pathlib import Path, PurePosixPath

NAME = "arithmos-discovery"
VERSION = "3.0.2"
ROLES = "analysis aporia axioma computatio elegchos episteme genesis hermes heuresis mnemosyne oikonomia polymath strategos synthesis theoria".split()
SCRIPTS = "aion hermes heuresis positivity health".split()
ENTRY = "SKILL.md"
INDEX = "assets/integrity.json"


def require(value, message):
    if not value:
        raise ValueError(message)


def validate(files, manifest=None):
    expected = {
        ENTRY,
        *("references/" + n + ".md" for n in ROLES),
        *("scripts/" + n + ".py" for n in SCRIPTS),
    }
    require(
        set(files) == expected,
        f"missing or unexpected paths: {sorted(expected.symmetric_difference(files))}",
    )
    if manifest is not None:
        require(
            manifest["name"] == "arithmos-research"
            and manifest["version"] == VERSION
            and manifest["description"].strip()
            and manifest["$schema"]
            == "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
            "invalid plugin identity",
        )
    links = {}
    for path, data in files.items():
        body = data.decode("utf-8")
        require(
            body.strip() and not body.startswith("\ufeff") and "\0" not in body,
            "bad text " + path,
        )
        if path.endswith(".py"):
            compile(body, path, "exec")
            continue
        if path == ENTRY:
            # Deliberately strict subset for this project's two-field front matter.
            require(
                re.match(
                    r"\A---\nname: arithmos-discovery\ndescription: [A-Za-z][A-Za-z0-9 .,()_-]{1,1023}\n---\n",
                    body,
                ),
                "invalid SKILL.md front matter",
            )
            require("ARITHMOS " + VERSION in body, "entry version mismatch")
        links[path] = set()
        for ref in re.findall(r"\]\(([^)]+)\)", body):
            if ref.startswith(("https://", "#")):
                continue
            rel = str(PurePosixPath(path).parent / ref.split("#")[0])
            require(rel in files, "unresolved reference " + rel)
            links[path].add(rel)
    visited = set()

    def visit(key, parents):
        require(key not in parents, "circular reference " + key)
        if key in visited:
            return
        visited.add(key)
        for child in links.get(key, ()):
            visit(child, parents | {key})

    visit(ENTRY, set())
    require(
        visited == expected, "unreachable resources " + str(sorted(expected - visited))
    )
    return {name: hashlib.sha256(data).hexdigest() for name, data in files.items()}


def check(root, case=None, original=None):
    root = Path(root)
    require(root.name == NAME, "wrong Skill folder")
    files = {
        p.relative_to(root).as_posix(): p.read_bytes()
        for p in root.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    }
    index = json.loads(files.pop(INDEX))
    plugin = root.parent.name == "skills" and root.parent.parent.name not in (
        ".agents",
        ".codex",
    )
    meta = (
        json.loads((root.parent.parent / "plugin.json").read_bytes())
        if plugin
        else None
    )
    require(validate(files, meta) == index, "package checksum mismatch")

    # These smoke calls use only temporary state, never research data or network.
    def module(name):
        return runpy.run_path(str(root / "scripts" / (name + ".py")))

    h, a, k, p = map(module, ("hermes", "aion", "heuresis", "positivity"))
    task = dict(kind="positivity", coefficients=[1, -4, 4, 0], depth=1)
    require(p["check"](task, p["attack"](task)), "exact certificate failed")
    require(k["rank"]([])["candidates"] == [], "triage failed")
    problem = dict(
        original=p["statement"](task),
        obstacle="mixed signs",
        sufficient="nonnegative expansion",
    )
    packet = h["start"](problem)
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "test"
        a["control"](path, problem, packet=packet, checkpoints=1)
        saved = a["run"](
            path,
            problem,
            lambda b: dict(
                parent=b["parent"],
                method="direct",
                action="necessary",
                argument="endpoint constraint",
            ),
        )
        require(
            saved == a["load"](path, problem)
            and saved["data"]["reason"] == "checkpoint limit",
            "AION round trip failed",
        )
    result = dict(
        version=VERSION,
        entry=ENTRY,
        distribution="plugin" if plugin else "skill",
        protocols=ROLES,
        executed=[
            "HERMES event",
            "AION checkpoint",
            "HEURESIS empty triage",
            "positivity certificate",
        ],
        dependencies=dict(python=sys.version.split()[0], portable="standard library"),
        host_execution="unconfirmed",
        case="not supplied",
        verified_files=len(index),
    )
    if case is not None:
        require(original, "trusted original required")
        state = a["control"](
            case, json.loads(Path(original).read_bytes()), "Arithmos Persistence Status"
        )["data"]
        result["case"] = dict(
            intent=state["status"],
            phase=state["packet"]["state"]["phase"],
            checkpoints=state["actions"],
            limit=state.get("checkpoint_limit"),
            reason=state["reason"],
        )
    return result


if __name__ == "__main__":
    try:
        print(json.dumps(check(Path(__file__).resolve().parents[1], *sys.argv[1:])))
    except Exception as exc:
        print(json.dumps(dict(error=str(exc), type=type(exc).__name__, ready=False)))
        sys.exit(1)
