"""Optional external CAS check. No ARITHMOS imports, generated code or network."""

import hashlib
import json
import sys
from pathlib import Path

import sympy as sp


def evaluate(folder, prime=False):
    inputs = [
        folder / name
        for name in ("study.json", "prime.json" if prime else "survey.json")
    ]
    study, survey = [json.loads(p.read_bytes()) for p in inputs]
    bound = survey["limit"]
    if type(bound) is not int or not 2 <= bound <= 1000000:
        raise ValueError("invalid limit")
    seen = bytearray(bound + 1)
    k = sp.Symbol("k", integer=True, nonnegative=True)
    residues = set()
    groups = [study["certificates"], survey["additional"]]
    for i, rows in enumerate(groups):
        for row in rows:
            r, m = row["r"], row["m"]
            if type(m) != int or type(r) != int or not 2 <= r <= m + 1 <= 4194305:
                raise ValueError("bad progression")
            fractions = []
            for coefficients in row["polys"]:
                if (
                    not 1 <= len(coefficients) <= 5
                    or any(type(x) != int or x < 0 for x in coefficients)
                    or coefficients[0] < 1
                ):
                    raise ValueError("invalid denominator")
                denominator = sp.Poly.from_list(
                    list(reversed(coefficients)), k, domain=sp.ZZ
                ).as_expr()
                fractions.append(1 / denominator)
            if len(fractions) != 3 or sp.cancel(sum(fractions) - 4 / (r + m * k)) != 0:
                raise ValueError("nonzero rational residual")
            if i == 0:
                if 9240 % m:
                    raise ValueError("bad base modulus")
                residues.update(j % 9240 for j in range(r, r + 9240, m))
            for n in range(r, bound + 1, m):
                seen[n] = 1
    scaled = 0
    if prime:
        for n in range(2, bound + 1):
            if not seen[n] and any(seen[d] for d in sp.factorint(n)):
                seen[n] = 1
                scaled += 1
    missing = [n for n in range(2, bound + 1) if not seen[n]]
    if (
        sorted(set(range(9240)) - residues) != sorted(study["gaps"])
        or missing != survey["unresolved"]
    ):
        raise ValueError("coverage mismatch")
    return {
        "sympy": sp.__version__,
        "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},
        "identities": sum(map(len, groups)),
        "classes": len(residues),
        "interval": [2, bound],
        "covered": sum(seen),
        "scaled": scaled,
        "missing": missing,
    }


if __name__ == "__main__":
    print(
        json.dumps(
            evaluate(
                Path(__file__).resolve().parents[2] / "evidence" / "egyptian",
                "--prime" in sys.argv,
            ),
            indent=2,
        )
    )
