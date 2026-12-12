import time

from .ledger import Statement, digest, encode, graph
from .proofs import correspondence
from .sources import literature


def prior(p, query=""):
    refs = p.get("sources", [])
    hits = literature(query, refs)
    latest = {
        r["url"]: max(a.get("expires", 0) for a in refs if a["url"] == r["url"])
        for r in refs
    }
    hits["expired"] = [
        r["url"] for r in refs if "expires" in r and latest[r["url"]] <= time.time()
    ]
    hits["unavailable"] = p.get("failures", [])
    hits["review"] = "verify primary sources and correspondence before publication"
    return hits


def compile_packet(p, claim=""):
    g = graph(p)
    keys = set(g["ancestors"][claim] + [claim]) if claim else set(g["order"])
    selected = {k: v for k, v in p["claims"].items() if k in keys}
    if any(
        d != "target" and d not in selected
        for c in selected.values()
        for d in c["dependencies"]
    ):
        raise ValueError("lossy dependency closure")
    t = p["triage"] or {}
    state = dict(
        statement=p["statement"],
        translation=correspondence(p, Statement.model_validate(p["statement"])),
        claims=selected,
        proofs={k: v for k, v in g["proof_nodes"].items() if k in keys},
        scope=claim or "project",
        obligations=t.get("obligations", []) if p["status"] == "UNRESOLVED" else [],
        barriers=list(dict.fromkeys(r["barrier"] for r in p["runs"] if r["barrier"])),
        references=[r["url"] for r in p.get("sources", [])],
        receipt_hashes=[digest(r) for r in p["receipts"]],
        profile=p["profile"],
        case_budget=p["budget"],
        expand="project inspect",
        snapshot=digest(p),
    )
    return dict(
        context=state,
        context_bytes=len(encode(state).encode()),
        full_bytes=len(encode(p).encode()),
        token_telemetry=None,
    )
