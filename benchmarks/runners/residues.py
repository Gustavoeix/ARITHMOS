"""Isolated experiment with freshly checked training cases and untouched probes."""

import json
from arithmos.ledger import Ledger, Statement, create, advance
from arithmos.periodic import Progression, synthesize
from arithmos.verify import verify
from arithmos.residue_policy import manage, measure, BASE
from arithmos.evolution import configure


def experiment(l):
    members = []
    groups = [(2, 3, 2), (5, 7, 24), (7, 11, 60)]
    for a, b, c in groups:
        for offset in (0, 2):
            t = Progression(kind="progression", a=a, b=b, c=c + offset, step=1)
            p = create(
                Statement(original=t.text(), task=t, source="synthetic training")
            )
            advance(p)
            p["receipts"].append(verify(p))
            key = f"sample-{a}-{offset}"
            l.save(key, p, "train", True)
            members.append(key)
    result = manage(l, "evaluate", members=members)
    manage(l, "promote", result["version"])
    totals = dict(before=0, after=0, checked=0, negative=0)
    for a, b, c in groups:
        for step in (2, 4, 5, 7):
            for value in range(41):
                t = Progression(kind="progression", a=a, b=b, c=value, step=step)
                p = configure(
                    l, create(Statement(original=t.text(), task=t, source="probe"))
                )
                before, old = measure(t, {})
                after, new = measure(t, p["residues"])
                if (
                    before != after
                    or new > old
                    or after != synthesize(t, 0, t.bound(), review=True)
                ):
                    raise ValueError("regression")
                totals["before"] += old
                totals["after"] += new
                totals["checked"] += 1
                totals["negative"] += int(after[1] == "REFUTED")
    rollback = manage(l, "rollback", BASE)
    return dict(
        metric=result["evaluation"]["metric"],
        scope="Synthetic tasks with shared coefficients. Excludes training, audit and Lean costs.",
        splits=result["evaluation"]["totals"],
        probes=totals,
        restored=rollback["active"],
    )


if __name__ == "__main__":
    ledger = Ledger(":memory:")
    try:
        ledger.db.execute("BEGIN")
        print(json.dumps(experiment(ledger), indent=2))
    finally:
        ledger.db.close()
