"""Infer a parameter-dependent quadratic form, then submit it as a new identity."""

from fractions import Fraction
from math import lcm

from .identities import Identity
from .invention import MapTask, linear, poly
from .ledger import Statement, create, digest


def fit(data):
    # Fit up to degree two. Reserve the last observation for rejection.
    for d in range(min(3, len(data) - 2 + 1)):
        rows = [[k**j for j in range(d + 1)] + [v] for k, v in data[:-1]]
        if d == 0:
            q = [data[0][1]]
        else:
            q = linear(rows, d + 1)
        if q and all(sum(a * k**j for j, a in enumerate(q)) == v for k, v in data):
            return q
    return None


def infer(l, keys, sign):
    points = {}
    for key in keys:
        p = l.load(key)
        t = Statement.model_validate(p["statement"]).task
        if (
            not p["receipts"]
            or not isinstance(t, MapTask)
            or t.source
            or p["discovery"]["degree"] != 2
            or p["discovery"]["sign"] != sign
        ):
            continue
        a, b = map(poly, (t.first, t.second))
        k = a.get((1, 0), 0)
        if {m: c for m, c in a.items() if sum(m)} != {(1, 0): k, (0, 1): -sign} or {
            m: c for m, c in b.items() if sum(m)
        } != {(1, 0): 1}:
            continue
        terms = {(m["x"], m["y"]): m["c"] for m in p["discovery"]["terms"]}
        lead = terms.get((2, 0), 0)
        if not lead:
            continue
        points[k] = (
            Fraction(terms.get((1, 1), 0), lead),
            Fraction(terms.get((0, 2), 0), lead),
            key,
            p["receipts"][-1]["proof_sha256"],
        )
    if len(points) < 3:
        return None
    fitted = [fit([(k, v[j]) for k, v in sorted(points.items())]) for j in (0, 1)]
    if not all(fitted):
        return None
    scale = lcm(*(a.denominator for row in fitted for a in row))

    def expression(row):
        return (
            "("
            + "+".join(
                str(int(a * scale)) + ("*z" if i == 1 else "*z**2" if i == 2 else "")
                for i, a in enumerate(row)
            )
            + ")"
        )

    u, v = map(expression, fitted)

    def form(x, y):
        return f"({scale}*({x})**2+{u}*({x})*({y})+{v}*({y})**2)"

    identity = Identity(
        kind="identity",
        left=form(f"z*x-({sign})*y", "x"),
        right=f"{sign}*" + form("x", "y"),
    )
    meta = dict(
        sign=sign,
        form=form("x", "y"),
        fit_points=sorted(points)[:-1],
        rejection_point=max(points),
        parents=[dict(project=item[2], proof=item[3]) for item in points.values()],
        method="extract leading homogeneous part, normalize x² coefficient, interpolate, test a reserved parameter, verify as a new integer identity",
        novelty="UNKNOWN",
    )
    return identity, meta


def propose(l, lab, profile, keys):
    results = []
    for sign, tag in [(1, "plus"), (-1, "minus")]:
        found = infer(l, keys, sign)
        if found is None:
            continue
        identity, meta = found
        s = Statement(
            original=identity.text(),
            source="cross-project induction " + digest(meta),
            task=identity,
        )
        p = create(s, profile, identity.size(), "DISCOVER")
        p["origin"] = meta
        k = f"{lab}-law-{tag}"
        l.save(k, p, "cross-project hypothesis", True)
        results.append(k)
    return results
