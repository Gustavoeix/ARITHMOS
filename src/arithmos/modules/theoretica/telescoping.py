"""Check the obstruction, derive the telescoping proof, render only after audit."""

from arithmos.process import formal_only
from ..genesis.telescoping import columns, dot, expr, synthesize, families


def evaluate(cs, n):
    return sum(c * n**i for i, c in enumerate(cs))


def check(t, cert):
    rhs, cols = columns(t)
    selected = []
    allowed = {str(i) for i in range(len(rhs))}
    if not isinstance(cert.get("trace"), list) or len(cert["trace"]) > len(cols) + 1:
        raise ValueError("invalid trace")
    for index, step in enumerate(cert["trace"]):
        obs = step["obstruction"]
        if (
            not isinstance(obs, dict)
            or not set(obs) <= allowed
            or any(type(v) != int or not v for v in obs.values())
        ):
            raise ValueError("invalid obstruction coordinates")
        dual = [step["obstruction"].get(str(i), 0) for i in range(len(rhs))]
        term = step["term"]
        if not dot(dual, rhs) or any(dot(dual, cols[k]) for k in selected):
            raise ValueError("invalid obstruction")
        if term is None:
            if (
                set(cert) != {"trace"}
                or index + 1 != len(cert["trace"])
                or any(dot(dual, col) for col in cols.values())
            ):
                raise ValueError("false exclusion")
            return False
        if term not in cols or not dot(dual, cols[term]):
            raise ValueError("irrelevant term")
        selected.append(term)
    if set(cert) != {"trace", "scale", *families(t)}:
        raise ValueError("invalid certificate fields")
    d = cert["scale"]
    if type(d) != int or d <= 0:
        raise ValueError("invalid scale")
    names = families(t)
    for name in names:
        cs = cert[name]
        if len(cs) != t.degree + 1 or any(
            type(c) != int or (c and name + str(i) not in selected)
            for i, c in enumerate(cs)
        ):
            raise ValueError("invalid support")

    # Triangular interpolation nodes determine a bivariate polynomial of degree <= power.
    def potential(k, x, y):
        values = dict(X=x * x, Y=x * y, Z=y * y, P=x, Q=y, R=1)
        return sum(values[key] * evaluate(cert[key], k) for key in names)

    degree = max(
        len(t.weight) - 1, t.degree + t.power * (max(len(t.a), len(t.b), len(t.c)) - 1)
    )
    for n in range(degree + 1):
        for x in range(t.power + 1):
            for y in range(t.power + 1 - x):
                z = evaluate(t.a, n) * y + evaluate(t.b, n) * x + evaluate(t.c, n)
                if (
                    potential(n + 1, y, z) - potential(n, x, y)
                    != d * evaluate(t.weight, n) * x**t.power
                ):
                    raise ValueError("false telescoping law")
    return True


def derive_sum(t):
    cert = synthesize(t)
    if not check(t, cert):
        return dict(
            kind="failed",
            argument=f"No potential of state degree <= {t.power} in u(n), u(n+1) of polynomial degree <= {t.degree}. A row separating the target from every column is {cert['trace'][-1]['obstruction']}. Higher degrees or different state representations remain open.",
            certificate=cert,
        )
    monomial = dict(
        X="u(n)^2", Y="u(n)u(n+1)", Z="u(n+1)^2", P="u(n)", Q="u(n+1)", R=""
    )
    formula = " + ".join(
        f"({expr(cert[k])}){monomial[k]}" for k in families(t) if any(cert[k])
    )
    d = cert["scale"]
    return dict(
        kind="proof",
        route="telescoping",
        certificate=cert,
        argument=f"Put F(n)={formula}. Substitute the recurrence into F(n+1). After collecting powers of the two free states, all terms cancel except {d}*({expr(t.weight)})*u(n)^{t.power} in F(n+1)-F(n). Sum from 0 to n-1. Thus {d} times the requested sum equals F(n)-F(0), including the empty sum.",
        dependencies=["polynomial coefficient comparison", "telescoping"],
        roles=["THEORIA", "GENESIS", "SYNTHESIS"],
    )


@formal_only
def source(t, cert):
    if not check(t, cert):
        raise ValueError("no proof")
    a, b, c, w, p, q, r = [
        expr(cs, "n : Int")
        for cs in (t.a, t.b, t.c, t.weight, cert["P"], cert["Q"], cert["R"])
    ]
    extra = ""
    if t.power == 2:
        X, Y, Z = (expr(cert[k], "n : Int") for k in "XYZ")
        extra = f" + ({X}) * (seq2 x y n)^2 + ({Y}) * seq2 x y n * seq2 x y (n+1) + ({Z}) * (seq2 x y (n+1))^2"
    d = cert["scale"]
    return f"""set_option linter.unusedVariables false
set_option maxHeartbeats 2000000
def seq2 (x y : Int) : Nat → Int
  | 0 => x
  | 1 => y
  | n+2 => ({a}) * seq2 x y (n+1) + ({b}) * seq2 x y n + ({c})
def partial2 (x y : Int) : Nat → Int
  | 0 => 0
  | n+1 => partial2 x y n + ({w}) * (seq2 x y n)^{t.power}
def potential (x y : Int) (n : Nat) : Int :=
  ({p}) * seq2 x y n + ({q}) * seq2 x y (n+1) + ({r}){extra}
theorem delta (x y : Int) (n : Nat) :
    potential x y (n+1) - potential x y n = {d} * (({w}) * (seq2 x y n)^{t.power}) := by
  unfold potential
  rw [seq2.eq_3]
  try rw [Int.natCast_succ]
  grind
theorem result (x y : Int) (n : Nat) :
    {d} * partial2 x y n = potential x y n - potential x y 0 := by
  induction n with
  | zero => simp [partial2]
  | succ n ih =>
    rw [partial2, Int.mul_add, ih, ← delta]
    grind
#print axioms result
"""
