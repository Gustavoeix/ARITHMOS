"""Run the installed diagnostics with this interpreter."""
import subprocess
import sys

raise SystemExit(subprocess.call([sys.executable, "-m", "arithmos.cli", "doctor"]))
