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
if a.legacy:
    shutil.copytree(src, dst)
    for f in src.rglob("*"):
        if f.is_file() and f.read_bytes() != (dst / f.relative_to(src)).read_bytes():
            raise SystemExit("verification failed")
else:
    import runpy

    files = runpy.run_path(str(root / "scripts/package_v2.py"))["resources"]()
    dst.mkdir(parents=True)
    for relative, data in files.items():
        file = dst / relative
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(data)
        if file.read_bytes() != data:
            raise SystemExit("verification failed")
print(dst)
