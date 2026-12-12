"""Exact statements over N. Coefficients run from low to high degree."""

import itertools
import math

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .sources import literature


class Formula(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    coeff: list[int] = Field(min_length=1, max_length=13)
    modulus: int = Field(ge=2, le=10000)
    step: int = Field(default=1, ge=1, le=10000)

    @field_validator("coeff")
    @classmethod
    def bounded(cls, c):
        if max(map(abs, c)) > 10**6:
            raise ValueError("coefficient too large")
        while len(c) > 1 and c[-1] == 0:
            c.pop()
        return c

    def value(self, n: int) -> int:
        v = 0
        for a in reversed(self.coeff):
            v = v * n + a
        return v

    def audit(self, n: int) -> int:
        if n < 0 or n % self.step:
            raise ValueError("outside domain")
        return sum(a * n**i for i, a in enumerate(self.coeff))

    def text(self):
        return (
            f"For every natural n including zero with {self.step} | n, {self.modulus} | ("
            + " + ".join(f"({a})*n^{i}" for i, a in enumerate(self.coeff))
            + ")"
        )

    def period(self):
        return self.modulus // math.gcd(self.step, self.modulus)

    def normalized(self):
        return [a % self.modulus for a in self.coeff]


# Each source is either an inspectable local lemma or a bibliographic pointer.
LIB = [
    ("even-product", "Consecutive integers have even product", [0, 1, 1], 2, 1),
    ("parity", "A natural square has the same parity as its base", [0, -1, 1], 2, 1),
    ("cube", "Three divides n cubed minus n", [0, -1, 0, 1], 3, 1),
    ("even-square", "An even integer has square divisible by four", [0, 0, 1], 4, 2),
    ("even-base", "An even integer is divisible by two", [0, 1], 2, 2),
]


def implies(a: Formula, b: Formula):
    # a entails b by direct polynomial congruence and domain restriction.
    return (
        b.step % a.step == 0
        and a.modulus % b.modulus == 0
        and all(
            (x - y) % b.modulus == 0
            for x, y in itertools.zip_longest(a.coeff, b.coeff, fillvalue=0)
        )
    )


def triage(f: Formula):
    edges = []
    m = 1
    for key, title, c, d, s in LIB:
        a = Formula(coeff=c, modulus=d, step=s)
        residues = [a.audit(i * s) % d for i in range(a.period())]
        if any(residues):
            raise ValueError("invalid library lemma")
        # Stronger rule: combine consequences using lcm.
        g = math.gcd(d, f.modulus)
        bridge = [(f.value(i) - a.value(i)) % g for i in range(g)] if g > 1 else []
        match = g > 1 and not any(bridge)
        usable = match and f.step % s == 0
        if usable:
            m = math.lcm(m, g)
        edges.append(
            dict(
                id=key,
                title=title,
                source="arithmos/mathcore.py LIB v1",
                lemma=a.model_dump(),
                certificate=residues,
                bridge_modulus=g,
                bridge_remainders=bridge,
                forward=implies(a, f),
                reverse=implies(f, a),
                equivalent=implies(a, f) and implies(f, a),
                contributes=g if usable else 1,
                missing=f"{s} divides n" if match and not usable else None,
            )
        )
    return dict(
        references=literature(),
        status="STATUS_UNCERTAIN",
        coverage="local benchmark lemmas only",
        novelty="UNKNOWN",
        edges=edges,
        derived_modulus=m,
        closed=m == f.modulus,
        obligations=[] if m == f.modulus else [f"establish full modulus {f.modulus}"],
        tractability={"residue_cases": f.period(), "degree": len(f.coeff) - 1},
        significance={
            "related_lemmas": [
                e["id"] for e in edges if e["reverse"] or e["contributes"] > 1
            ],
            "external_impact": "unknown",
        },
    )


def scan(f: Formula, start: int, count: int):
    for k in range(start, min(start + count, f.period())):
        n = k * f.step
        v = f.value(n)
        if v % f.modulus:
            if f.audit(n) != v:
                raise ValueError("witness mismatch")
            return k + 1, dict(n=n, value=v, remainder=v % f.modulus)
    return min(start + count, f.period()), None


def fixed_divisor(f: Formula):
    """Newton expansion of P(step*k). Its coefficients generate the value ideal."""
    row = [f.value(f.step * k) for k in range(len(f.coeff))]
    delta = []
    while row:
        delta.append(row[0])
        row = [b - a for a, b in zip(row, row[1:])]
    # Independent coefficient check by binomial inversion.
    for j, d in enumerate(delta):
        if d != sum(
            (-1) ** (j - i) * math.comb(j, i) * f.audit(f.step * i)
            for i in range(j + 1)
        ):
            raise ValueError("difference mismatch")
    return dict(newton=delta, fixed_divisor=math.gcd(*delta))
