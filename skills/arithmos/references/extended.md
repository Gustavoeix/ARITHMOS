# Advanced workflows

Use exactly one of formula and task. For any other problem, preserve original and source, then pursue manual branches. The supported task objects are listed below. A successful audit applies only to the executable definition.

- {"kind":"prime","a":1,"b":1,"c":41} asks whether an^2+bn+c is prime for every natural n including zero. Try branch synthesize before scanning. A passing finite prefix leaves the goal open.
- {"kind":"squares","target":325} asks whether x^2+y^2=325 for nonnegative integers. Check symmetry and zero.
- {"kind":"power_sum","exponent":5} synthesizes a polynomial for the sum of kth powers over 1 through n with k given by exponent.
- {"kind":"binomial_moment","exponent":3} evaluates the binomially weighted moment, counting zero to the zeroth power as one.
- {"kind":"goldbach"} searches even values from 4. Never infer a general proof from this search.

Use `arithmos research rank ID` for route costs. Choose --strategy FRONTIER for a four-case pilot, SYNTHESIZE for Newton when applicable, ADVERSARIAL for counterexamples or EXHAUSTIVE for enumeration. Default operation is offline. Use literature import for local citations. Explicit metadata lookup requires only a public identifier, for example `arithmos literature fetch ID --provider crossref --query 10.1090/S0025-5718-2013-02787-1`. Never put private text in a lookup. Resolve primary sources yourself. A registry label does not verify a proof.

For model reasoning call `arithmos proof frontier ID --role forward`, then backward, adversary and synthesis as warranted. Follow the returned instruction. Use the active conversation and label its outputs as one model. Never claim four independent reviews. Add proposals with `arithmos branch add ID --claim B --file branch.json`. Use objective, kind (proof, critique, method or hypothesis), strategy, motivation, limitations and author as strings, and parents, claims, assumptions, obligations, evidence and counterevidence as arrays of strings. Use merge with at least two parents. Pruning leaves the original ledger intact. Require claim audit after each deduction. For context use packet ID --claim C, where C is a claim identifier.

For explicitly requested sustained deterministic runs use `arithmos research overnight ID --duration 1h --limit 100`. The limit is additional cases within the project budget. For campaigns replace research with campaign. Never detach by default. Pause or stop using another shell and the same database.

Use `arithmos publish prepare ID --file note.zip` for an internal draft, `arithmos dashboard --file snapshot.html` for the local ledger and `arithmos backup --file copy.sqlite` for a new database copy. Do not publish, submit or run paid external agents. Paired model benchmarks require explicit authorization for model usage and a valid CLI session.
