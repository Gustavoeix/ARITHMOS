"""Turn a numerical factor into a reusable polynomial construction."""

from .checker import check, denominators
from .egyptian import add, divide, exact, mul


def shapes(x, n, e):
    # Prefer a quotient that varies with n over a fixed divisor.
    for label, F in (("x", x), ("n", n)):
        t, rem = divmod(F, e)
        if not rem and 1 <= t <= 256:
            yield label, t
    yield "constant", e


def generalize(n, d, label, t):
    m = 4 * d * t
    if m > 4194304:
        return None
    r = (n - 2) % m + 2
    var = [r, m]
    x = [(r + d) // 4, m // 4]
    N = mul(var, x)
    if label == "constant":
        e = [t]
    else:
        e = divide(x if label == "x" else var, t)
    if not e:
        return None
    y = divide(add(N, e), d)
    if not y:
        return None
    z = (
        divide(mul(N, y), t)
        if label == "constant"
        else mul([t], mul(var if label == "x" else x, y))
    )
    if not z:
        return None
    polys = [x, y, z]
    if not exact(var, polys):
        raise ValueError("invalid generalization")
    check(m, r, polys)
    return {"m": m, "r": r, "polys": polys, "seed": n, "d": d, "shape": label, "t": t}


def candidates(n):
    if type(n) is not int or not 2 <= n <= 10**9:
        raise ValueError("lift index must be 2..10^9")
    for x in range(n // 4 + 1, n // 4 + 257):
        d, N = 4 * x - n, n * x
        # Only visit e with d dividing N+e.
        for e in range((-N) % d or d, 8193, d):
            y = (N + e) // d
            z, rem = divmod(N * y, e)
            if rem:
                continue
            for label, t in shapes(x, n, e):
                row = generalize(n, d, label, t)
                if row:
                    q = (n - row["r"]) // row["m"]
                    if denominators(row["polys"], q) != [x, y, z]:
                        raise ValueError("seed mismatch")
                    yield row


def lift(n):
    return next(candidates(n), None)


def survey(p, limit):
    if p["queue"]:
        raise ValueError("finish the base search first")
    if not 2 <= limit <= 1000000:
        raise ValueError("survey limit must be 2..1000000")
    gaps = sorted(n for r in p["gaps"] for n in range(r, limit + 1, 9240) if n >= 2)
    new = []
    unresolved = []
    for n in gaps:
        if any((n - row["r"]) % row["m"] == 0 for row in new):
            continue
        row = lift(n)
        if row:
            new.append(row)
        else:
            unresolved.append(n)
    return {
        "limit": limit,
        "base_gaps": len(gaps),
        "additional": new,
        "unresolved": unresolved,
        "scope": "overlapping families, no density inferred",
        "model_calls": 0,
    }


def frontier(p, limit):
    """Minimal counterexamples are prime. Choose a lift covering many pending primes."""
    from ...domains import sieve

    if p["queue"] or not 2 <= limit <= 1000000:
        raise ValueError("finish the base search and use 2..1000000")
    bits = sieve(limit)
    pending = {n for r in p["gaps"] for n in range(r, limit + 1, 9240) if bits[n]}
    count = len(pending)
    rows = []
    unresolved = []
    while pending:
        n = min(pending)

        def rank(row, pending=pending):
            hits = sum(1 for v in pending if (v - row["r"]) % row["m"] == 0)
            return (-hits, row["m"])

        best = min(candidates(n), key=rank, default=None)
        if best is None:
            unresolved.append(n)
            pending.remove(n)
        else:
            rows.append(best)
            pending = {v for v in pending if (v - best["r"]) % best["m"]}
    return {
        "strategy": "prime",
        "limit": limit,
        "base_gaps": count,
        "additional": rows,
        "unresolved": unresolved,
        "scope": "prime coverage with multiplication closure",
        "model_calls": 0,
    }
