import graphlib
import hashlib
import json
import sqlite3
import time

from pydantic import BaseModel, ConfigDict, Field

from .mathcore import Formula, fixed_divisor, scan, triage

PROFILES = dict(ULTRA_LOW=8, LOW=32, BALANCED=128, HIGH=512, MAXIMUM=10000)


def encode(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def digest(x):
    return hashlib.sha256(encode(x).encode()).hexdigest()


class Statement(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    original: str = Field(min_length=1, max_length=24000)
    source: str = Field(min_length=1, max_length=500)
    formula: Formula | None = None
    domain: str = "unspecified"
    assumptions: list[str] = Field(default_factory=list)
    quantifiers: str = "unspecified"
    formal: str | None = None


class Claim(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    text: str = Field(min_length=1, max_length=8000)
    dependencies: list[str] = Field(default_factory=list, max_length=64)
    source: str = "researcher"
    assumptions: list[str] = Field(default_factory=list)
    obligations: list[str] = Field(default_factory=list)
    evidence: list[str] = Field(default_factory=list)


def create(s: Statement, profile="LOW", budget=100, goal="AUTO"):
    if profile not in PROFILES or not 1 <= budget <= 10000:
        raise ValueError("budget/profile")
    if goal not in (
        "AUTO",
        "SOLVE",
        "REFUTE",
        "DISCOVER",
        "AUDIT",
        "NOVELTY",
        "FORMALIZE",
    ):
        raise ValueError("goal")
    f = s.formula
    return dict(
        discovery=None,
        schema=1,
        statement=s.model_dump(),
        lock=digest(s.model_dump()),
        profile=profile,
        budget=budget,
        goal=goal,
        state="READY",
        cursor=0,
        witness=None,
        claims={},
        runs=[],
        receipts=[],
        triage=triage(f) if f else None,
        correspondence="UNREVIEWED",
        status="UNRESOLVED",
    )


def graph(p):
    g = {k: Claim.model_validate(v).dependencies for k, v in p["claims"].items()}
    g["target"] = []
    if any(d not in g for ds in g.values() for d in ds):
        raise ValueError("missing dependency")
    order = list(graphlib.TopologicalSorter(g).static_order())
    ancestors = {}
    for k in order:
        ancestors[k] = sorted(set(g[k]).union(*(ancestors[d] for d in g[k])))
    return dict(
        order=order,
        ancestors=ancestors,
        descendants={k: [j for j in order if k in ancestors[j]] for k in order},
        review=[
            k for k in order if "target" in ancestors[k] and p["status"] == "REFUTED"
        ],
        unresolved=list(p["claims"]),
        dot="digraph G {"
        + "".join(f"{encode(d)} -> {encode(k)};" for k in g for d in g[k])
        + "}",
    )


def audit(p):
    if (
        p["schema"] != 1
        or p["correspondence"] != "UNREVIEWED"
        or "target" in p["claims"]
    ):
        raise ValueError("unsupported schema or correspondence")
    if not 1 <= p["budget"] <= 10000 or p["profile"] not in PROFILES:
        raise ValueError("invalid budget")
    s = Statement.model_validate(p["statement"])
    if p["lock"] != digest(s.model_dump()):
        raise ValueError("statement lock failed")
    graph(p)
    f = s.formula
    if not f:
        if (
            p["status"] != "UNRESOLVED"
            or p["cursor"]
            or p["witness"]
            or p["receipts"]
            or p["runs"]
        ):
            raise ValueError("unsupported promotion")
        return
    t = triage(f)
    if t != p["triage"]:
        raise ValueError("triage mismatch")
    c = p["cursor"]
    if not 0 <= c <= min(p["budget"], f.period()):
        raise ValueError("coverage")
    w = None
    for k in range(c):
        n = f.step * k
        v = f.audit(n)
        if v % f.modulus:
            if k != c - 1:
                raise ValueError("skipped witness")
            w = dict(n=n, value=v, remainder=v % f.modulus)
    expected = (
        "REFUTED" if w else "RESIDUE_CERTIFICATE" if c == f.period() else "UNRESOLVED"
    )
    if p["status"] == "LIBRARY_DERIVATION" and t["closed"] and not w:
        expected = p["status"]
    if p.get("discovery") is not None:
        if c < len(f.coeff) or fixed_divisor(f) != p["discovery"]:
            raise ValueError("invalid discovery")
        if not w and p["discovery"]["fixed_divisor"] % f.modulus == 0:
            expected = "NEWTON_CERTIFICATE"
    if encode(w) != encode(p["witness"]) or expected != p["status"]:
        raise ValueError("unsupported conclusion")
    end = 0
    for r in p["runs"]:
        if (
            r["step"] != f.step
            or r["start"] != end
            or not 0 < r["end"] - end <= PROFILES[p["profile"]]
        ):
            raise ValueError("run bounds")
        end = r["end"]
    if end != c:
        raise ValueError("missing coverage")


def advance(p, limit=10000, force=False):
    audit(p)
    if p["state"] in ("STOPPED", "DONE", "EXHAUSTED") or limit < 1:
        raise ValueError("terminal job or invalid limit")
    f = Statement.model_validate(p["statement"]).formula
    if not f:
        raise ValueError("manual investigation only")
    if not force and p["goal"] in ("AUDIT", "NOVELTY", "FORMALIZE"):
        raise ValueError("use audit, novelty or formalize command")
    if not force and p["triage"]["closed"] and p["goal"] != "REFUTE":
        p.update(status="LIBRARY_DERIVATION", state="DONE")
        return 0
    start = p["cursor"]
    size = min(limit, PROFILES[p["profile"]], p["budget"] - start)
    newton = not force and p["goal"] == "DISCOVER" and len(f.coeff) <= f.period()
    if newton and start < len(f.coeff):
        size = min(size, len(f.coeff) - start)
    now = time.perf_counter_ns()
    end, w = scan(f, start, size)
    p["runs"].append(
        dict(
            start=start,
            end=end,
            step=f.step,
            elapsed_ns=time.perf_counter_ns() - now,
            method="Horner + direct powers audit",
            barrier=None if w or end == f.period() else "incomplete period",
        )
    )
    p.update(cursor=end, witness=w, state="PAUSED")
    if w:
        p.update(state="DONE", status="REFUTED")
    elif newton and end >= len(f.coeff):
        p.update(state="DONE", status="NEWTON_CERTIFICATE", discovery=fixed_divisor(f))
        p["runs"][-1]["barrier"] = None
    elif end == f.period():
        p.update(state="DONE", status="RESIDUE_CERTIFICATE")
    elif end == p["budget"]:
        p.update(state="EXHAUSTED")
    audit(p)
    return end - start


class Ledger:
    def __init__(self, path):
        self.db = sqlite3.connect(path, timeout=5)
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS history(id TEXT, rev INTEGER, data TEXT, hash TEXT, PRIMARY KEY(id,rev))"
        )

    def names(self):
        return [
            x[0] for x in self.db.execute("SELECT DISTINCT id FROM history ORDER BY id")
        ]

    def history(self, key):
        prev = ""
        for i, (rev, data, h) in enumerate(
            self.db.execute(
                "SELECT rev,data,hash FROM history WHERE id=? ORDER BY rev", (key,)
            ),
            1,
        ):
            e = json.loads(data)
            if rev != i or digest([key, i, prev, e]) != h:
                raise ValueError("checkpoint integrity")
            prev = h
            yield e

    def load(self, key, rev=None):
        rows = list(self.history(key))
        if not rows or (rev is not None and not 1 <= rev <= len(rows)):
            raise ValueError("unknown project or revision")
        p = rows[-1 if rev is None else rev - 1]["payload"]
        if not key.startswith("@"):
            audit(p)
        return p

    def save(self, key, p, event, new=False):
        if not self.db.in_transaction:
            raise ValueError("write transaction required")
        last = self.db.execute(
            "SELECT rev,hash FROM history WHERE id=? ORDER BY rev DESC LIMIT 1", (key,)
        ).fetchone()
        if bool(last) == new:
            raise ValueError("duplicate or missing project")
        i, h = last or (0, "")
        if not key.startswith("@"):
            audit(p)
            if last and self.load(key)["lock"] != p["lock"]:
                raise ValueError("immutable statement")
        e = dict(event=event, time_ns=time.time_ns(), payload=p)
        self.db.execute(
            "INSERT INTO history VALUES(?,?,?,?)",
            (key, i + 1, encode(e), digest([key, i + 1, h, e])),
        )
