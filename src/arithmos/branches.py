"""Branch DAG for human or active-model work. Roles give instructions, never votes."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from .ledger import Statement, digest, graph
from .mathcore import fixed_divisor


class Proposal(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    objective: str = Field(min_length=1, max_length=4000)
    kind: Literal["hypothesis", "method", "proof", "critique"]
    strategy: str = Field(min_length=1, max_length=200)
    assumptions: list[str] = Field(default_factory=list)
    obligations: list[str] = Field(default_factory=list)
    parents: list[str] = Field(default_factory=list, max_length=16)
    claims: list[str] = Field(default_factory=list, max_length=64)
    motivation: str = Field(min_length=1, max_length=2000)
    evidence: list[str] = Field(default_factory=list)
    counterevidence: list[str] = Field(default_factory=list)
    limitations: str = Field(min_length=1, max_length=2000)
    author: str = Field(min_length=1, max_length=100)


def signature(v):
    return digest(
        [
            " ".join(v.objective.split()),
            v.strategy,
            sorted(v.assumptions),
            sorted(v.claims),
            sorted(v.obligations),
        ]
    )


def audit_branches(p):
    seen = set()
    branches = p.get("branches", {})
    if len(branches) > 128:
        raise ValueError("branch limit")
    import graphlib

    edges = {}
    for key, item in branches.items():
        b = Proposal.model_validate(item["proposal"])
        if any(k not in branches for k in b.parents) or any(
            k != "target" and k not in p["claims"] for k in b.claims
        ):
            raise ValueError("missing parent or claim")
        if item["state"] not in ("ACTIVE", "PAUSED", "PRUNED") or signature(b) in seen:
            raise ValueError("duplicate or invalid branch")
        seen.add(signature(b))
        edges[key] = b.parents
    list(graphlib.TopologicalSorter(edges).static_order())


def change(p, action, key, b=None):
    pool = p.setdefault("branches", {})
    if action in ("add", "merge"):
        if key in pool or (action == "merge" and len(set(b.parents)) < 2):
            raise ValueError("need unique id and distinct parents for merge")
        pool[key] = dict(
            proposal=b.model_dump(),
            state="ACTIVE",
            start_case=p["cursor"],
            snapshot=digest(p["runs"]),
        )
    else:
        current = pool[key]
        if current["state"] == "PRUNED":
            raise ValueError("pruned branch")
        current["state"] = {"pause": "PAUSED", "resume": "ACTIVE", "prune": "PRUNED"}[
            action
        ]
    audit_branches(p)
    return pool[key]


def synthesize(p):
    s = Statement.model_validate(p["statement"])
    f = s.formula
    t = s.task
    if t and t.kind == "prime" and (t.a or t.b):
        n = t.c
        cofactor = t.a * n + t.b + 1
        return Proposal(
            kind="method",
            strategy="constant term factorization",
            objective=f"Test n={n} as a composite witness",
            motivation="Substituting the constant term makes every monomial divisible by that constant.",
            evidence=[f"P({n}) = {n} times {cofactor}"],
            obligations=["check the negation and exact domain"],
            limitations="Requires nonnegative coefficients, c at least two and a nonconstant polynomial.",
            author="local synthesis v1",
        )
    if f and p["cursor"] >= len(f.coeff):
        g = fixed_divisor(f)["fixed_divisor"]
        return Proposal(
            kind="hypothesis",
            strategy="Newton basis",
            objective=f"Fixed divisor equals {g}",
            evidence=[str(fixed_divisor(f))],
            motivation="gcd is invariant under integral binomial inversion",
            obligations=["review translation and maximality"],
            limitations="Only integer polynomials on this progression.",
            author="local synthesis v1",
        )
    if t and t.kind == "squares":
        possible = {i * i % 16 for i in range(16)}
        reachable = sorted({(i + j) % 16 for i in possible for j in possible})
        return Proposal(
            kind="method",
            strategy="modular obstruction",
            objective=f"Compare {t.target % 16} with reachable sums modulo 16",
            evidence=[str(reachable)],
            motivation="Every solution must survive reduction modulo 16.",
            limitations="Membership does not imply a solution.",
            obligations=["test lift or prove exclusion"],
            author="local synthesis v1",
        )
    if p["discovery"]:
        return Proposal(
            kind="method",
            strategy="basis transfer",
            objective="Transfer the coefficient identity to the original domain",
            evidence=[str(p["discovery"])],
            motivation="A change of polynomial basis can expose exact integer recurrences.",
            limitations="Only the recorded degree was checked.",
            obligations=["review degree and boundary case"],
            author="local synthesis v1",
        )
    raise ValueError("insufficient evidence for a supported synthesis rule")


ROLES = {
    "forward": "Derive one lemma from checked premises. State all quantifiers.",
    "backward": "Give sufficient conditions for the goal and list the missing premises.",
    "adversary": "Seek a witness, quantifier reversal, vacuity, or domain mismatch. Record concrete evidence.",
    "synthesis": "Reconcile the branches by checked dependencies. Preserve disagreements and unproved obligations.",
}


def frontier(p, role):
    g = graph(p)
    t = p["triage"] or {}
    stale = (
        len(p["runs"]) >= 3
        and p["status"] == "UNRESOLVED"
        and all(r["barrier"] for r in p["runs"][-3:])
    )
    return dict(
        role=role,
        instruction=ROLES[role],
        execution="active session handoff",
        model_calls=0,
        established={
            k: v for k, v in g["proof_nodes"].items() if v["status"] == "CHECKED"
        },
        unresolved=g["unresolved"],
        obligations=t.get("obligations", []) if p["status"] == "UNRESOLVED" else [],
        branches=p.get("branches", {}),
        stagnant=stale,
        next="change representation or isolate a special case"
        if stale
        else "review highest-priority pending premise",
        invalidated=g["review"],
    )
