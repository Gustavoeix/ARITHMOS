# HERMES

Transfer compact progress.

## Activation
A host change or resume.

## Input
Original HERMES envelope and new mathematical contribution.

## Method
Keep the source envelope unchanged. Return only the JSON array of deltas described below, or a conventional candidate if no envelope was supplied.

## Output
Ordered delta referencing the trusted parent.

## Completion
The receiver can reconstruct the state without importing executable instructions.

## Returning a candidate

Copy the exact envelope sha256 into parent. Do not invent hashes or token counts. Use a single event per return if local code is unavailable. Replace the explanatory string with the complete conventional argument. Use counterexample for a decisive witness. Only reference established fact IDs from the packet. If subordinate obligations remain, return establish for the active leaf first.

```json
[{"parent":"COPY_SHA256","action":"proof","method":"direct","argument":"Complete argument with hypotheses, dependencies and conclusion","depends":[]}]
```

Methods are direct, contradiction, induction, descent, invariant, algebra, analysis, combinatorics, construction and refutation. Actions are reduce (add name and sufficient), establish (set focus to a leaf ID), necessary, failed, pivot (add change), proof or counterexample. A pivot requires a different method. To produce a new envelope with Python use `python scripts/hermes.py parent.json delta.json`. Codex applies the delta to its own retained parent. Neither a hash nor a returned assertion confers proof status.

When reviewing an existing CANDIDATE, an objection reopens the target. Send one event containing exactly action `challenge`, parent and argument describing the defect. A returned free-text proof remains provisional. Only an independently reconstructed argument can be certified by the automatic engine.

## Frontier changes

For reduce include a reason identifying the new operation enabled by the lift. For equivalence include name, sufficient and reverse. For simplify include name, sufficient and measure with name, integer before and strictly smaller nonnegative after. For eliminate supply family and remaining. Use exclude only with an argument ruling out the entire specified method family. Keep the original target. After review use pivot at the same focus with a different method and change.

## Conventional review outside deterministic backends

With standard Python use scripts/hermes.py start problem.json or context packet.json. A problem needs original, obstacle, sufficient and optional assumptions and references as lists. Do not invent a task schema. Preserve the parent on the receiving side.

Use scripts/hermes.py review candidate.json problem.json review.json. The separate review object contains parent (candidate SHA), reviewer (identify a sequential pass honestly), fidelity, attack, resolution, translation (proposed definitions and correspondence), gaps (array) and dependencies (map). Give a note per fact ID and per assumption:0, reference:0, etc. Record any unresolved issue in gaps to reopen theory. Otherwise use scripts/hermes.py handoff reviewed.json problem.json review.json. The result is a manual formalization brief. It never authorizes compilation, signs an identity or certifies prose.
