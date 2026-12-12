Use project IDs containing letters, digits, underscores and hyphens. From a trusted working directory run these commands after replacing the sample JSON with the actual question.

    echo '{"original":"Does 4 divide every natural square?","source":"example","domain":"Nat","quantifiers":"forall","formula":{"coeff":[0,0,1],"modulus":4,"step":1}}' > question.json
    arithmos project create q --file question.json --goal REFUTE --profile ULTRA_LOW --budget 8
    arithmos literature search q
    arithmos implication search q
    arithmos research start q
    arithmos packet q
    arithmos claim audit q
    arithmos verify q
    arithmos checkpoint create q
    arithmos report q
    arithmos export q --file q.zip

Coefficients are constant first. step restricts n to natural multiples of step including zero. Omit formula for manual research. For PAUSED jobs use research resume q. For a note use claim add q --claim note1 --file note.json with {"text":"...","dependencies":["target"],"obligations":["..."],"source":"..."}. Only list real dependencies.

### Recompute claim evidence
Run `arithmos claim review q` to compare source wording and canonical text, then inspect each claim's receipt, evidence and fingerprint. For a full replacement JSON document run

    arithmos claim revise q --claim note1 --file revised.json --expected FINGERPRINT

Use the latest fingerprint for note1. Preserve every required dependency and assumption. The command reports affected descendants and their previous and current status. Stale edits, cycles and changes to existing formulas are rejected. Use a fresh ID for an alternative formula. Free-text evidence is a citation only. CHECKED applies to the encoded claim. Verify wording independently.

### Cross-project memory and literature
Use `arithmos memory recall q --memory-limit 5` for structural matches. Use `arithmos packet q --memory-limit 3` to include them alongside project context. The optional limit is 1–20. The lookup reads the latest audited snapshot of each local project. It returns project identifiers, hashes, status and task or polynomial relations. A counterexample is evaluated again on the target. A match never changes proof status. Treat identical task families as analogies. Context byte counts cover the original context field only.

Use `arithmos literature history --provider arxiv --query 1709.08026` for offline observations. Explicit literature fetch saves successful responses for reuse over 24 hours. The first access migrates the last known response per URL. Earlier overwritten records cannot be recovered. Review changed metadata before citing. Changes alone cannot establish a mathematical contradiction.

### Linear Diophantine problems
    arithmos project create family --file examples/linear_family.json
    arithmos research start family
    arithmos verify family
    arithmos report family

Use examples/linear.json for a single right-hand side. Inputs have positive coefficients up to 10000, constant from zero through 9999 and optional family step from 1 through 9999. Both tasks consume one solver case. Each coefficient equation is audited with at most 10000 candidate values. Lean 4.12 checks the generated theorem separately. NO_AFFINE_TEMPLATE leaves other solution forms open.

### Indexed memory and adaptive campaigns

    arithmos memory reindex
    arithmos memory search --query "equações diofantinas" --memory-limit 5
    arithmos campaign create pool --members a b --budget 60 --adaptive
    arithmos campaign overnight pool --limit 20 --duration 1m
    arithmos campaign status pool

Use existing project IDs for a and b. The first lookup builds a local SQLite index. Subsequent lookups refresh projects touched by ledger writes. Reindex after external repairs. Search requires all recognized topics and ignores unknown words. It supports a small English and Portuguese vocabulary for primality, sums of squares, Goldbach, Diophantine equations, identities, binomial moments, powers, invariants and divisibility. Topic matches are hints only.

The adaptive option applies at campaign creation. Each new project gets up to two pilot cases. After pilots, periodic oldest-first turns still apply. Other turns favor affordable work and nearby rechecked counterexamples. The decision record reports the estimate and source when used. The engine still evaluates each case from the cursor. Budgets count solver cases. Indexing, auditing, ranking and verification take additional time.

### Periodic witnesses

    arithmos project create parity --file examples/parity.json
    arithmos research start parity
    arithmos project extend parity --child split
    arithmos research start split
    arithmos project witness split --index 101
    arithmos verify split

The parent asks for one affine pair. After NO_AFFINE_TEMPLATE, extend creates a distinct question about existence for every natural index. It records the original project ID and statement hash. The child may use different formulas on each residue class. The example gives x=50 and y=1 at index 101. Witness evaluation reads an audited solution and accepts up to 100 decimal digits. Use verify separately for Lean 4.12 verification.

Direct task input uses {"kind":"progression","a":2,"b":3,"c":2,"step":1}. Positive a and b are at most 16, c ranges from 0 to 1000, and step ranges from 1 to 100. Each case checks one base and a possible jump. A low budget can leave the project unresolved. REFUTED records an impossible index and right-hand side under discovery.

### Controlled residue reuse

    arithmos residues evaluate --members first second
    arithmos residues status
    arithmos residues promote --version HASH
    arithmos residues rollback --version baseline-v1

Supply 2–32 distinct successful progression projects with Lean receipts. Evaluation reruns Lean and records a proposal. Review the totals and eligibility before explicitly promoting its version hash. Promotion repeats evaluation and rejects changed evidence, changed code or regressions. Use status to inspect earlier versions. Rollback changes the default for future projects. Existing projects retain their own tables and can be replayed offline. The original map policy uses the separate evolution commands.

### Erdős–Straus expedition
Use a new ID for this built-in question. Run `arithmos expedition create study`, then `arithmos expedition run study --limit 28` for a pilot. Check status and resume with `arithmos expedition run study`. Run `arithmos expedition audit study` for deterministic replay and `arithmos expedition verify study` for the Lean proof with explicit exceptions. Use `arithmos expedition frontier study --limit 1000000 --file prime.json` for a finite prime survey and `arithmos expedition certify study --file prime.json` to check every generated family. Treat finite coverage and infinite polynomial families separately. The repository guide EXPEDICAO.md describes the evidence and remaining limits.

### Kernel proofs and synthesis
Use arithmos kernel verify --file examples/kernel.json for an explicit proof. Use arithmos method synthesize --file examples/bounds.json for typed search and arithmos method replay --file evidence/composition/bounds.json to verify archived proposals without running models. Only method cooperate accepts two trusted GGUF paths with --weights. See METODOS.md for syntax, runtime and scope. A conditional proof cannot establish its assumptions. Search exhaustion leaves the claim unresolved.

### Exact computations and research dialogue
Run `arithmos project create k4 --file examples/trees.json` followed by `arithmos research start k4`. Inspect discovery.answer. EXACT_RESULT records a computation. Use `arithmos method discuss --file examples/dialogue.json --weights first.gguf second.gguf` to check proposed polynomial lemmas. See MATEMATICA.md for bounds, limitations and the opt-in holdout protocol.

### Inductive research graphs
Use `arithmos orbit search --file examples/triangle.json --output graph.json`, then `arithmos orbit replay --file graph.json` and `arithmos orbit verify --file graph.json`. Supply a successful prior graph with `--reuse` during search. See INVESTIGACAO.md for scope and Mathlib setup. Distinguish algebraic closure from a compiler receipt.
