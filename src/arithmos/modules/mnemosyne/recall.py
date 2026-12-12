"""Retrieve bounded structural analogies from audited project snapshots."""

import heapq
from .index import snapshot, shortlist
from arithmos.ledger import Statement, digest, graph
from arithmos.mathcore import Formula, implies


def relation(target, source, status, witness):
    if status == "REFUTED" and witness:
        n = witness["n"]
        if n % target.step == 0 and target.audit(n) % target.modulus:
            return 5, "rechecked_counterexample", dict(n=n, value=target.audit(n))
    if implies(source, target) and status == "CHECKED":
        return 4, "equivalent" if implies(target, source) else "implies", None
    if source.coeff == target.coeff:
        return 2, "same_polynomial", None
    return None


def recall(ledger, project, limit=5, *, indexed=True):
    with snapshot(ledger.db):
        return _recall(ledger, project, limit, indexed)


def _recall(ledger, project, limit, indexed):
    if not 1 <= limit <= 20:
        raise ValueError("memory limit must be 1..20")
    target = Statement.model_validate(ledger.load(project)["statement"])

    def candidates():
        for key in shortlist(ledger, target) if indexed else ledger.names():
            if key == project or key.startswith("@"):
                continue
            p = ledger.load(key)
            s = Statement.model_validate(p["statement"])
            base = dict(
                project=key,
                lock=p["lock"],
                snapshot=digest(p),
                strategy=p["strategy"],
                state=p["state"],
            )
            if target.task and s.task and target.task.kind == s.task.kind:
                exact = target.task == s.task
                yield dict(
                    base,
                    score=3 if exact else 1,
                    relation="same_task" if exact else "same_family",
                    node="target",
                    status=p["status"],
                )
            if not target.formula:
                continue
            nodes = graph(p)["proof_nodes"]
            for name, node in nodes.items():
                raw = p["statement"] if name == "target" else p["claims"][name]
                if not raw.get("formula"):
                    continue
                f = Formula.model_validate(raw["formula"])
                match = relation(
                    target.formula,
                    f,
                    node["status"],
                    p["witness"] if name == "target" else node,
                )
                if match:
                    score, label, witness = match
                    yield dict(
                        base,
                        node=name,
                        status=node["status"],
                        score=score,
                        relation=label,
                        witness=witness,
                        formula=f.model_dump(),
                    )

    return dict(
        scope="encoded tasks only, advisory",
        matches=heapq.nlargest(limit, candidates(), key=lambda r: r["score"]),
    )
