# Local checks
Install with python -m pip install -e . and run

    python -m unittest discover -s tests -v
    python benchmarks/runners/run.py
    cd lean
    lake build

The six files under configs mirror the installed profiles in src/arithmos/core. Update both copies together and run the regression suite. Use the integration suite to check exported replay scripts.
