"""Foreground-only scheduling. Each pilot and its budget debit commit together."""

import os
import re
import shutil
import sqlite3
import time
import uuid
from pathlib import Path

from .ledger import advance, graph


def duration(value):
    m = re.fullmatch(r"([1-9][0-9]{0,5})([smh])", value)
    if not m:
        raise ValueError("use s, m or h")
    n = int(m[1]) * {"s": 1, "m": 60, "h": 3600}[m[2]]
    if n > 72 * 3600:
        raise ValueError("72h maximum")
    return n


def score(p):
    t = p["triage"]
    size = t["tractability"].get(
        "cases_to_close", t["tractability"].get("residue_cases")
    )
    left = max(1, size - p["cursor"]) if size else None
    runs = p["runs"]
    cost = sum(r["elapsed_ns"] for r in runs) // max(1, p["cursor"])
    lemmas = sum(v["status"] == "CHECKED" for v in graph(p)["proof_nodes"].values())
    parts = dict(
        closure=8 if t["closed"] else 4 if left and left <= 8 else 0,
        evidence=min(3, lemmas),
        connections=min(2, len(t["significance"].get("related_lemmas", []))),
        cost_penalty=-min(3, cost // 1000000),
        repetition=-min(4, len(runs)),
    )
    return dict(points=sum(parts.values()), factors=parts, ns_per_case=cost)


def choose(l, p):
    q = p["queue"]
    seen = {d["project"] for d in p["decisions"]}
    fresh = next((k for k in q if k not in seen), None)
    if fresh:
        return fresh, dict(policy="pilot")
    if len(p["decisions"]) % p.get("explore_every", 3) == 0:
        return q[0], dict(policy="oldest first")
    if p.get("adaptive"):
        from .modules.metis import rank

        scores = {}
        for key in q:
            job = l.load(key)
            scores[key] = rank(l, key, job, p["remaining"], score(job))
        k = max(q, key=lambda k: scores[k]["points"])
        return k, dict(
            policy="adaptive-v1",
            selected=scores[k],
            alternatives={i: r["points"] for i, r in scores.items()},
        )
    scores = {k: score(l.load(k)) for k in q}
    k = max(q, key=lambda k: scores[k]["points"])
    return k, dict(policy="evidence and cost v1", selected=scores[k])


def migrate(db):
    version = db.execute("PRAGMA user_version").fetchone()[0]
    if version > 1:
        raise ValueError("database from newer version")
    if version == 0:
        db.execute(
            "CREATE TABLE IF NOT EXISTS worker(id TEXT PRIMARY KEY, token TEXT, heartbeat REAL, deadline REAL, state TEXT)"
        )
        db.execute("PRAGMA user_version=1")


def status(db, k):
    r = db.execute(
        "SELECT heartbeat,deadline,state FROM worker WHERE id=?", (k,)
    ).fetchone()
    if not r:
        return None
    return dict(
        heartbeat=r[0],
        deadline=r[1],
        state="STALE" if r[2] == "RUNNING" and time.time() - r[0] > 60 else r[2],
    )


def pause(db, k):
    db.execute(
        "UPDATE worker SET state='CANCELLED' WHERE id=? AND state='RUNNING'", (k,)
    )


def overnight(l, key, a, tick):
    seconds = duration(a.duration)
    if not 1 <= a.limit <= 10000:
        raise ValueError("invalid worker case cap")
    deadline = time.monotonic() + seconds
    token = uuid.uuid4().hex
    db = l.db
    with db:
        db.execute("BEGIN IMMEDIATE")
        prior = status(db, key)
        if prior and prior["state"] == "RUNNING":
            raise ValueError("active lease")
        job = l.load(key)
        if job["state"] not in ("READY", "PAUSED"):
            raise ValueError("terminal job")
        db.execute(
            "INSERT OR REPLACE INTO worker VALUES(?,?,?,?,?)",
            (key, token, time.time(), time.time() + seconds, "RUNNING"),
        )
    used = steps = errors = 0
    reason = "DEADLINE"
    try:
        while time.monotonic() < deadline:
            if used >= a.limit:
                reason = "CASE_CAP"
                break
            if shutil.disk_usage(Path(a.db).absolute().parent).free < 64 * 1024**2:
                reason = "LOW_DISK"
                break
            try:
                with db:
                    db.execute("BEGIN IMMEDIATE")
                    if not db.execute(
                        "SELECT 1 FROM worker WHERE token=? AND state='RUNNING'",
                        (token,),
                    ).fetchone():
                        reason = "CANCELLED"
                        break
                    if time.monotonic() >= deadline:
                        break
                    if key.startswith("@"):
                        a.action = "resume"
                        job = tick(l, a, a.limit - used)
                        debit = job["decisions"][-1]["pilot"]
                    else:
                        job = l.load(key)
                        debit = advance(job, min(256, a.limit - used))
                        l.save(key, job, "overnight")
                    db.execute(
                        "UPDATE worker SET heartbeat=? WHERE token=?",
                        (time.time(), token),
                    )
                used += debit
                steps += 1
                if job["state"] not in ("READY", "PAUSED"):
                    reason = job["state"]
                    break
                time.sleep(0.01)
            except sqlite3.OperationalError as exc:
                if "locked" not in str(exc) or errors >= 2:
                    raise
                errors += 1
                time.sleep(0.1)
    except KeyboardInterrupt:
        reason = "INTERRUPTED"
    except BaseException:
        reason = "FAILED"
        raise
    finally:
        with db:
            db.execute(
                "UPDATE worker SET state=?,heartbeat=? WHERE token=? AND state='RUNNING'",
                (reason, time.time(), token),
            )
    return dict(reason=reason, cases=used, slices=steps, retries=errors, model_calls=0)


def backup(l, path):
    with open(path, "xb"):
        pass
    dest = sqlite3.connect(path)
    try:
        l.db.backup(dest)
        if dest.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise ValueError("backup invalid")
        dest.execute("UPDATE worker SET state='RESTORED' WHERE state='RUNNING'")
        dest.commit()
    finally:
        dest.close()
    return dict(bytes=os.path.getsize(path), path=path)
