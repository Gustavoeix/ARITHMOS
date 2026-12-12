"""Campaign ranking with explicit cost and cross-project evidence."""

from arithmos.strategies import decision
from arithmos.modules.mnemosyne import recall


def rank(ledger, key, job, remaining, baseline):
    estimate = decision(job)["ranking"][0]["cases"]
    cursor = job["cursor"]
    available = min(remaining, job["budget"] - cursor)
    left = None if estimate is None else max(0, estimate - cursor)
    source = None
    f = job["statement"]["formula"]
    if f:
        for hit in recall(ledger, key, 20)["matches"]:
            if hit["relation"] != "rechecked_counterexample":
                continue
            distance = hit["witness"]["n"] // f["step"] + 1 - cursor
            if distance > 0 and (left is None or distance < left):
                source = dict(
                    project=hit["project"], node=hit["node"], snapshot=hit["snapshot"]
                )
                left = distance
    affordable = left is not None and left <= available
    factors = dict(
        baseline=baseline["points"],
        within_budget=5 if affordable else 0,
        next_slice=4 if affordable and left <= 8 else 0,
        witness=4 if affordable and source else 0,
    )
    return dict(
        points=sum(factors.values()),
        factors=factors,
        available=available,
        estimated_cases=left,
        source=source,
        baseline=baseline,
    )
