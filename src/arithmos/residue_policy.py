"""Versioned reuse of canonical residues learned from checked progressions."""

from pathlib import Path
from hashlib import sha256
from .ledger import digest, Statement
from .periodic import Progression, synthesize, validate_table
from .verify import verify

KEY = "@!residue-policy"
BASE = "baseline-v1"


def registry(l):
    if KEY in l.names():
        return l.load(KEY)
    return dict(
        state="POLICY", active=BASE, policies={BASE: {}}, proposals={}, history=[]
    )


def group(t):
    return f"{t.a},{t.b}"


def attach(l, p, t):
    state = registry(l)
    version = state["active"]
    table = state["policies"][version].get(group(t))
    if table:
        validate_table(t, table)
        p.update(residues=table, residue_version=version)


def measure(t, table):
    metrics = {"calls": 0}
    result = synthesize(t, 0, t.bound(), table=table, metrics=metrics)
    return result, metrics["calls"]


def evaluate(l, members, active):
    if not 2 <= len(members) <= 32 or len(set(members)) != len(members):
        raise ValueError("choose 2 to 32 distinct verified progressions")
    tasks = {}
    policy = {k: dict(v) for k, v in active.items()}
    sources = {}
    for key in sorted(members):
        p = l.load(key)
        t = Statement.model_validate(p["statement"]).task
        if (
            not isinstance(t, Progression)
            or p["status"] != "PERIODIC_WITNESSES"
            or not p["receipts"]
        ):
            raise ValueError("verified positive progression required")
        fingerprint = digest(t.model_dump())
        if fingerprint in tasks:
            raise ValueError("duplicate training task")
        tasks[fingerprint] = t
        if verify(p)["proof_sha256"] != p["receipts"][-1]["proof_sha256"]:
            raise ValueError("proof changed")
        sources[key] = digest(p)
        table = policy.setdefault(group(t), {})
        proof = p["discovery"]
        for w in proof["bases"] + [proof["slope"]]:
            table[str(t.a * w["x"] % t.b)] = w["x"]
        validate_table(t, table)
    validation = {}
    for t in tasks.values():
        for c in (0, 1, 17, 97, 499, 997):
            for step in (1, 3):
                case = Progression(kind="progression", a=t.a, b=t.b, c=c, step=step)
                fingerprint = digest(case.model_dump())
                if fingerprint not in tasks:
                    validation[fingerprint] = case
    totals = {}
    eligible = True
    for split, cases in (("training", tasks), ("validation", validation)):
        before = after = 0
        for case in cases.values():
            baseline, old = measure(case, active.get(group(case), {}))
            candidate, new = measure(case, policy[group(case)])
            oracle = synthesize(case, 0, case.bound(), review=True)
            if baseline != candidate or candidate != oracle or new > old:
                eligible = False
            before += old
            after += new
        totals[split] = dict(count=len(cases), before=before, after=after)
        eligible = eligible and after < before
    return dict(
        policy=policy,
        sources=sources,
        totals=totals,
        eligible=eligible,
        metric="fallback linear solves during synthesis",
        validation=sorted(validation),
        implementation={
            f: sha256(Path(__file__).with_name(f).read_bytes()).hexdigest()
            for f in (
                "residue_policy.py",
                "periodic.py",
                "linear.py",
                "domains.py",
                "verify.py",
                "integrity.py",
            )
        },
    )


def manage(l, action, version="", members=()):
    state = registry(l)
    old = state["active"]
    if action == "status":
        return state
    if action == "rollback":
        if version not in state["policies"] or version == old:
            raise ValueError("choose prior policy")
        state["active"] = version
    elif action in ("evaluate", "promote"):
        if action == "promote":
            if version not in state["proposals"]:
                raise ValueError("unknown evaluation")
            members = list(state["proposals"][version]["sources"])
        result = evaluate(l, members, state["policies"][old])
        result["previous"] = old
        key = digest(result)
        if action == "evaluate":
            version = key
            state["proposals"][key] = result
        else:
            if (
                key != version
                or not result["eligible"]
                or state["proposals"][key] != result
            ):
                raise ValueError("stale evaluation or regression")
            state["policies"][key] = result["policy"]
            state["active"] = key
    else:
        raise ValueError("unknown action")
    state["history"].append(dict(action=action, previous=old, version=version))
    l.save(KEY, state, action, KEY not in l.names())
    return dict(
        active=state["active"],
        version=version,
        evaluation=state["proposals"].get(version),
    )
