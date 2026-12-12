import argparse
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

from .bench import benchmark
from .ledger import (
    PROFILES,
    Claim,
    Ledger,
    Statement,
    advance,
    audit,
    create,
    encode,
    graph,
)
from .sources import literature
from .verify import bundle, formal, report, verify

FAMILIES = {
    "project": "create list inspect",
    "research": "start status pause resume stop rank",
    "claim": "add inspect audit",
    "experiment": "run list inspect",
    "proof": "search audit verify",
    "counterexample": "search",
    "literature": "search",
    "novelty": "check",
    "problem": "status discover",
    "equivalence": "search",
    "implication": "search",
    "checkpoint": "create list restore",
    "publish": "prepare",
    "campaign": "create status pause resume stop",
}
SINGLE = [
    "init",
    "doctor",
    "config",
    "benchmark",
    "formalize",
    "verify",
    "report",
    "export",
    "replay",
    "packet",
]


def name(k):
    if not re.fullmatch("[A-Za-z0-9_-]{1,64}", k):
        raise ValueError("invalid identifier")
    return k


def packet(p):
    return dict(
        sha256=p["lock"],
        goal=p["goal"],
        state=p["state"],
        formula_status=p["status"],
        correspondence=p["correspondence"],
        tested=p["cursor"],
        remaining=p["budget"] - p["cursor"],
        witness=p["witness"],
        pending_claims=len(p["claims"]),
        novelty="UNKNOWN",
        next_step="review evidence"
        if p["state"] in ("DONE", "EXHAUSTED", "STOPPED")
        else "bounded investigation",
    )


def campaign(l, a):
    k = "@" + name(a.id)
    if a.action == "create":
        ids = a.members
        if (
            not ids
            or len(set(ids)) != len(ids)
            or len(ids) > 32
            or not 1 <= a.budget <= 10000
        ):
            raise ValueError("invalid campaign")
        for i in ids:
            if not l.load(name(i))["triage"]:
                raise ValueError("requires formula")
        p = dict(queue=ids, remaining=a.budget, state="READY", decisions=[])
        l.save(k, p, "create", True)
        return p
    p = l.load(k)
    if a.action == "status":
        return p
    if p["state"] in ("STOPPED", "DONE", "EXHAUSTED"):
        raise ValueError("terminal")
    if a.action == "resume":
        i = p["queue"].pop(0)
        job = l.load(i)
        used = 0
        if job["state"] in ("READY", "PAUSED"):
            used = advance(job, min(8, p["remaining"]))
            l.save(i, job, "campaign " + k)
        p["remaining"] -= used
        if job["state"] == "PAUSED":
            p["queue"].append(i)
        p["decisions"].append(
            dict(project=i, pilot=used, reason="round robin", result=job["state"])
        )
        p["state"] = (
            "DONE"
            if not p["queue"]
            else "EXHAUSTED"
            if not p["remaining"]
            else "PAUSED"
        )
    else:
        p["state"] = {"stop": "STOPPED", "pause": "PAUSED"}[a.action]
    l.save(k, p, a.action)
    return p


def execute(a):
    c = a.command
    if c == "benchmark":
        return benchmark()
    if c == "doctor":
        return dict(
            python=sys.version,
            sqlite=sqlite3.sqlite_version,
            lean=shutil.which("lean"),
            codex=shutil.which("codex"),
            free_bytes=shutil.disk_usage(".").free,
            model="active conversation only",
            network="offline",
        )
    if c == "config":
        return PROFILES
    if c == "replay":
        p = json.loads(Path(a.id).read_text())
        audit(p)
        if p["receipts"]:
            fresh = verify(p)
            for r in p["receipts"]:
                for field in (
                    "proof_sha256",
                    "formal_sha256",
                    "statement",
                    "logs",
                    "kernel",
                ):
                    if fresh[field] != r[field]:
                        raise ValueError("receipt mismatch")
        return packet(p)
    l = Ledger(a.db)
    with l.db:
        l.db.execute("BEGIN IMMEDIATE")
        if c == "init":
            return dict(database=a.db, schema=1)
        if c == "campaign":
            return campaign(l, a)
        op = c + " " + a.action if c in FAMILIES else c
        if op == "project list":
            return l.names()
        k = name(a.id)
        if op == "project create":
            p = create(
                Statement.model_validate_json(Path(a.file).read_bytes()),
                a.profile,
                a.budget,
                a.goal,
            )
            l.save(k, p, op, True)
            return packet(p)
        p = l.load(k)
        t = p["triage"]
        if op == "literature search":
            return literature(a.query)
        if op == "research rank":
            if not t:
                raise ValueError("manual assessment required")
            return dict(
                cost=t["tractability"],
                significance=t["significance"],
                novelty=t["novelty"],
            )
        if op == "equivalence search":
            return [e for e in (t or {}).get("edges", []) if e["equivalent"]]
        if op == "project inspect":
            return p
        if op in ("packet", "research status"):
            return packet(p)
        if op in (
            "problem status",
            "problem discover",
            "implication search",
            "novelty check",
        ):
            if not t:
                raise ValueError("UNAVAILABLE: formula required for local search")
            return t
        if op == "checkpoint list":
            return [
                dict(rev=i, event=e["event"], time=e["time_ns"])
                for i, e in enumerate(l.history(k), 1)
            ]
        if op == "checkpoint restore":
            old = l.load(k, a.rev)
            if old["cursor"] != p["cursor"] or p["state"] == "STOPPED":
                raise ValueError("cannot roll back consumed work or stopped jobs")
            p = old
        elif op == "checkpoint create":
            pass
        elif op == "claim add":
            cid = name(a.claim)
            if cid == "target" or cid in p["claims"]:
                raise ValueError("reserved or duplicate claim")
            p["claims"][cid] = Claim.model_validate_json(
                Path(a.file).read_bytes()
            ).model_dump()
        elif op == "claim inspect":
            return p["claims"][a.claim]
        elif op in ("claim audit", "proof audit"):
            return graph(p)
        elif op in ("experiment list", "experiment inspect"):
            return p["runs"]
        elif op in (
            "research start",
            "research resume",
            "experiment run",
            "counterexample search",
            "proof search",
        ):
            if op == "research start" and p["state"] != "READY":
                raise ValueError("use resume")
            advance(p, a.limit, op in ("experiment run", "counterexample search"))
        elif op in ("research pause", "research stop"):
            if p["state"] not in ("PAUSED", "READY"):
                raise ValueError("terminal")
            p["state"] = "PAUSED" if a.action == "pause" else "STOPPED"
        elif op in ("verify", "proof verify"):
            p["receipts"].append(verify(p))
            l.save(k, p, op)
            return p["receipts"][-1]
        elif op == "formalize":
            return formal(p)
        elif op in ("report", "publish prepare"):
            return report(p)
        elif op == "export":
            return dict(sha256=bundle(p, a.file))
        else:
            raise ValueError(op)
        l.save(k, p, op)
        return packet(p)


def main():
    parser = argparse.ArgumentParser(
        description="ARITHMOS 1.1 • local research",
        epilog=" | ".join(k + " " + v for k, v in FAMILIES.items()),
    )
    parser.add_argument("--db", default=os.getenv("ARITHMOS_DB", "arithmos.sqlite"))
    parser.add_argument("command", choices=list(FAMILIES) + SINGLE)
    parser.add_argument("args", nargs="*", help="[action] [project ID or replay path]")
    parser.add_argument("--file", default="", help="input JSON or new export ZIP")
    parser.add_argument("--claim", default="")
    parser.add_argument("--members", nargs="+")
    parser.add_argument("--budget", type=int, default=100, help="total scan cases")
    parser.add_argument(
        "--limit", type=int, default=10000, help="maximum cases this turn"
    )
    parser.add_argument("--profile", choices=PROFILES, default="LOW")
    parser.add_argument("--goal", default="AUTO")
    parser.add_argument("--rev", type=int, default=1)
    parser.add_argument("--query", default="", help="offline literature keywords")
    a = parser.parse_args()
    a.action = ""
    if a.command in FAMILIES:
        if not a.args or a.args[0] not in FAMILIES[a.command].split():
            parser.error(FAMILIES[a.command])
        a.action = a.args.pop(0)
    if len(a.args) > 1:
        parser.error("unexpected arguments")
    a.id = next(iter(a.args), "")
    try:
        r = execute(a)
        print(r if isinstance(r, str) else encode(r))
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        sqlite3.Error,
        subprocess.SubprocessError,
    ) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
