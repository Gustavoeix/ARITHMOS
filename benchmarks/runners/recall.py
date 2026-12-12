"""Small deterministic top-one retrieval check. Includes weaker lookalikes."""

import json
from arithmos.ledger import Ledger, Statement, create, advance
from arithmos.mathcore import Formula
from arithmos.modules.mnemosyne import recall

ledger = Ledger(":memory:")
rows = []
try:
    with ledger.db:
        ledger.db.execute("BEGIN")
        for name, coeff, m, step in [
            ("cubic", [0, -1, 0, 1], 6, 1),
            ("restricted", [0, -1, 0, 1], 2, 2),
            ("refutation", [0, 1], 3, 1),
            ("square", [0, 0, 1], 4, 2),
            ("q1", [0, -1, 0, 1], 2, 1),
            ("q2", [0, 1], 2, 1),
            ("q3", [0, 0, 1], 4, 2),
        ]:
            p = create(
                Statement(
                    original=name,
                    source="local fixture",
                    formula=Formula(coeff=coeff, modulus=m, step=step),
                )
            )
            if not name.startswith("q"):
                advance(p)
            ledger.save(name, p, "fixture", True)
    for query, source, relation in [
        ("q1", "cubic", "implies"),
        ("q2", "refutation", "rechecked_counterexample"),
        ("q3", "square", "equivalent"),
    ]:
        best = recall(ledger, query, 1)["matches"][0]
        rows.append(
            dict(
                query=query,
                project=best["project"],
                relation=best["relation"],
                correct=(source, relation) == (best["project"], best["relation"]),
            )
        )
finally:
    ledger.db.close()
print(
    json.dumps(
        dict(
            scope="three fixed modular queries only",
            precision_at_1=sum(r["correct"] for r in rows) / len(rows),
            rows=rows,
        ),
        indent=2,
    )
)
if not all(r["correct"] for r in rows):
    raise SystemExit(1)
