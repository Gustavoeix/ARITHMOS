"""Install a local copy without replacing an existing Skill."""

import argparse
import shutil
from pathlib import Path

parser = argparse.ArgumentParser()
group = parser.add_mutually_exclusive_group()
group.add_argument("--user", action="store_true")
group.add_argument("--repo", type=Path, default=Path.cwd())
parser.add_argument(
    "--legacy", action="store_true", help="install archived 1.1 workflows"
)
a = parser.parse_args()
root = Path(__file__).resolve().parent.parent
name = "arithmos" if a.legacy else "arithmos-discovery"
src = root / "skills" / name
dst = (Path.home() if a.user else a.repo) / ".agents/skills" / name
if dst.exists():
    parser.error(f"Already present: {dst}. Move it aside manually to update.")
shutil.copytree(src, dst)
for f in src.rglob("*"):
    if f.is_file() and f.read_bytes() != (dst / f.relative_to(src)).read_bytes():
        raise SystemExit("verification failed")
if not a.legacy:
    (dst / "scripts").mkdir(exist_ok=True)
    for file in ("hermes.py", "heuresis.py", "aion.py", "positivity.py"):
        origin = root / "src/arithmos" / file
        installed = dst / "scripts" / file
        shutil.copyfile(origin, installed)
        if installed.read_bytes() != origin.read_bytes():
            raise SystemExit("script verification failed")
print(dst)
