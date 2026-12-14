"""Discover residue-specific natural witnesses for linear progressions."""

from arithmos.process import formal_only
from math import gcd
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field
from .linear import Linear, solve_linear


class Progression(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    kind: Literal["progression"]
    a: int = Field(ge=1, le=16)
    b: int = Field(ge=1, le=16)
    c: int = Field(ge=0, le=1000)
    step: int = Field(ge=1, le=100)

    def text(self):
        return f"For every natural n including zero there exist natural x,y with {self.a}x + {self.b}y = {self.c} + {self.step}n."

    def bound(self):
        # Either coefficient alone can absorb a jump of this many steps.
        return min(k // gcd(k, self.step) for k in (self.a, self.b))


def pair(t, value, review):
    if review:
        for x in range(value // t.a + 1):
            y, r = divmod(value - t.a * x, t.b)
            if not r:
                return dict(x=x, y=y)
        return None
    return solve_linear(Linear(kind="linear", a=t.a, b=t.b, c=value))[2]


def validate_table(t, table):
    if type(table) is not dict or len(table) > t.b:
        raise ValueError("invalid residue table")
    for r, x in table.items():
        if (
            type(x) is not int
            or not 0 <= x < t.b // gcd(t.a, t.b)
            or str((t.a * x) % t.b) != r
        ):
            raise ValueError("invalid canonical residue")


def synthesize(t, start, end, review=False, table=None, metrics=None):
    if table is None or review:
        table = {}
    validate_table(t, table)

    def lookup(value):
        x = table.get(str(value % t.b))
        if x is not None:
            remainder = value - t.a * x
            return dict(x=x, y=remainder // t.b) if remainder >= 0 else None
        if metrics is not None:
            metrics["calls"] += 1
        return pair(t, value, review)

    for i in range(start, end):
        value = t.c + t.step * i
        if lookup(value) is None:
            return i + 1, "REFUTED", None, dict(n=i, value=value)
        m = i + 1
        slope = lookup(t.step * m)
        if slope:
            bases = [lookup(t.c + t.step * r) for r in range(m)]
            if None in bases:
                raise ValueError("invalid progression prefix")
            return (
                m,
                "PERIODIC_WITNESSES",
                None,
                dict(period=m, bases=bases, slope=slope),
            )
    return end, "UNRESOLVED", None, None


@formal_only
def formal_progression(t, status, proof):
    goal = f"∀ n : Nat, ∃ x y : Nat, {t.a}*x + {t.b}*y = {t.c} + {t.step}*n"
    if status == "REFUTED":
        return f"""theorem result : ¬ ({goal}) := by
  intro h
  obtain ⟨x,y,he⟩ := h {proof["n"]}
  omega
#print axioms result
"""
    if status != "PERIODIC_WITNESSES":
        raise ValueError("unfinished progression")
    m = proof["period"]
    slope = proof["slope"]
    lines = [f"theorem result : {goal} := by", "  intro n"]
    for r, base in enumerate(proof["bases"]):
        prefix = "  "
        if r + 1 < m:
            lines.append(f"  by_cases h{r} : n % {m} = {r}")
            prefix += "· "
        x, y = [f"{base[k]}+{slope[k]}*(n/{m})" for k in ("x", "y")]
        lines.append(f"{prefix}exact ⟨{x}, {y}, by omega⟩")
    return "\n".join(lines + ["#print axioms result", ""])


def evaluate_progression(project, n):
    """Instantiate an audited construction without extending the search history."""
    from .ledger import audit, Statement

    if type(n) is not int or not 0 <= n < 10**100:
        raise ValueError("index must be a natural number of at most 100 digits")
    audit(project)
    task = Statement.model_validate(project["statement"]).task
    if not isinstance(task, Progression) or project["status"] != "PERIODIC_WITNESSES":
        raise ValueError("requires a solved progression with periodic witnesses")
    proof = project["discovery"]
    q, r = divmod(n, proof["period"])
    x, y = [proof["bases"][r][key] + q * proof["slope"][key] for key in ("x", "y")]
    value = task.c + task.step * n
    if min(x, y) < 0 or task.a * x + task.b * y != value:
        raise ValueError("invalid instantiated witness")
    return dict(
        lock=project["lock"],
        n=n,
        x=x,
        y=y,
        value=value,
        period=proof["period"],
        residue=r,
    )
