# Autonomous investigations

Run doctor first. Use Lean 4.12 on PATH for existing divisibility and witness projects. For maps, identities and power sums set ARITHMOS_LEAN24 to the actual Lean 4.24.0 executable. Keep the same ARITHMOS_DB for all commands in a study. Confirm the user's intended scope. Limit work by cases, time and project count.

    arithmos lab create study --generate 8 --generalize --profile HIGH --budget 500
    arithmos lab run study --duration 10m
    arithmos lab status study

Optional --members IDs includes existing executable jobs. Do not add unrelated private work. The generator explores shifted companion transformations, changes the next sign and translation from the last verified result, and optionally fits a parameter-dependent law. Generated coefficients are conjectures until checked. Retrieve project inspect and report for each candidate. A lab marked DONE means its queue finished. It says nothing about the truth of a conjecture. BLOCKED requires checking decisions, fixing the cause and using lab retry followed by lab run. Use lab pause or lab stop for interruption. No detached execution.

Use a map task to discover a polynomial auxiliary function. Enter first and second as lists of monomials such as {"c":3,"x":1,"y":0}. Each represents c*x^i*y^j with missing exponents zero. Specify source for a telescoping difference and signs [1] if appropriate. Use degree at most 4. Identity tasks accept left and right as arithmetic strings with variables w,x,y,z and operators +, -, *, **. Use the supported grammar only. Never import arbitrary Lean text or scripts.

For controlled improvement use evolution evaluate. Read the complete table of changes, including regressions, before requesting adoption. Promotion is explicit with evolution promote --version DIGEST on the same dataset. It recomputes checks. Roll back with evolution rollback --version baseline-v1. Do not imply speed or token savings from a reduction in template count. Never change an existing project to fit a preferred strategy.

Explain which equation was verified, how the auxiliary polynomial was obtained, and what remains outside the theorem. Separate the novelty of an expression to this run from novelty in the literature. Check prior art before suggesting priority. Cite the exact proof file and logs.
