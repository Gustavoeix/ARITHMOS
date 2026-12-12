"""Checkpointed Erdős–Straus exploration. Each agent is a deterministic local algorithm."""

import json
from fractions import Fraction
from pathlib import Path

from ...artifacts import store
from ...ledger import digest, encode
from .checker import check, denominators, review
from .egyptian import propose
from .formal import NEXT, source, verify_cover

MOD = 9240
QUESTION = (
    "For every integer n >= 2 do positive integers x,y,z satisfy 4/n = 1/x + 1/y + 1/z?"
)


def initial():
    return {
        "schema": 1,
        "question": QUESTION,
        "state": "READY",
        "queue": [[4, r] for r in range(2, 6)],
        "certificates": [],
        "gaps": [],
        "decisions": [],
        "receipt": None,
        "model_calls": 0,
    }


def tick(p):
    m, r = p["queue"].pop(0)
    attempts = propose(m, r)
    for item in attempts:
        check(m, r, item["polys"])
    if attempts:
        p["certificates"].append(dict(m=m, r=r, **attempts[0]))
        action = attempts[0]["role"]
    elif m in NEXT:
        child = NEXT[m]
        p["queue"].extend([[child, r + m * i] for i in range(child // m)])
        action = "refine"
    else:
        p["gaps"].append(r % MOD)
        action = "unresolved"
    p["decisions"].append(
        {
            "m": m,
            "r": r,
            "action": action,
            "proposals": {row["role"]: digest(row) for row in attempts},
        }
    )
    p["state"] = "PAUSED" if p["queue"] else "DONE"


def audit(p, full=False):
    if p["schema"] != 1 or p["question"] != QUESTION or p["model_calls"] != 0:
        raise ValueError("unknown expedition")
    rows = p["certificates"]
    # Check the partition separately from any proposer.
    covered = review(rows)
    unseen = set(covered["missing"])
    for m, r in p["queue"]:
        if m not in (4, 12, 24, 120, 840, MOD) or not 2 <= r <= m + 1:
            raise ValueError("bad frontier")
        values = set(range(r % m, MOD, m))
        if not values <= unseen:
            raise ValueError("invalid frontier overlap")
        unseen -= values
    if sorted(unseen) != sorted(p["gaps"]):
        raise ValueError("coverage mismatch")
    if len(p["decisions"]) > 11000:
        raise ValueError("invalid decision count")
    if full:
        expected = initial()
        for _ in p["decisions"]:
            if not expected["queue"]:
                raise ValueError("extra decision")
            tick(expected)
        if encode(expected) != encode(dict(p, receipt=None)):
            raise ValueError("trace replay failed")
    if p["receipt"]:
        from ...verify import sha

        if p["queue"] or p["receipt"]["sha256"] != sha(source(rows).encode()):
            raise ValueError("proof binding mismatch")
    return {
        "state": p["state"],
        "processed": len(p["decisions"]),
        "pending": len(p["queue"]),
        "families": len(rows),
        "covered": covered["covered"],
        "modulus": MOD,
        "unresolved": sorted(p["gaps"]),
        "receipt": p["receipt"],
        "scope": "finite search plan, unresolved classes are not counterexamples",
        "model_calls": 0,
    }


def witness(p, n, survey=None):
    if type(n) is not int or not 2 <= n < 10**100:
        raise ValueError("choose n from 2 to 10^100 - 1")
    if survey is not None:
        from math import isqrt

        from .checker import confirm

        confirm(p["certificates"], survey)
        if n > survey["limit"]:
            raise ValueError("outside the supplied survey")
        divisor = next((d for d in range(2, isqrt(n) + 1) if n % d == 0), n)
        for base in (n, divisor):
            for row in p["certificates"] + survey["additional"]:
                k, r = divmod(base - row["r"], row["m"])
                if not r and k >= 0:
                    scale = n // base
                    values = [v * scale for v in denominators(row["polys"], k)]
                    return checked(
                        n,
                        values,
                        "survey",
                        {"m": row["m"], "r": row["r"], "k": k, "scale": scale},
                    )
        return {"n": n, "status": "UNRESOLVED", "scope": "supplied survey only"}
    for row in p["certificates"]:
        q, r = divmod(n - row["r"], row["m"])
        if not r and q >= 0:
            values = denominators(row["polys"], q)
            return checked(
                n, values, "polynomial", {"m": row["m"], "r": row["r"], "k": q}
            )
    if n <= 10**9:
        from .lift import lift

        row = lift(n)
        if row:
            q = (n - row["r"]) // row["m"]
            return checked(n, denominators(row["polys"], q), "lifted polynomial", row)
    # A concrete gap may still have solutions. Search bounded factors of N².
    for x in range(n // 4 + 1, n // 4 + 33):
        d, N = 4 * x - n, n * x
        for e in range(1, 2049):
            if (N + e) % d:
                continue
            y = (N + e) // d
            z, rem = divmod(N * y, e)
            if not rem:
                return checked(n, [x, y, z], "finite factor search", {"e": e})
    return {"n": n, "status": "UNRESOLVED", "scope": "limited search only"}


def checked(n, values, method, details):
    if min(values) < 1 or sum(Fraction(1, x) for x in values) != Fraction(4, n):
        raise ValueError("bad witness")
    return {
        "n": n,
        "denominators": values,
        "method": method,
        "details": details,
        "status": "CHECKED_INSTANCE",
    }


def command(l, a, key):
    name = "@!fractions-" + key
    if a.action == "create":
        with l.db:
            l.db.execute("BEGIN IMMEDIATE")
            p = initial()
            l.save(name, p, "create", True)
        return audit(p)
    if a.action == "run":
        if not 1 <= a.limit <= 10000:
            raise ValueError("case limit 1..10000")
        for _ in range(a.limit):
            with l.db:
                l.db.execute("BEGIN IMMEDIATE")
                p = l.load(name)
                if not p["queue"]:
                    break
                tick(p)
                l.save(name, p, "step")
            if not p["queue"]:
                break
    p = l.load(name)
    info = audit(p, full=a.action in ("audit", "verify", "export", "formalize"))
    if a.action in ("status", "run", "audit"):
        return info
    if a.action == "witness":
        return witness(
            p, a.index, json.loads(Path(a.file).read_bytes()) if a.file else None
        )
    if a.action == "inspect":
        return p
    if p["queue"]:
        raise ValueError("finish search before formal verification or export")
    if a.action in ("survey", "certify", "lift", "frontier"):
        from .checker import confirm
        from .formal import batch_source, compile_twice, lifted_source
        from .lift import frontier, lift, survey

        if a.action == "lift":
            row = lift(a.index)
            if not row:
                return {"status": "UNRESOLVED"}
            src = lifted_source(row)
            receipt = compile_twice(src, "one lifted polynomial family")
            if a.file:
                store(a.file, src.encode())
            return {"family": row, "receipt": receipt}
        if a.action in ("survey", "frontier"):
            result = (frontier if a.action == "frontier" else survey)(p, a.limit)
            report = confirm(p["certificates"], result)
            if a.file:
                store(a.file, (encode(result) + "\n").encode())
            return report
        if not a.file:
            raise ValueError("supply the survey JSON with --file")
        result = json.loads(Path(a.file).read_bytes())
        report = confirm(p["certificates"], result)
        runner = frontier if result.get("strategy") == "prime" else survey
        if encode(result) != encode(runner(p, result["limit"])):
            raise ValueError("survey replay mismatch")
        if not p["receipt"]:
            raise ValueError("verify the base proof first")
        if len(result["additional"]) > 256:
            raise ValueError(
                "reduce survey size to at most 256 families for certification"
            )
        if verify_cover(p["certificates"]) != p["receipt"]:
            raise ValueError("base receipt mismatch")
        batches = []
        for i in range(0, len(result["additional"]), 8):
            src = batch_source(result["additional"][i : i + 8])
            batches.append(compile_twice(src, "lifted polynomial families"))
        return {
            "report": report,
            "batches": batches,
            "base": p["receipt"],
            "survey_hash": digest(result),
        }
    if a.action == "verify":
        receipt = verify_cover(p["certificates"])
        with l.db:
            l.db.execute("BEGIN IMMEDIATE")
            if digest(l.load(name)) != digest(p):
                raise ValueError("stale expedition")
            p["receipt"] = receipt
            l.save(name, p, "verified", False)
        return audit(p)
    if a.action == "formalize":
        src = source(p["certificates"])
        if not a.file:
            return src
        store(a.file, src.encode())
        return {"file": a.file}
    if a.action == "export":
        if not a.file:
            raise ValueError("supply --file for JSON export")
        store(a.file, (encode(p) + "\n").encode())
        return {"file": a.file, "snapshot": digest(p)}
    raise ValueError("unknown expedition action")


def replay(path):
    p = json.loads(Path(path).read_bytes())
    info = audit(p, full=True)
    if p["receipt"] is not None and verify_cover(p["certificates"]) != p["receipt"]:
        raise ValueError("receipt mismatch")
    return info
