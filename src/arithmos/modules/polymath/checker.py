"""Standalone standard-library certificate checker. Never imports the proposers."""

import json
import sys
from fractions import Fraction


def denominators(polys, k):
    return [sum(c * k**i for i, c in enumerate(poly)) for poly in polys]


def check(m, r, polys):
    if (
        type(m) is not int
        or type(r) is not int
        or not 1 <= m <= 4194304
        or not 2 <= r <= m + 1
    ):
        raise ValueError("invalid class")
    if type(polys) is not list or len(polys) != 3:
        raise ValueError("three polynomials required")
    for p, degree in zip(polys, (1, 2, 4)):
        if (
            type(p) is not list
            or not 1 <= len(p) <= degree + 1
            or any(type(c) is not int or not 0 <= c <= 10**36 for c in p)
            or not p[0]
        ):
            raise ValueError("invalid positive polynomial")
    # Clearing denominators gives degree <= 7. Eight roots suffice.
    for k in (*range(8), 97, 1000003):
        if sum(Fraction(1, d) for d in denominators(polys, k)) != Fraction(
            4, m * k + r
        ):
            raise ValueError("unit fraction mismatch")


def review(rows):
    covered = set()
    for row in rows:
        m, r = row["m"], row["r"]
        check(m, r, row["polys"])
        if 9240 % m:
            raise ValueError("incompatible modulus")
        classes = set(range(r % m, 9240, m))
        if covered & classes:
            raise ValueError("overlapping classes")
        covered.update(classes)
    return {
        "classes": len(rows),
        "covered": len(covered),
        "modulus": 9240,
        "missing": sorted(set(range(9240)) - covered),
    }


def confirm(rows, survey):
    base = review(rows)
    limit = survey["limit"]
    if type(limit) is not int or not 2 <= limit <= 1000000:
        raise ValueError("limit")
    gaps = {n for r in base["missing"] for n in range(r, limit + 1, 9240) if n >= 2}
    prime = survey.get("strategy") == "prime"
    if prime:
        from math import isqrt

        gaps = {n for n in gaps if all(n % i for i in range(2, isqrt(n) + 1))}
    if len(gaps) != survey["base_gaps"]:
        raise ValueError("gap count")
    for row in survey["additional"]:
        m, r = row["m"], row["r"]
        check(m, r, row["polys"])
        if row["seed"] not in gaps or (row["seed"] - r) % m:
            raise ValueError("unbound seed")
        gaps.difference_update(range(r, limit + 1, m))
    if sorted(gaps) != survey["unresolved"]:
        raise ValueError("false coverage")
    return {
        "start": 2,
        "limit": limit,
        "checked": (None if prime and gaps else limit - 1 - len(gaps)),
        "via_prime_reduction": prime,
        "unresolved": sorted(gaps),
        "additional": len(survey["additional"]),
    }


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf8") as stream:
        rows = json.load(stream)["certificates"]
    if len(sys.argv) > 2:
        with open(sys.argv[2], encoding="utf8") as stream:
            result = confirm(rows, json.load(stream))
    else:
        result = review(rows)
    print(json.dumps(result))
