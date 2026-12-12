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
