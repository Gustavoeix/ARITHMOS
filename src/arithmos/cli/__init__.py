import argparse
import json
import os
import re
import sqlite3
import subprocess
import sys
from pathlib import Path

from ..core import DEFAULT_PROFILE
from ..artifacts import coverage
from ..bench import benchmark
from ..branches import ROLES, Proposal, change, frontier, synthesize
from ..context import compile_packet, prior
from ..diagnostics import inspect
from ..evolution import configure, evolution
from ..lab import laboratory
from ..ledger import (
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
from ..providers import Citation, fetch
from ..publication import article, dashboard
from ..scheduler import backup, choose, migrate, overnight, pause, status
from ..strategies import REGISTRY, decision, traces
from ..verify import bundle, formal, report, verify

FAMILIES = {
    "orbit": "search replay verify source",
    "holdout": "seal run",
    "kernel": "verify source replay",
    "method": "synthesize cooperate discuss replay",
    "expedition": "create run status inspect audit verify formalize witness export replay survey certify lift frontier",
    "lab": "create run status retry pause stop",
    "residues": "evaluate promote rollback status",
    "evolution": "evaluate promote rollback status",
    "project": "create list inspect extend witness",
    "research": "overnight start status pause resume stop rank",
    "claim": "add inspect audit review revise",
    "experiment": "run list inspect coverage",
    "proof": "search audit verify frontier",
    "branch": "add merge pause resume prune list synthesize",
    "counterexample": "search",
    "literature": "search fetch import history",
    "memory": "recall reindex search",
    "novelty": "check",
    "problem": "status discover",
    "equivalence": "search",
    "implication": "search",
    "checkpoint": "create list restore",
    "publish": "prepare",
    "campaign": "overnight create status pause resume stop",
}
SINGLE = [
    "init",
    "backup",
    "dashboard",
    "doctor",
    "config",
    "strategies",
    "benchmark",
    "paired",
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


def packet(p, claim=""):
    return dict(
        sha256=p["lock"],
        goal=p["goal"],
        strategy=p.get("strategy", "AUTO"),
        state=p["state"],
        formula_status=p["status"],
        correspondence=p["correspondence"],
        tested=p["cursor"],
        remaining=p["budget"] - p["cursor"],
        witness=p["witness"],
        pending_claims=len(graph(p)["unresolved"]),
        novelty="UNKNOWN",
        next_step="review evidence"
        if p["state"] in ("DONE", "EXHAUSTED", "STOPPED")
        else "bounded investigation",
    )


def campaign(l, a, cap=8):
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
            job = l.load(name(i))
            if not job["triage"] or job["goal"] not in (
                "AUTO",
                "SOLVE",
                "REFUTE",
                "DISCOVER",
            ):
                raise ValueError("requires formula")
        if not 1 <= a.explore_every <= 20:
            raise ValueError("exploration interval")
        p = dict(
            adaptive=getattr(a, "adaptive", False),
            explore_every=a.explore_every,
            queue=ids,
            remaining=a.budget,
            state="READY",
            decisions=[],
        )
        l.save(k, p, "create", True)
        return p
    p = l.load(k)
    if a.action == "status":
        return p | dict(worker=status(l.db, k))
    if p["state"] in ("STOPPED", "DONE", "EXHAUSTED"):
        raise ValueError("terminal")
    if a.action == "resume":
        i, reason = choose(l, p)
        p["queue"].remove(i)
        job = l.load(i)
        used = 0
        if job["state"] in ("READY", "PAUSED"):
            size = 2 if p.get("adaptive") and reason["policy"] == "pilot" else 8
            used = advance(job, min(size, cap, p["remaining"]))
            l.save(i, job, "campaign " + k)
        p["remaining"] -= used
        if job["state"] == "PAUSED":
            p["queue"].append(i)
        p["decisions"].append(
            dict(project=i, pilot=used, reason=reason, result=job["state"])
        )
        p["state"] = (
            "DONE"
            if not p["queue"]
            else "EXHAUSTED"
            if not p["remaining"]
            else "PAUSED"
        )
    else:
        pause(l.db, k)
        p["state"] = {"stop": "STOPPED", "pause": "PAUSED"}[a.action]
    l.save(k, p, a.action)
    return p


def execute(a):
    c = a.command
    if c == "orbit":
        from ..modules.polymath.orbit import investigate, replay
        from ..modules.theoretica.orbit import certify, mathlib
        from ..artifacts import store

        def load_graph(path):
            if not path or Path(path).stat().st_size > 1048576:
                raise ValueError("supply JSON up to 1 MiB")
            return json.loads(Path(path).read_bytes())

        doc = load_graph(a.file)
        if a.action == "search":
            result = investigate(doc, load_graph(a.reuse) if a.reuse else None)
        else:
            result = replay(doc)
            if a.action != "replay":
                source = result["lean"]
                if not source:
                    raise ValueError("no inductive proof to formalize")
                if a.action == "verify":
                    result = certify(source, a.mathlib)
                else:
                    result = mathlib(source) if a.mathlib else source
        if a.output:
            store(
                a.output,
                (result if isinstance(result, str) else encode(result) + "\n").encode(),
            )
        return result
    if c == "holdout":
        from ..holdout import seal, evaluate
        from ..artifacts import store

        if a.action == "seal":
            result = seal(a.limit)
        else:
            if not a.file or Path(a.file).stat().st_size > 8192:
                raise ValueError("supply manifest --file")
            result = evaluate(
                json.loads(Path(a.file).read_bytes()), a.model, a.sympy_python
            )
        if a.output:
            store(a.output, (encode(result) + "\n").encode())
        return result
    if c in ("kernel", "method"):
        from ..modules.axioma.kernel import source, verify_term
        from ..modules.genesis.composition import certify, search
        from ..modules.polymath.cooperation import cooperate, replay_methods
        from ..artifacts import store

        if not a.file or Path(a.file).stat().st_size > 262144:
            raise ValueError("supply --file up to 256 KiB")
        doc = json.loads(Path(a.file).read_bytes())
        if c == "method":
            if a.action == "discuss":
                from ..modules.polymath.dialogue import discuss

                result = discuss(doc, a.weights or [])
            elif a.action == "replay":
                result = replay_methods(doc)
            elif a.action == "synthesize":
                result = dict(certify(doc, search(doc, a.limit)), problem=doc)
            else:
                result = cooperate(doc, a.weights or [], a.limit)
        elif a.action == "source":
            result = source(doc)
        elif a.action == "verify":
            result = dict(document=doc, receipt=verify_term(doc))
        else:
            result = verify_term(doc["document"])
            if result != doc["receipt"]:
                raise ValueError("kernel receipt mismatch")
        if a.output:
            store(
                a.output,
                (
                    (result if isinstance(result, str) else encode(result)) + "\n"
                ).encode(),
            )
        return result
    if c == "expedition" and a.action == "replay":
        from ..modules.polymath.expedition import replay

        return replay(a.id)
    if c == "paired":
        from ..trials import paired

        return paired(a.model, a.limit)
    if c == "benchmark":
        return benchmark()
    if c == "doctor":
        return inspect(a.db)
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
        migrate(l.db)
    if c == "expedition":
        from ..modules.polymath.expedition import command

        return command(l, a, name(a.id))
    if c == "backup":
        return backup(l, a.file)
    if c == "lab" and a.action == "run":
        return overnight(l, "@!lab-" + name(a.id), a, laboratory)
    if a.action == "overnight":
        return overnight(l, ("@" if c == "campaign" else "") + name(a.id), a, campaign)
    with l.db:
        l.db.execute("BEGIN IMMEDIATE")
        if c == "strategies":
            return traces(l)
        if c == "dashboard":
            return dashboard(l, a.file)
        if c == "init":
            return dict(database=a.db, schema=1)
        if c == "lab":
            name(a.id)
            return laboratory(l, a)
        if c == "residues":
            from ..residue_policy import manage

            return manage(l, a.action, a.version, [name(i) for i in a.members or []])
        if c == "evolution":
            return evolution(l, a.action, a.version)
        if c == "campaign":
            return campaign(l, a)
        op = c + " " + a.action if c in FAMILIES else c
        if op == "project list":
            return l.names()
        if op == "problem discover":
            return [
                dict(
                    project=i,
                    lock=d["lock"],
                    original=d["statement"]["original"],
                    result=d["status"],
                )
                for i in l.names()
                if not i.startswith("@")
                and a.query.casefold()
                in (d := l.load(i))["statement"]["original"].casefold()
            ]
        if op == "memory search":
            from ..modules.mnemosyne import search

            return search(
                l, a.query, a.memory_limit if a.memory_limit is not None else 5
            )
        if op == "memory reindex":
            from ..modules.mnemosyne import reindex

            return reindex(l)
        if op == "literature history":
            from ..modules.episteme import history

            return history(l.db, a.provider, a.query)
        k = name(a.id)
        if op == "project create":
            p = create(
                Statement.model_validate_json(Path(a.file).read_bytes()),
                a.profile,
                a.budget,
                a.goal,
                a.strategy,
            )
            configure(l, p)
            l.save(k, p, op, True)
            return packet(p)
        p = l.load(k)
        t = p["triage"]
        if op == "project witness":
            from ..periodic import evaluate_progression

            return evaluate_progression(p, a.index)
        if op == "project extend":
            from ..periodic import Progression

            if p["status"] != "NO_AFFINE_TEMPLATE":
                raise ValueError("requires a failed affine template")
            task = Progression.model_validate(
                {**p["statement"]["task"], "kind": "progression"}
            )
            child = name(a.child)
            statement = Statement(
                original=task.text(),
                task=task,
                source=f"Relaxed affine constraint from {k} lock {p['lock']}",
            )
            new = create(statement, a.profile, a.budget, "DISCOVER")
            configure(l, new)
            l.save(child, new, op, True)
            return packet(new)
        if op == "proof frontier":
            return frontier(p, a.role)
        if op == "branch list":
            return p.get("branches", {})
        if c == "branch":
            b = (
                synthesize(p)
                if a.action == "synthesize"
                else Proposal.model_validate_json(Path(a.file).read_bytes())
                if a.action in ("add", "merge")
                else None
            )
            item = change(
                p, "add" if a.action == "synthesize" else a.action, name(a.claim), b
            )
            l.save(k, p, op)
            return item
        if op == "literature search":
            return prior(p, a.query)
        if op in ("literature fetch", "literature import"):
            record = (
                fetch(l.db, a.provider, a.query)
                if op.endswith("fetch")
                else Citation.model_validate_json(
                    Path(a.file).read_bytes()
                ).model_dump()
            )
            refs = p.setdefault(
                "failures" if "unavailable" in record else "sources", []
            )
            if record not in refs:
                if len(refs) >= 100:
                    raise ValueError("source cap")
                refs.append(record)
                l.save(k, p, op)
            return record
        if op == "novelty check":
            return dict(novelty="UNKNOWN", assessment=prior(p), local=t)
        if op in ("memory recall", "packet"):
            from ..modules.mnemosyne import recall

            if op == "memory recall":
                return recall(l, k, a.memory_limit if a.memory_limit is not None else 5)
            result = packet(p) | compile_packet(p, a.claim)
            if a.memory_limit is not None:
                result["memory"] = recall(l, k, a.memory_limit)
            return result
        if op == "research rank":
            if not t:
                raise ValueError("manual assessment required")
            return dict(
                policy=decision(p),
                cost=t["tractability"],
                significance=t["significance"],
                novelty=t["novelty"],
            )
        if op == "equivalence search":
            return [e for e in (t or {}).get("edges", []) if e["equivalent"]]
        if op == "project inspect":
            return p
        if op == "research status":
            return packet(p) | dict(worker=status(l.db, k))
        if op == "problem status":
            return dict(
                literature=prior(p),
                executable=p["status"],
                correspondence=p["correspondence"],
            )
        if op == "implication search":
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
        elif op in ("claim review", "claim revise"):
            from ..review import review, revise

            if op == "claim review":
                return review(p)
            p, changes = revise(
                p,
                name(a.claim),
                a.expected,
                Claim.model_validate_json(Path(a.file).read_bytes()),
            )
            l.save(k, p, op)
            return changes
        elif op == "claim inspect":
            return p["claims"][a.claim]
        elif op in ("claim audit", "proof audit"):
            return graph(p)
        elif op == "experiment coverage":
            return coverage(p["runs"])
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
            pause(l.db, k)
            p["state"] = "PAUSED" if a.action == "pause" else "STOPPED"
        elif op in ("verify", "proof verify"):
            p["receipts"].append(verify(p))
            l.save(k, p, op)
            return p["receipts"][-1]
        elif op == "formalize":
            return formal(p)
        elif op == "publish prepare":
            return (
                dict(sha256=bundle(p, a.file, True), human_approval_required=True)
                if a.file
                else article(p)
            )
        elif op == "report":
            return report(p)
        elif op == "export":
            return dict(sha256=bundle(p, a.file))
        else:
            raise ValueError(op)
        l.save(k, p, op)
        return packet(p)


def main():
    from ..discovery import main as run
    return run()

def legacy(argv):
    parser = argparse.ArgumentParser(
        description="ARITHMOS 2.0 • compatibility CLI (1.1)",
        epilog=" | ".join(k + " " + v for k, v in FAMILIES.items()),
    )
    parser.add_argument("--db", default=os.getenv("ARITHMOS_DB", "arithmos.sqlite"))
    parser.add_argument("command", choices=list(FAMILIES) + SINGLE)
    parser.add_argument("args", nargs="*", help="[action] [project ID or replay path]")
    parser.add_argument("--reuse", help="previous orbit graph")
    parser.add_argument("--mathlib", action="store_true")
    parser.add_argument("--file", default="", help="input JSON or new export ZIP")
    parser.add_argument("--claim", default="")
    parser.add_argument("--child", default="")
    parser.add_argument("--index", type=int, help="natural index for project witness")
    parser.add_argument("--memory-limit", type=int)
    parser.add_argument("--expected", help="claim fingerprint from claim review")
    parser.add_argument("--role", choices=ROLES, default="forward")
    parser.add_argument(
        "--provider", choices=["arxiv", "crossref", "erdos"], default="arxiv"
    )
    parser.add_argument("--members", nargs="+")
    parser.add_argument("--budget", type=int, default=100, help="total scan cases")
    parser.add_argument(
        "--limit", type=int, default=10000, help="maximum cases this turn"
    )
    parser.add_argument("--profile", choices=PROFILES, default=DEFAULT_PROFILE)
    parser.add_argument("--goal", default="AUTO")
    parser.add_argument("--strategy", choices=REGISTRY, default="AUTO")
    parser.add_argument("--rev", type=int, default=1)
    parser.add_argument("--query", default="", help="offline literature keywords")
    parser.add_argument(
        "--duration", default="1h", help="foreground time cap, at most 72h"
    )
    parser.add_argument(
        "--adaptive",
        action="store_true",
        help="rank campaign members using audited matches and remaining budget",
    )
    parser.add_argument("--explore-every", type=int, default=3)
    parser.add_argument("--sympy-python", default=sys.executable)
    parser.add_argument("--model", help="explicit Codex model for paired trials only")
    parser.add_argument("--generalize", action="store_true")
    parser.add_argument("--generate", type=int, default=0)
    parser.add_argument("--version", default="")
    parser.add_argument("--output", help="new file for kernel or method results")
    parser.add_argument("--weights", nargs=2, help="two trusted local GGUF files")
    a = parser.parse_args(argv)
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
