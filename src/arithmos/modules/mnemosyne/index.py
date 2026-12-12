"""Derived, rebuildable structural keys. The ledger remains authoritative."""

from contextlib import contextmanager
from math import isqrt
from .concepts import describe
from arithmos.ledger import graph, digest
from arithmos.mathcore import Formula


@contextmanager
def snapshot(db):
    db.execute("SAVEPOINT mnemosyne")
    try:
        yield
    except BaseException:
        db.execute("ROLLBACK TO mnemosyne")
        raise
    finally:
        db.execute("RELEASE mnemosyne")


def features(p):
    for concept in describe(p):
        yield "concept:" + concept
    task = p["statement"].get("task")
    if task:
        yield "task:" + task["kind"]
    for name, node in graph(p)["proof_nodes"].items():
        raw = p["statement"] if name == "target" else p["claims"][name]
        if not raw.get("formula"):
            continue
        f = Formula.model_validate(raw["formula"])
        yield "poly:" + digest(f.coeff)
        if node["status"] == "REFUTED":
            yield "refuted"
        if node["status"] == "CHECKED":
            for i in range(1, isqrt(f.modulus) + 1):
                if f.modulus % i == 0:
                    for m in {i, f.modulus // i}:
                        if m > 1:
                            yield "mod:" + str(m)


def refresh(ledger, rebuild=False):
    db = ledger.db
    first = not db.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='memory_keys_v1'"
    ).fetchone()
    db.execute(
        "CREATE TABLE IF NOT EXISTS memory_keys_v1(feature TEXT,project TEXT,PRIMARY KEY(feature,project))"
    )
    db.execute(
        "CREATE INDEX IF NOT EXISTS memory_project_v1 ON memory_keys_v1(project)"
    )
    db.execute("CREATE TABLE IF NOT EXISTS memory_dirty_v1(project TEXT PRIMARY KEY)")
    for event, rows in (
        ("INSERT", ["NEW"]),
        ("UPDATE", ["OLD", "NEW"]),
        ("DELETE", ["OLD"]),
    ):
        body = "".join(
            f"INSERT OR IGNORE INTO memory_dirty_v1 VALUES ({row}.id);" for row in rows
        )
        db.execute(
            f"CREATE TRIGGER IF NOT EXISTS memory_{event}_v1 AFTER {event} ON history BEGIN {body} END"
        )
    if first or rebuild:
        db.execute("DELETE FROM memory_keys_v1")
        db.execute(
            "INSERT OR IGNORE INTO memory_dirty_v1 SELECT DISTINCT id FROM history"
        )
    count = 0
    for (key,) in db.execute(
        "SELECT project FROM memory_dirty_v1 WHERE project NOT LIKE '@%'"
    ).fetchall():
        db.execute("DELETE FROM memory_keys_v1 WHERE project=?", (key,))
        if db.execute("SELECT 1 FROM history WHERE id=? LIMIT 1", (key,)).fetchone():
            tags = set(features(ledger.load(key)))
            db.executemany(
                "INSERT INTO memory_keys_v1 VALUES(?,?)", ((tag, key) for tag in tags)
            )
            count += 1
    db.execute("DELETE FROM memory_dirty_v1")
    return count


def reindex(ledger):
    with snapshot(ledger.db):
        return dict(indexed=refresh(ledger, True), schema=1)


def shortlist(ledger, target):
    refresh(ledger)
    if target.task:
        tags = ["task:" + target.task.kind]
    elif target.formula:
        tags = [
            "poly:" + digest(target.formula.coeff),
            "mod:" + str(target.formula.modulus),
            "refuted",
        ]
    else:
        return []
    marks = ",".join("?" for _ in tags)
    return [
        k
        for (k,) in ledger.db.execute(
            f"SELECT DISTINCT project FROM memory_keys_v1 WHERE feature IN ({marks}) ORDER BY project",
            tags,
        )
    ]
