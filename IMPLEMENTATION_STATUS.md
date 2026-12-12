# Engineering checkpoint • ARITHMOS 1.1

**PARTIALLY_IMPLEMENTED**. A bounded research system is available. Full architecture and general autonomous discovery acceptance remain open. No claim of mathematical novelty or model improvement.

## IMPLEMENTED_AND_TESTED
New project, no pre-existing source modified. The complete created-file list is in FILES.txt. Main groups are arithmos/ (engine, CLI, verification and benchmarks), skills/arithmos/ (21 protocols, instructions and launcher), install_skill.py, examples/, tests/, evidence/, packaging, documentation and CI. Design and ownership appear in ARCHITECTURE_DECISIONS.md.

Installed a wheel in a clean Python 3.12.14 virtual environment on Linux. Executed the local Skill launcher, install verification and refusal to overwrite. Twenty unittest cases passed including 460 combinations of polynomials, moduli and steps, tampering, cycle rejection, interrupted rollback, restart, scan caps, missing premises, conflict preservation, campaign allocation, Lean compilation and replay. See evidence/tests.txt. A first composition test failed because coefficient matching missed equal polynomial functions modulo two. Checking complete bridge residues repaired it.

Generated and replayed all three bundles in separate directories after SHA-256 validation. Lean 4.12.0 compiled each generated theorem twice per verification. No independent kernel. The square refutation uses n=1 and no axioms. The positive proofs use propext and Quot.sound. Six divides n³−n by combining divisors two and three. Fourteen divides n⁷−n. Eight Newton coefficients give fixed divisor 42 by exact arithmetic. The latter method is documented in Prasad, Rajkumar and Reddy, A Survey on Fixed Divisors, Theorem 2.1. These are known fixtures. Human correspondence review remains required.

Both direct arithmetic and triage plus scanning got all six labeled answers correct in 20 repeats each. Summed timing was 233031 ns direct and 3044386 ns with triage. These tiny in-process fixtures favor direct computation. No held-out or statistical inference. Timings exclude installation, persistence and Lean.

## IMPLEMENTED_NOT_TESTED
Hosted CI, user-level installation and Windows via WSL. Codex automatic Skill selection was not exercised. The CLI launcher was executed directly.

## BLOCKED and UNAVAILABLE
The mandatory matched Codex comparison is BLOCKED by absent controlled paired sessions and unavailable token telemetry. Independent proof kernels and general automatic semantic correspondence are UNAVAILABLE. The active conversation provides reasoning. There is no background language model.

## PARTIALLY_IMPLEMENTED and PLANNED
See SECURITY.md for filesystem trust, resource limits and lack of sandboxing. Snapshots grow with history. Typed validation covers principal inputs only. Local literature contains three background records and five checked fixtures, without broad retrieval, freshness management or reliable novelty ranking. CLI discovery and status views share triage. Claims remain unresolved notes. Campaigns are serial and require explicit resume. Some goals require dedicated commands. Lean positive generation is capped at modulus 32 and may time out. Proof receipts cover generated formulas only. No formal proof of fixed-divisor maximality.

Next work in order
1. Expand statement correspondence review, typed receipts, claim evidence transitions and graph invalidation tests.
2. Add a versioned provider cache with freshness, conflict and precision benchmarks. Expand beyond polynomials.
3. Replace full-history scans with verified incremental checkpoints, add hard resource isolation and adaptive campaign scoring.
4. Run paired held-out model trials under matched budgets when authorized telemetry exists. Defer automated strategy changes, dashboard and advanced publication until then.
