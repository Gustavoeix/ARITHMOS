"""Recompute mathematical evidence independently of user-supplied citations."""

from typing import Literal
from pydantic import BaseModel, ConfigDict
from .ledger import Claim, Statement, audit, digest, graph
from .proofs import correspondence


class ClaimReceipt(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    scope: Literal["encoded claim only"] = "encoded claim only"
    project_lock: str
    claim: str
    content_hash: str
    premises: dict[str, str]
    status: Literal["CHECKED", "PENDING", "REFUTED"]
    evidence_hash: str
    wording: Literal["CANONICAL_TEXT_MATCH", "UNREVIEWED"]


def review(p):
    audit(p)
    s = Statement.model_validate(p["statement"])
    e = s.executable()
    g = graph(p)
    receipts = {}
    hashes = {"target": digest([p["lock"], g["proof_nodes"]["target"]])}
    for k in g["order"]:
        if k == "target":
            continue
        c = Claim.model_validate(p["claims"][k])
        node = g["proof_nodes"][k]
        exact = c.formula and c.text == c.formula.text() and not c.assumptions
        r = ClaimReceipt(
            project_lock=p["lock"],
            claim=k,
            content_hash=digest(c.model_dump()),
            premises={d: hashes[d] for d in c.dependencies},
            status=node["status"],
            evidence_hash=digest(node),
            wording="CANONICAL_TEXT_MATCH" if exact else "UNREVIEWED",
        )
        hashes[k] = digest(r.model_dump())
        receipts[k] = dict(receipt=r.model_dump(), fingerprint=hashes[k], evidence=node)
    return dict(
        original=s.original,
        canonical=e.text() if e else None,
        correspondence=correspondence(p, s),
        qualifiers=dict(
            domain=s.domain,
            quantifiers=s.quantifiers,
            assumptions=s.assumptions,
            formal=s.formal,
        ),
        claims=receipts,
    )


def revise(p, key, expected, replacement):
    """Build an audited candidate. The caller persists it in one ledger transaction."""
    before = review(p)["claims"]
    if key not in before or before[key]["fingerprint"] != expected:
        raise ValueError("unknown claim or stale fingerprint")
    old = Claim.model_validate(p["claims"][key])
    if old.formula and old.formula != replacement.formula:
        raise ValueError("use a new claim ID for a different formula")
    updated = dict(p, claims={**p["claims"], key: replacement.model_dump()})
    after = review(updated)["claims"]
    changes = {
        k: dict(
            previous=before[k]["receipt"]["status"],
            current=v["receipt"]["status"],
            fingerprint=v["fingerprint"],
        )
        for k, v in after.items()
        if before[k]["fingerprint"] != v["fingerprint"]
    }
    if not changes:
        raise ValueError("unchanged claim")
    return updated, changes
