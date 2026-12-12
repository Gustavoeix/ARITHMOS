"""Standalone traditional baseline, with no imports from ARITHMOS."""

import json
import sys
import sympy as s
from sympy.functions.combinatorial.numbers import stirling


def solve(t):
    match t["kind"]:
        case "quadratic_norm":
            a, b = t["a"], t["b"] * s.sqrt(t["d"])
            return s.expand((a + b) ** t["power"]) * s.expand((a - b) ** t["power"])
        case "integral":
            x = s.Symbol("x")
            poly = s.Poly.from_list(t["coefficients"][::-1], x)
            return s.integrate(poly.as_expr(), (x, t["lower"], t["upper"]))
        case "set_partitions":
            return stirling(t["n"], t["k"], kind=2)
        case "spanning_trees":
            adj = s.zeros(t["n"])
            for a, b in t["edges"]:
                adj[a, b] = adj[b, a] = 1
            return (s.diag(*[sum(row) for row in adj.tolist()]) - adj)[1:, 1:].det()
        case _:
            raise ValueError("unsupported problem")


if __name__ == "__main__":
    print(
        json.dumps(
            dict(
                answer=str(s.expand(solve(json.load(sys.stdin)))), version=s.__version__
            )
        )
    )
