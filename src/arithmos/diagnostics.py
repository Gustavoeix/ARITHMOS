"""Capability detection without installing dependencies or invoking models."""

import os
import platform
import shutil
import sqlite3
import sys
import tempfile
from importlib.util import find_spec
from pathlib import Path


def inspect(db):
    path = Path(db).resolve()
    fatal = []
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent):
            pass
        writable = True
    except OSError:
        fatal.append("database directory not writable")
        writable = False
    try:
        conn = (
            sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
            if path.exists()
            else sqlite3.connect(":memory:")
        )
        try:
            if conn.execute("PRAGMA quick_check").fetchone()[0] != "ok":
                fatal.append("database integrity")
        finally:
            conn.close()
    except sqlite3.Error:
        fatal.append("SQLite unavailable or database invalid")
    roots = [Path.cwd(), *Path.cwd().parents, Path.home()]
    skills = [
        str(root / ".agents/skills/arithmos")
        for root in roots
        if (root / ".agents/skills/arithmos/SKILL.md").is_file()
    ]
    available = None
    try:
        available = (
            int(
                next(
                    x
                    for x in Path("/proc/meminfo").read_text().splitlines()
                    if x.startswith("MemAvailable:")
                ).split()[1]
            )
            * 1024
        )
    except (OSError, StopIteration):
        pass
    return dict(
        python=sys.version,
        os=platform.system(),
        architecture=platform.machine(),
        logical_cpus=os.cpu_count(),
        host_memory_available_bytes=available,
        sqlite=sqlite3.sqlite_version,
        database_exists=path.exists(),
        workspace_writable=writable,
        mandatory_failures=fatal,
        lean=shutil.which("lean"),
        lean24=shutil.which(os.environ.get("ARITHMOS_LEAN24", "lean-4.24.0")),
        lake=shutil.which("lake"),
        mathlib_checkout=(Path(".lake/packages/mathlib/Mathlib").is_dir()),
        optional_python={
            k: find_spec(k) is not None for k in ("sympy", "numpy", "mpmath")
        },
        codex=shutil.which("codex"),
        skills=skills,
        free_bytes=shutil.disk_usage(".").free,
        pdflatex=shutil.which("pdflatex"),
        dashboard="static HTML; browser required",
        model="active conversation or explicit paired trials; CLI authentication not probed",
        network="opt-in literature fetch or paired Codex trials",
    )
