# Reproducible run
From the repository root with the installed environment active, run

    arithmos --db research/projects/demo.sqlite project create cube --file examples/cube.json
    arithmos --db research/projects/demo.sqlite research start cube
    arithmos --db research/projects/demo.sqlite packet cube

Use a fresh ID for a new statement. Profiles set slice limits. A separate project budget bounds the total scan.
