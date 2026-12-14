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
