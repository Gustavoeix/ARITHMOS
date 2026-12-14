"""Synthesize auxiliary polynomials from a transformation law over Z²."""

from arithmos.process import formal_only
from fractions import Fraction
from math import gcd, lcm
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Term(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    c: int = Field(ge=-1000, le=1000)
    x: int = Field(ge=0, le=4, default=0)
    y: int = Field(ge=0, le=4, default=0)


Terms = Annotated[list[Term], Field(max_length=15)]


def poly(terms):
    return {(a.x, a.y): a.c for a in terms}


def display(p, x="x", y="y"):
    parts = []
    for (i, j), c in sorted(p.items()):
        factors = [f"({c})"]
        for name, k in ((x, i), (y, j)):
            if k:
                factors.append(f"({name})^{k}" if k > 1 else f"({name})")
        parts.append("*".join(factors))
    return " + ".join(parts) or "0"


class MapTask(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    kind: Literal["map"]
    first: Terms
    second: Terms
    source: Terms = Field(default_factory=list)
    degree: int = Field(default=3, ge=1, le=4)
    signs: list[Literal[1, -1]] = Field(
        default_factory=lambda: [1, -1], min_length=1, max_length=2
    )

    @model_validator(mode="after")
    def validate_terms(self):
        for row, cap in [(self.first, 3), (self.second, 3), (self.source, 4)]:
            if len(poly(row)) != len(row) or any(
                not t.c or t.x + t.y > cap for t in row
            ):
                raise ValueError("use unique nonzero terms within degree limits")
        if len(set(self.signs)) != len(self.signs) or any(
            type(x) != int for x in self.signs
        ):
            raise ValueError("duplicate sign")
        return self

    def text(self):
        return f"Find nonconstant integer P of degree at most {self.degree}, positive integer D and s in {self.signs} with P({display(poly(self.first))},{display(poly(self.second))}) = s*P(x,y) + D*({display(poly(self.source))}) for all integers x,y."


def multiply(a, b):
    result = {}
    for (i, j), x in a.items():
        for (r, s), y in b.items():
            key = i + r, j + s
            result[key] = result.get(key, 0) + x * y
    return {k: v for k, v in result.items() if v}


def linear(rows, n):
    """Reduced echelon form over rationals. Return a particular solution plus null directions."""
    mat = [[Fraction(a) for a in row] for row in rows]
    pivot = []
    for j in range(n):
        k = len(pivot)
        index = next((r for r in range(k, len(mat)) if mat[r][j]), None)
        if index is None:
            continue
        mat[index], mat[k] = mat[k], mat[index]
        scale = mat[k][j]
        mat[k] = [x / scale for x in mat[k]]
        for i, row in enumerate(mat):
            if i == k or not row[j]:
                continue
            factor = row[j]
            mat[i] = [x - factor * y for x, y in zip(row, mat[k])]
        pivot.append(j)
    if any(r[-1] for r in mat[len(pivot) :]):
        return None
    for free in [None] + [j for j in range(n) if j not in pivot]:
        values = [Fraction(0)] * n
        if free is not None:
            values[free] = Fraction(1)
        for i, j in enumerate(pivot):
            values[j] = mat[i][-1] - (mat[i][free] if free is not None else 0)
        if any(values[1:]):
            return values
    return None


def candidate(t, d, sign):
    basis = [(i, k - i) for k in range(d + 1) for i in range(k + 1)]
    a, b, r = map(poly, (t.first, t.second, t.source))
    columns = []
    for i, j in basis:
        col = {(0, 0): 1}
        for _ in range(i):
            col = multiply(col, a)
        for _ in range(j):
            col = multiply(col, b)
        col[i, j] = col.get((i, j), 0) - sign
        columns.append(col)
    support = sorted(set(r).union(*columns))
    solution = linear(
        [[col.get(k, 0) for col in columns] + [r.get(k, 0)] for k in support],
        len(basis),
    )
    if solution is None:
        return None
    scale = lcm(*(v.denominator for v in solution))
    values = [int(v * scale) for v in solution]
    if not r:
        g = gcd(*values)
        values = [v // g for v in values]
        scale = 1
    result = dict(
        terms=[dict(x=i, y=j, c=c) for (i, j), c in zip(basis, values) if c],
        scale=scale,
        sign=sign,
        degree=d,
        semantics="P(F(x,y)) = s P(x,y) + D R(x,y)",
        novelty="UNKNOWN",
    )
    check(t, result)
    return result


def value(p, x, y):
    return sum(c * x**i * y**j for (i, j), c in p.items())


def check(t, cert):
    """Independent evaluation. A degree B residual is zero iff zero on the (B+1)² grid."""
    u = {(v["x"], v["y"]): v["c"] for v in cert["terms"]}
    d, s, z = cert["degree"], cert["sign"], cert["scale"]
    if not (
        1 <= d <= t.degree
        and s in t.signs
        and type(z) == int
        and z > 0
        and len(u) == len(cert["terms"])
        and any(i + j and c for (i, j), c in u.items())
    ):
        raise ValueError("trivial certificate")
    if any(i < 0 or j < 0 or i + j > d or type(c) != int for (i, j), c in u.items()):
        raise ValueError("invalid basis")
    a, b, r = map(poly, (t.first, t.second, t.source))
    bound = max(3 * d, 4)
    for x in range(bound + 1):
        for y in range(bound + 1):
            if value(u, value(a, x, y), value(b, x, y)) != s * value(
                u, x, y
            ) + z * value(r, x, y):
                raise ValueError("nonzero residual")
    return u


def routes(t, preference=1):
    return [
        (d, s)
        for d in range(1, t.degree + 1)
        for s in sorted(t.signs, key=lambda x: x != preference)
    ]


def search(t, start, end, preference=1):
    options = routes(t, preference)
    for i in range(start, end):
        cert = candidate(t, *options[i])
        if cert:
            return i + 1, "AUXILIARY_IDENTITY", None, cert
    return end, "UNRESOLVED", None, None


@formal_only
def formal_map(t, cert):
    if not cert:
        raise ValueError("no invariant")
    p = check(t, cert)
    a, b, r = map(poly, (t.first, t.second, t.source))
    lhs = display(p, display(a), display(b))
    expression = lhs + display(p) + display(r)
    args = " ".join(a if a in expression else "_" + a for a in ("x", "y"))
    return f"""theorem result ({args} : Int) : {lhs} = ({cert["sign"]}) * ({display(p)}) + ({cert["scale"]}) * ({display(r)}) := by
  grind
#print axioms result
"""


@formal_only
def formal_sum(d, cert):
    coeff = list(map(Fraction, cert["coefficients"]))
    denominator = lcm(*(q.denominator for q in coeff))
    rhs = " + ".join(
        f"({int(q * denominator)}:Int)*(n:Int)^{i}" for i, q in enumerate(coeff) if q
    )
    return f"""def total : Nat → Int
  | 0 => 0
  | n+1 => total n + ((n:Int)+1)^{d}

theorem result (n : Nat) : ({denominator}:Int)*total n = {rhs} := by
  induction n with
  | zero => decide
  | succ n ih =>
    rw [total, Int.natCast_succ]
    grind
#print axioms result
"""
