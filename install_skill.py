"""Compatibility entry point for previous installation instructions."""

import runpy
from pathlib import Path

runpy.run_path(
    str(Path(__file__).parent / "scripts/install_skill.py"), run_name="__main__"
)
