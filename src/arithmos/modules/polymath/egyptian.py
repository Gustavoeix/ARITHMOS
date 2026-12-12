"""Two deterministic proposers for 4/n, followed by exact coefficient checks."""

from itertools import zip_longest
from math import gcd


def add(*ps):
    return [sum(row) for row in zip_longest(*ps, fillvalue=0)]


def mul(p, q):
    out = [0] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            out[i + j] += a * b
    return out


def divide(p, m):
    if all(x % m == 0 for x in p):
        return [x // m for x in p]


def ratios(n, x, N, d):
    # Split d/N in the proportions p:q.
    for p in range(1, 9):
        for q in range(p, 9):
            if gcd(p, q) != 1:
                continue
            numerator = mul(N, [p + q])
            y = divide(numerator, d * p)
            z = divide(numerator, d * q)
            if y and z:
                yield [x, y, z], {"p": p, "q": q}


def factors(n, x, N, d):
    # (d*y-N)(d*z-N)=N². Set the first factor to e*F for F dividing N.
    for label, F, G in (("one", [1], N), ("n", n, x), ("x", x, n)):
        for e in range(1, 33):
            y = divide(add(N, mul(F, [e])), d)
            if y:
                z = divide(mul(G, y), e)
                if z:
                    yield [x, y, z], {"factor": label, "e": e}


def exact(n, polys):
    x, y, z = polys
    return mul([4], mul(x, mul(y, z))) == mul(n, add(mul(x, y), mul(x, z), mul(y, z)))


def cost(item):
    return (
        sum(len(p) for p in item["polys"]),
        sum(map(sum, item["polys"])),
        item["role"],
    )


def propose(m, r):
    n = [r, m]
    results = []
    for role, route in (("ratio", ratios), ("factor", factors)):
        best = None
        for d in range(4 - r % 4, 17, 4):
            x = [(r + d) // 4, m // 4]
            N = mul(n, x)
            for polys, params in route(n, x, N, d):
                if not exact(n, polys):
                    raise ValueError("coefficient disagreement")
                item = {"role": role, "d": d, "parameters": params, "polys": polys}
                if best is None or cost(item) < cost(best):
                    best = item
        if best:
            results.append(best)
    return sorted(results, key=cost)
