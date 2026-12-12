"""Synthesis for integer polynomial orbits. No user expressions are executed."""

from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field, model_validator
from ...invention import MapTask, Terms, poly, multiply, candidate, check


class Orbit(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    transition: MapTask
    initial: list[Annotated[int, Field(ge=-1000, le=1000)]] = Field(
        min_length=2, max_length=2
    )
    goal: Terms | None = None
    area: str = Field(default="dynamics", min_length=1, max_length=60)

    @model_validator(mode="after")
    def valid(self):
        if self.transition.source:
            raise ValueError("encode an accumulator as the second coordinate")
        if self.goal is not None and (
            not self.goal
            or len(poly(self.goal)) != len(self.goal)
            or any(not t.c or t.x + t.y > 6 for t in self.goal)
        ):
            raise ValueError("expected unique nonzero terms of total degree <= 6")
        return self


def add(p, q, k=1):
    r = p.copy()
    for m, c in q.items():
        r[m] = r.get(m, 0) + k * c
    return {m: c for m, c in r.items() if c}


def pullback(p, a, b):
    out = {}
    for (i, j), c in p.items():
        term = {(0, 0): c}
        for f in [a] * i + [b] * j:
            term = multiply(term, f)
        out = add(out, term)
    return out


def key(m):
    return sum(m), m


def divide(p, basis):
    """Construct an integral ideal-membership witness, leaving unsolved terms."""
    q = [{} for _ in basis]
    remainder = {}
    while p:
        i, j = max(p, key=key)
        c = p[i, j]
        if c.bit_length() > 512:
            raise OverflowError
        for index, g in enumerate(basis):
            a, b = max(g, key=key)
            if i >= a and j >= b and c % g[a, b] == 0:
                t = {(i - a, j - b): c // g[a, b]}
                q[index] = add(q[index], t)
                p = add(p, multiply(t, g), -1)
                break
        else:
            remainder[i, j] = c
            p.pop((i, j))
    return q, remainder


def discover(t, preferred):
    """Lift anti-invariants to invariants by squaring."""
    options = [(d, s) for d in range(1, t.degree + 1) for s in t.signs]
    options.sort(key=lambda route: list(route) != preferred)
    attempts = []
    for d, s in options:
        cert = candidate(t, d, s)
        attempts.append([d, s])
        if cert:
            p = check(t, cert)
            return (p if s == 1 else multiply(p, p)), cert, attempts
    return None, None, attempts


def transport(t, cert):
    """Test signed coordinate permutations of a previously successful law."""
    from itertools import product

    if cert["degree"] > t.degree or cert["sign"] not in t.signs:
        return None
    for swap, u, v in product((False, True), (1, -1), (1, -1)):
        terms = []
        for m in cert["terms"]:
            i, j = m["x"], m["y"]
            terms.append(
                dict(x=j if swap else i, y=i if swap else j, c=m["c"] * u**i * v**j)
            )
        proposed = dict(cert, terms=terms)
        try:
            p = check(t, proposed)
        except ValueError:
            continue
        return (
            (p if cert["sign"] == 1 else multiply(p, p)),
            proposed,
            dict(swap=swap, u=u, v=v),
        )


def fit_loci(points, degree):
    """Interpolate candidate algebraic loci. Finite observations grant no proof."""
    from math import lcm, gcd
    from ...invention import linear

    for d in range(1, degree + 1):
        basis = [(i, k - i) for k in range(d + 1) for i in range(k + 1)]
        rows = [[x**i * y**j for i, j in basis] + [0] for x, y in points]
        solution = linear(rows, len(basis))
        if not solution:
            continue
        scale = lcm(*(r.denominator for r in solution))
        coeff = [int(r * scale) for r in solution]
        g = gcd(*coeff)
        p = {m: c // g for m, c in zip(basis, coeff) if c}
        if max(map(sum, p)) == d and all(c.bit_length() <= 64 for c in p.values()):
            yield p
