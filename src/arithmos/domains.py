"""Bounded investigations. Each solver declares what its coverage proves."""

from arithmos.process import formal_only
import math
import time
from fractions import Fraction
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from .periodic import Progression, synthesize as periodic_search, validate_table
from .linear import Linear, solve_linear, LinearFamily, synthesize_family
from .identities import Identity, identity_search
from .invention import MapTask, routes, search
from .exact import Exact, ExactTask, METHODS


class Spec(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Prime(Spec):
    kind: Literal["prime"]
    a: int = Field(ge=0, le=100)
    b: int = Field(ge=0, le=10000)
    c: int = Field(ge=2, le=1000000)

    def text(self):
        return f"For every natural n ≥ 0, {self.a}n² + {self.b}n + {self.c} is prime."


class Squares(Spec):
    kind: Literal["squares"]
    target: int = Field(ge=0, le=99999999)

    def text(self):
        return f"There exist natural x,y including zero with x² + y² = {self.target}."


class Goldbach(Spec):
    kind: Literal["goldbach"]

    def text(self):
        return "For every even integer n ≥ 4 there are primes p,q with p+q=n."


class Sum(Spec):
    kind: Literal["power_sum"]
    exponent: int = Field(ge=0, le=12)

    def text(self):
        return f"Find a polynomial Q(n) for the sum of k^{self.exponent} from k=1 to n, for every natural n including zero."


class Moment(Spec):
    kind: Literal["binomial_moment"]
    exponent: int = Field(ge=0, le=12)

    def text(self):
        return f"Evaluate sum over 0 <= k <= n of k^{self.exponent} times binom(n,k) for every natural n, taking 0^0 = 1."


def moment(d):
    # k times falling(k,j) = falling(k,j+1) + j times falling(k,j).
    weights = [1]
    for _ in range(d):
        weights = [
            j * w + (weights[j - 1] if j else 0) for j, w in enumerate(weights)
        ] + [weights[-1]]
    for k in range(d + 1):
        if sum(w * math.perm(k, j) for j, w in enumerate(weights)) != k**d:
            raise ValueError("basis mismatch")
    return dict(
        weights=weights,
        formula="Sum weights[j] * falling(n,j) * 2^(n-j) over 0 <= j <= min(n,d)",
        proof="The falling factorial expansion agrees with k^d at d+1 points and has degree at most d. For each j, choose j ordered elements from n and then any subset of the remainder. Counting instead by total subset size k gives binom(n,k) times falling(k,j).",
    )


Task = Annotated[
    Progression
    | LinearFamily
    | Linear
    | Prime
    | Squares
    | Goldbach
    | Sum
    | Moment
    | MapTask
    | Identity
    | ExactTask,
    Field(discriminator="kind"),
]


def count(t):
    if isinstance(t, Exact):
        return 1
    if isinstance(t, Progression):
        return t.bound()
    if isinstance(t, (Linear, LinearFamily)):
        return 1
    if isinstance(t, Identity):
        return t.size()
    if isinstance(t, MapTask):
        return len(routes(t))
    if isinstance(t, Squares):
        return math.isqrt(t.target // 2) + 1
    if isinstance(t, Sum):
        return t.exponent + 2
    if isinstance(t, Moment):
        return t.exponent + 1
    return None


def plan(t):
    method, obligation = {
        **METHODS,
        "progression": (
            "residue witness synthesis",
            "Check each base and a nonnegative jump for the full period, or find an impossible term.",
        ),
        "linear_family": (
            "affine witness synthesis",
            "Match constant and linear coefficients independently. Failure excludes only natural affine templates.",
        ),
        "linear": (
            "reduced modular inverse",
            "After gcd reduction the least nonnegative x must satisfy a*x ≤ c. Audit by enumeration.",
        ),
        "identity": (
            "Cartesian interpolation",
            "Verify the full degree grid or exhibit unequal values.",
        ),
        "map": (
            "auxiliary polynomial synthesis",
            "Check all residual coefficients or a complete interpolation grid. Exhausting the specified degrees does not rule out other methods.",
        ),
        "prime": (
            "trial division",
            "A prime prefix cannot establish the universal assertion.",
        ),
        "squares": (
            "ordered square complements",
            "By symmetry x ≤ y, hence 2x² ≤ target.",
        ),
        "goldbach": (
            "sieve and complement lookup",
            "A verified finite interval leaves the infinite tail open.",
        ),
        "binomial_moment": (
            "Stirling transform",
            "Check polynomial degree and double-count ordered selections.",
        ),
        "power_sum": (
            "Newton interpolation",
            "Check Q(0)=0 and Q(n+1)-Q(n)=(n+1)^d coefficient by coefficient.",
        ),
    }[t.kind]
    return dict(
        status="STATUS_UNCERTAIN",
        novelty="UNKNOWN",
        coverage="local algorithm index only",
        tractability={"cases_to_close": count(t)},
        significance={"external_impact": "unknown"},
        method=method,
        obligations=[obligation],
        edges=[],
        closed=False,
    )


def sieve(n):
    bits = bytearray([1]) * (n + 1)
    bits[:2] = bytes(2)
    for d in range(2, math.isqrt(n) + 1):
        if bits[d]:
            bits[d * d :: d] = bytes((n - d * d) // d + 1)
    return bits


def factor(n):
    return next((d for d in range(2, math.isqrt(n) + 1) if n % d == 0), None)


def antidifference(d):
    # Interpolate partial sums, expanding binomial polynomials in the power basis.
    row = [0]
    for n in range(1, d + 2):
        row.append(row[-1] + n**d)
    q = [Fraction(0)] * (d + 2)
    basis = [Fraction(1)]
    for j in range(d + 2):
        for i, v in enumerate(basis):
            q[i] += row[0] * v
        row = [b - a for a, b in zip(row, row[1:])]
        basis = [
            (x - j * y) / (j + 1)
            for x, y in zip([Fraction(0)] + basis, basis + [Fraction(0)])
        ]
    if q[0] or any(
        sum(q[i] * math.comb(i, j) for i in range(j + 1, d + 2)) != math.comb(d, j)
        for j in range(d + 1)
    ):
        raise ValueError("failed symbolic induction")
    return dict(
        coefficients=[str(v) for v in q],
        basis="ascending powers of n",
        proof="The constant is zero. Expanding Q(n+1)-Q(n) gives the binomial coefficients of (n+1)^d. Induct on n.",
        difference=[math.comb(d, j) for j in range(d + 1)],
    )


def solve(t, start, end, review=False, preference=1, table=None):
    """Return coverage end (exclusive), status, witness, certificate."""
    if isinstance(t, Exact) and end:
        return 1, "EXACT_RESULT", None, dict(answer=str(t.value(review)))
    if isinstance(t, Progression):
        return periodic_search(t, start, end, review, table)
    if isinstance(t, LinearFamily) and end:
        return synthesize_family(t, review)
    if isinstance(t, Linear) and end:
        return solve_linear(t, review)
    if isinstance(t, Identity):
        return identity_search(t, start, end)
    if isinstance(t, MapTask):
        return search(t, start, end, preference)
    if isinstance(t, (Sum, Moment)) and end == count(t):
        return (
            end,
            "SYMBOLIC_IDENTITY",
            None,
            (moment if isinstance(t, Moment) else antidifference)(t.exponent),
        )
    if isinstance(t, Goldbach):
        primes = sieve(2 * end + 2)
    for i in range(start, end):
        if isinstance(t, Prime):
            v = t.a * i * i + t.b * i + t.c if review else (t.a * i + t.b) * i + t.c
            d = factor(v)
            if d:
                if d <= 1 or d >= v or v != d * (v // d):
                    raise ValueError("invalid divisor")
                return (
                    i + 1,
                    "REFUTED",
                    dict(n=i, value=v, divisor=d, cofactor=v // d),
                    None,
                )
        elif isinstance(t, Squares):
            y = math.isqrt(t.target - i * i)
            if y * y + i * i == t.target:
                return i + 1, "EXISTENCE_WITNESS", dict(x=i, y=y), None
        elif isinstance(t, Goldbach):
            n = 2 * i + 4
            pair = next(
                (a for a in range(2, n // 2 + 1) if primes[a] and primes[n - a]), None
            )
            if pair is None:
                if any(
                    not factor(a) and not factor(n - a) for a in range(2, n // 2 + 1)
                ):
                    raise ValueError("sieve failure")
                return i + 1, "REFUTED", dict(n=n), None
            if review and (factor(pair) or factor(n - pair)):
                raise ValueError("invalid prime pair")

    if isinstance(t, Squares) and end == count(t):
        return (
            end,
            "NO_SOLUTION",
            None,
            dict(last_x=end - 1, reason=plan(t)["obligations"][0]),
        )
    return end, "UNRESOLVED", None, None


def samples(t, start, end):
    if isinstance(t, Sum):
        return [sum(k**t.exponent for k in range(1, i + 1)) for i in range(start, end)]
    if isinstance(t, Moment):
        return [
            sum(math.comb(i, k) * k**t.exponent for k in range(i + 1))
            for i in range(start, end)
        ]
    return None


def advance_task(p, t, limit):
    start = p["cursor"]
    stop = min(p["budget"], start + limit, count(t) or 10000)
    now = time.perf_counter_ns()
    end, status, w, proof = solve(
        t, start, stop, preference=p.get("preference", 1), table=p.get("residues")
    )
    p["runs"].append(
        dict(
            start=start,
            end=end,
            samples=samples(t, start, end),
            method=plan(t)["method"],
            elapsed_ns=time.perf_counter_ns() - now,
            barrier=plan(t)["obligations"][0] if status == "UNRESOLVED" else None,
        )
    )
    if isinstance(t, MapTask):
        p["runs"][-1]["templates"] = [
            list(x) for x in routes(t, p.get("preference", 1))[start:end]
        ]
    p.update(
        cursor=end,
        status=status,
        witness=w,
        discovery=proof,
        state="DONE"
        if status != "UNRESOLVED"
        else "EXHAUSTED"
        if end == p["budget"]
        else "PAUSED",
    )
    return end - start


def review_task(p, t, cap, encode):
    if "residues" in p:
        if not isinstance(t, Progression):
            raise ValueError("wrong residue domain")
        validate_table(t, p["residues"])
    end = p["cursor"]
    if (
        p["triage"] != plan(t)
        or type(end) != int
        or not 0 <= end <= min(p["budget"], count(t) or 10000)
    ):
        raise ValueError("invalid task coverage")
    pos = 0
    for r in p["runs"]:
        if (
            r["start"] != pos
            or not 0 < r["end"] - pos <= cap
            or r["method"] != plan(t)["method"]
        ):
            raise ValueError("gap or invalid run")
        if r["end"] > end or r.get("samples") != samples(t, pos, r["end"]):
            raise ValueError("sample mismatch")
        if isinstance(t, MapTask) and r.get("templates") != [
            list(x) for x in routes(t, p.get("preference", 1))[pos : r["end"]]
        ]:
            raise ValueError("strategy mismatch")
        pos = r["end"]
    if pos != end or encode(solve(t, 0, end, True, p.get("preference", 1))) != encode(
        [end, p["status"], p["witness"], p["discovery"]]
    ):
        raise ValueError("invalid certificate")


@formal_only
def lean_task(t, w):
    if isinstance(t, Squares) and w:
        return f"""theorem witness : ∃ x y : Nat, x^2 + y^2 = {t.target} := by
  exact ⟨{w["x"]}, {w["y"]}, by decide⟩
#print axioms witness
"""
    if isinstance(t, Prime) and w:
        n, d = w["n"], w["divisor"]

        def poly(x):
            return f"({t.a}*{x}^2 + {t.b}*{x} + {t.c})"

        return f"""theorem witness : ¬ (∀ n d : Nat, 1 < d → d < {poly("n")} → {poly("n")} % d ≠ 0) := by
  intro h
  exact h {n} {d} (by decide) (by decide) (by decide)
#print axioms witness
"""
    raise ValueError("UNAVAILABLE: no Lean backend for this result")
