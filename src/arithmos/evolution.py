"""Learn only the order of two search templates. Never change proof rules."""

import hashlib
import time
from pathlib import Path

from .invention import MapTask, poly, routes, search
from .ledger import Statement, create, digest
from .verify import verify

KEY = "@!evolution"
BASE = "baseline-v1"


def family(k, sign=-1, shift=0):
    # Translate the fixed point of (x,y) -> (kx-sign*y, x).
    a = [dict(c=k, x=1), dict(c=-sign, y=1)]
    b = [dict(c=1, x=1)]
    if shift:
        if k != 1:
            a.append(dict(c=shift * (1 - k)))
        b.append(dict(c=-shift))
    return MapTask(kind="map", first=a, second=b, degree=2)


def feature(t):
    if not isinstance(t, MapTask) or t.source or len(t.signs) != 2:
        return "other"
    a, b = poly(t.first), poly(t.second)
    if any(i + j > 1 for i, j in set(a) | set(b)):
        return "other"
    det = a.get((1, 0), 0) * b.get((0, 1), 0) - a.get((0, 1), 0) * b.get((1, 0), 0)
    return "negative" if det < 0 else "nonnegative"


def registry(l):
    return (
        l.load(KEY)
        if KEY in l.names()
        else dict(active=BASE, policies={BASE: {}}, proposals={}, history=[])
    )


def configure(l, p):
    t = Statement.model_validate(p["statement"]).task
    from .periodic import Progression

    if isinstance(t, Progression):
        from .residue_policy import attach

        attach(l, p, t)
    if isinstance(t, MapTask):
        state = registry(l)
        version = state["active"]
        p.update(
            preference=state["policies"][version].get(feature(t), 1),
            policy_version=version,
        )
    return p


def fingerprint(t):
    data = t.model_dump()
    for name in ("first", "second", "source"):
        data[name].sort(key=lambda a: (a["x"], a["y"]))
    data["signs"].sort()
    return digest(data)


def training(l):
    tasks = {}
    for key in l.names():
        if key.startswith("@"):
            continue
        p = l.load(key)
        if p["status"] != "AUXILIARY_IDENTITY" or not p["receipts"]:
            continue
        t = Statement.model_validate(p["statement"]).task
        if feature(t) == "other":
            continue
        # A forged ledger receipt alone cannot train the policy.
        tasks[fingerprint(t)] = (key, p, t)
    if not 6 <= len(tasks) <= 64:
        raise ValueError("need 6 to 64 distinct formally checked training maps")
    for k, p, t in tasks.values():
        if verify(p)["proof_sha256"] != p["receipts"][-1]["proof_sha256"]:
            raise ValueError("receipt mismatch")
    return tasks


def assess(l, active):
    tasks = training(l)
    policy = {}
    votes = {}
    for _, p, t in tasks.values():
        values = votes.setdefault(feature(t), [])
        values.append(p["discovery"]["sign"])
    for name, values in votes.items():
        if len(values) >= 3 and sum(values) < 0:
            policy[name] = -1
    rows = []
    # Fixed regression partition excluded from training by task hash.
    validation = [family(k, s, 2) for k in (31, 37, 41, 43) for s in (-1, 1)]
    if any(fingerprint(t) in tasks for t in validation):
        raise ValueError("validation leakage")
    for split, group in [
        ("training", [v[2] for v in tasks.values()]),
        ("validation", validation),
    ]:
        for t in group:
            before, after = [
                search(t, 0, len(routes(t)), rule.get(feature(t), 1))
                for rule in (active, policy)
            ]
            same = before[1:] == after[1:] and after[1] == "AUXILIARY_IDENTITY"
            rows.append(
                dict(
                    split=split,
                    task=fingerprint(t),
                    feature=feature(t),
                    before=before[0],
                    after=after[0],
                    same=same,
                )
            )
    totals = {
        s: {k: sum(r[k] for r in rows if r["split"] == s) for k in ("before", "after")}
        for s in ("training", "validation")
    }
    eligible = all(r["same"] and r["after"] <= r["before"] for r in rows) and all(
        t["after"] < t["before"] for t in totals.values()
    )
    return dict(
        implementation={
            f: hashlib.sha256(Path(__file__).with_name(f).read_bytes()).hexdigest()
            for f in ("evolution.py", "invention.py", "verify.py", "integrity.py")
        },
        policy=policy,
        baseline=active,
        eligible=eligible,
        totals=totals,
        metric="templates attempted",
        trials=rows,
    )


def evolution(l, action, version):
    state = registry(l)
    if action == "status":
        return state
    previous = state["active"]
    if action == "rollback":
        if version not in state["policies"] or version == previous:
            raise ValueError("choose a different prior policy")
        state["active"] = version
    else:
        result = assess(l, state["policies"][previous])
        key = digest(result)
        if action == "evaluate":
            state["proposals"][key] = result
            version = key
        elif action == "promote":
            if (
                key != version
                or state["proposals"].get(key) != result
                or not result["eligible"]
            ):
                raise ValueError("missing approval, regression or stale evaluation")
            state["policies"][key] = result["policy"]
            state["active"] = key
        else:
            raise ValueError("unknown action")
    state["state"] = "POLICY"
    state["history"].append(
        dict(time_ns=time.time_ns(), action=action, previous=previous, version=version)
    )
    l.save(KEY, state, action, KEY not in l.names())
    return dict(
        active=state["active"],
        version=version,
        evaluation=state["proposals"].get(version),
    )


def spawn(l, key, t, profile, parent=None):
    s = Statement(original=t.text(), task=t, source="generated exploration v1")
    p = configure(l, create(s, profile, len(routes(t)), "DISCOVER"))
    p["origin"] = parent
    l.save(key, p, "generated", True)
    return key
