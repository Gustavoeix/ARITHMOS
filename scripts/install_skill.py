"""Install a local copy without replacing an existing Skill."""

import argparse
import shutil
from pathlib import Path

parser = argparse.ArgumentParser()
group = parser.add_mutually_exclusive_group()
group.add_argument("--user", action="store_true")
group.add_argument("--repo", type=Path, default=Path.cwd())
a = parser.parse_args()
src = Path(__file__).resolve().parent.parent / "skills/arithmos"
dst = (Path.home() if a.user else a.repo) / ".agents/skills/arithmos"
if dst.exists():
    parser.error(f"Already present: {dst}. Move it aside manually to update.")
shutil.copytree(src, dst)
for f in src.rglob("*"):
    if f.is_file() and f.read_bytes() != (dst / f.relative_to(src)).read_bytes():
        raise SystemExit("verification failed")
print(dst)
