"""Deterministic comparison on a deliberately short campaign and a mixed ledger."""

import json
from types import SimpleNamespace
from unittest.mock import patch
from arithmos.cli import campaign
from arithmos.ledger import Ledger, Statement, create, advance
from arithmos.modules.mnemosyne import recall, reindex


def add(l, key, coeff=None, m=101, task=None, run=False):
    f = dict(coeff=coeff, modulus=m) if coeff else None
    p = create(
        Statement(original=key, source="fixture", task=task, formula=f),
        strategy="EXHAUSTIVE",
    )
    if run:
        advance(p)
    l.save(key, p, "create", True)


def sample(adaptive):
    l = Ledger(":memory:")
    try:
        l.db.execute("BEGIN")
        add(l, "slow", [0, 101])
        add(l, "fast", [0, 2, -3, 1])
        add(l, "prior", [0, 2, -3, 1], 103, run=True)
        args = SimpleNamespace(
            action="create",
            id="pilot",
            members=["slow", "fast"],
            budget=6,
            explore_every=3,
            adaptive=adaptive,
        )
        result = campaign(l, args)
        args.action = "resume"
        while result["state"] in ("READY", "PAUSED"):
            result = campaign(l, args)
        return dict(
            cases=6 - result["remaining"],
            order=[r["project"] for r in result["decisions"]],
            completed=[k for k in args.members if l.load(k)["state"] == "DONE"],
        )
    finally:
        l.db.close()


def retrieval():
    l = Ledger(":memory:")
    try:
        l.db.execute("BEGIN")
        add(l, "target", [0, 1], 2)
        add(l, "counterexample", [0, 1], 3, run=True)
        for i in range(100):
            add(l, "other" + str(i), task=dict(kind="squares", target=i))
        initial = reindex(l)
        counts = {}
        results = []
        for indexed in (False, True):
            with patch.object(l, "load", wraps=l.load) as log:
                results.append(recall(l, "target", indexed=indexed))
                counts["warm_index" if indexed else "full_scan"] = log.call_count
        if results[0] != results[1] or not results[0]["matches"]:
            raise ValueError("recall mismatch")
        return dict(initial_build=initial["indexed"], loads=counts, equal=True)
    finally:
        l.db.close()


print(
    json.dumps(
        dict(
            scope="Synthetic fixtures only. Initial build excluded from warm lookup.",
            retrieval=retrieval(),
            baseline=sample(False),
            adaptive=sample(True),
        ),
        indent=2,
    )
)
