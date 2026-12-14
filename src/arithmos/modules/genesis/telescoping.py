"""Construct only the potential terms that remove a witnessed obstruction."""

from fractions import Fraction
from math import comb, lcm
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

Coeffs = Annotated[
    list[Annotated[int, Field(ge=-1000, le=1000)]], Field(min_length=1, max_length=6)
]


def expr(cs, n="n"):
    return (
        " + ".join(
            f"({c})" + (f"*({n})^{i}" if i else "") for i, c in enumerate(cs) if c
        )
        or "0"
    )


class SumTask(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    kind: Literal["recurrence_sum"]
    a: Coeffs
    b: Coeffs
    c: Coeffs
    weight: Coeffs
    power: Literal[1, 2] = 1
    degree: int = Field(default=5, ge=0, le=8)

    @model_validator(mode="after")
    def valid(self):
        if (
            type(self.power) != int
            or not any(self.weight)
            or any(
                len(row) > 1 and row[-1] == 0
                for row in [self.a, self.b, self.c, self.weight]
            )
        ):
            raise ValueError("nonzero weight and canonical coefficients required")
        return self

    def text(self):
        return (
            f"For arbitrary integer u(0), u(1), let u(n+2) = ({expr(self.a)})*u(n+1) + ({expr(self.b)})*u(n) + ({expr(self.c)}) for n >= 0. "
            f"Find an exact endpoint formula for sum of ({expr(self.weight, 'k')})*u(k)^{self.power} over 0 <= k < n, for every natural n."
        )


def families(t):
    return "PQR" if t.power == 1 else "XYZPQR"


def product(a, b, scale=1):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += scale * x * y
    return out


def columns(t):
    # Coordinates P,Q,R are x,y,1. X,Y,Z are x²,xy,y².
    # Substitute (y, b*x+a*y+c) before taking the forward difference.
    names = families(t)
    a, b, c = t.a, t.b, t.c
    factors = {"P": {"Q": [1]}, "Q": {"P": b, "Q": a, "R": c}, "R": {"R": [1]}}
    if t.power == 2:
        factors.update(
            X={"Z": [1]},
            Y={"Y": b, "Z": a, "Q": c},
            Z={
                "X": product(b, b),
                "Y": product(a, b, 2),
                "Z": product(a, a),
                "P": product(b, c, 2),
                "Q": product(a, c, 2),
                "R": product(c, c),
            },
        )
    size = max(len(t.weight), t.degree + 1 + t.power * (max(map(len, (a, b, c))) - 1))
    rhs = t.weight + [0] * (len(names) * size - len(t.weight))
    cols = {}
    for d in range(t.degree + 1):
        for family in names:
            if family == "R" and d == 0:
                continue
            if not any(c) and (family == "R" or (t.power == 2 and family in "PQ")):
                continue
            col = [0] * len(rhs)
            col[names.index(family) * size + d] -= 1
            for state, cs in factors[family].items():
                for j, coef in enumerate(cs):
                    for i in range(d + 1):
                        col[names.index(state) * size + i + j] += coef * comb(d, i)
            cols[family + str(d)] = col
    return rhs, cols


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def integral(xs):
    scale = lcm(*(x.denominator for x in xs))
    return scale, [int(x * scale) for x in xs]


def synthesize(t):
    """Pivot on an unsatisfied equation. Its dual row excludes all ineffective terms."""
    rhs, cols = columns(t)
    m = len(rhs)
    rows = [[Fraction(int(i == j)) for j in range(m)] for i in range(m)]
    selected = {}
    trace = []
    for _ in range(len(cols) + 1):
        gap = next(
            (i for i, r in enumerate(rows) if i not in selected and dot(r, rhs)), None
        )
        if gap is None:
            scale, coeffs = integral([dot(rows[i], rhs) for i in selected])
            result = {k: [0] * (t.degree + 1) for k in families(t)}
            for key, c in zip(selected.values(), coeffs):
                result[key[0]][int(key[1:])] = c
            return dict(scale=scale, **result, trace=trace)
        row = rows[gap]
        options = [k for k, col in cols.items() if dot(row, col)]
        _, dual = integral(row)
        block = families(t)[gap // (m // len(families(t)))]
        pick = (
            min(options, key=lambda k: (k[0] != block, int(k[1:]))) if options else None
        )
        trace.append(
            dict(obstruction={str(i): v for i, v in enumerate(dual) if v}, term=pick)
        )
        if not pick:
            return dict(trace=trace)
        selected[gap] = pick
        col = cols[pick]
        pivot = dot(row, col)
        rows[gap] = [a / pivot for a in row]
        for i, r in enumerate(rows):
            if i != gap and (factor := dot(r, col)):
                rows[i] = [a - factor * b for a, b in zip(r, rows[gap])]
    raise ArithmeticError("column rank bound")
