"""Natural solutions to a*x+b*y=c via congruence and independent enumeration."""

from arithmos.process import formal_only
from math import gcd
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class Linear(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    kind: Literal["linear"]
    a: int = Field(ge=1, le=10000)
    b: int = Field(ge=1, le=10000)
    c: int = Field(ge=0, le=9999)

    def text(self):
        return f"There exist natural x,y including zero with {self.a}x + {self.b}y = {self.c}."


def solve_linear(t, review=False):
    a, b, c = t.a, t.b, t.c
    g = gcd(a, b)
    period = b // g
    x = None if c % g else (c // g * pow(a // g, -1, period)) % period
    if review:
        first = next((i for i in range(c // a + 1) if (c - a * i) % b == 0), None)
        if first != (x if x is not None and a * x <= c else None):
            raise ValueError("inconsistent linear solution")
    if x is None or a * x > c:
        return (
            1,
            "NO_SOLUTION",
            None,
            dict(gcd=g, least_residue=x, period=period, max_x=c // a),
        )
    return 1, "EXISTENCE_WITNESS", dict(x=x, y=(c - a * x) // b), None


@formal_only
def formal_linear(t, w):
    goal = f"∃ x y : Nat, {t.a}*x + {t.b}*y = {t.c}"
    if w:
        return f"""theorem witness : {goal} := by
  exact ⟨{w["x"]}, {w["y"]}, by decide⟩
#print axioms witness
"""
    return f"""theorem result : ¬ {goal} := by omega
#print axioms result
"""


class LinearFamily(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    kind: Literal["linear_family"]
    a: int = Field(ge=1, le=10000)
    b: int = Field(ge=1, le=10000)
    c: int = Field(ge=0, le=9999)
    step: int = Field(ge=1, le=9999)

    def text(self):
        return f"Find natural affine witnesses x(n), y(n) for {self.a}x(n) + {self.b}y(n) = {self.c} + {self.step}n for every natural n including zero."


def synthesize_family(t, review=False):
    coefficients = []
    for value in (t.c, t.step):
        eq = Linear(kind="linear", a=t.a, b=t.b, c=value)
        _, _, pair, obstruction = solve_linear(eq, review)
        if not pair:
            return (
                1,
                "NO_AFFINE_TEMPLATE",
                None,
                dict(coefficient=len(coefficients), obstruction=obstruction),
            )
        coefficients.append(pair)
    base, slope = coefficients
    for n in (0, 1):
        if (
            t.a * (base["x"] + n * slope["x"]) + t.b * (base["y"] + n * slope["y"])
            != t.c + t.step * n
        ):
            raise ValueError("affine residual")
    return 1, "AFFINE_WITNESSES", None, dict(base=base, slope=slope)


@formal_only
def formal_family(t, proof):
    base, slope = proof["base"], proof["slope"]
    return f"""theorem result : ∀ n : Nat, ∃ x y : Nat, {t.a}*x + {t.b}*y = {t.c} + {t.step}*n := by
  intro n
  exact ⟨{base["x"]}+{slope["x"]}*n, {base["y"]}+{slope["y"]}*n, by omega⟩
#print axioms result
"""
