"""Proof checking for typed lemma nodes. No user-supplied status field."""

from itertools import zip_longest
from math import gcd, lcm

from .mathcore import Formula, fixed_divisor


def derivations(p, claims, order):
    results = {}
    formulas = {}
    t = p["statement"].get("formula")
    if t:
        formulas["target"] = Formula.model_validate(t)
    results["target"] = dict(
        status="CHECKED"
        if t
        and p["status"]
        in ("RESIDUE_CERTIFICATE", "NEWTON_CERTIFICATE", "LIBRARY_DERIVATION")
        else p["status"],
        lock=p["lock"],
    )
    for k in order:
        if k == "target":
            continue
        c = claims[k]
        f = c.formula
        if f:
            formulas[k] = f
        blocking = [d for d in c.dependencies if results[d]["status"] != "CHECKED"]
        if blocking or c.obligations or c.assumptions or not f:
            results[k] = dict(
                status="PENDING",
                blocked_by=blocking,
                open=c.obligations,
                assumptions=c.assumptions,
            )
        elif not c.dependencies:
            # Newton certificate and an explicit witness for a failed lemma.
            cert = fixed_divisor(f)
            if cert["fixed_divisor"] % f.modulus:
                n = next(
                    i * f.step
                    for i in range(len(f.coeff))
                    if f.audit(i * f.step) % f.modulus
                )
                results[k] = dict(status="REFUTED", n=n, value=f.audit(n))
            else:
                results[k] = dict(status="CHECKED", method="Newton", certificate=cert)
        else:
            m = 1
            links = []
            for d in c.dependencies:
                a = formulas[d]
                g = gcd(a.modulus, f.modulus)
                if f.step % a.step or any(
                    (x - y) % g for x, y in zip_longest(f.coeff, a.coeff, fillvalue=0)
                ):
                    continue
                links.append(dict(dep=d, divisor=g))
                m = lcm(m, g)
            results[k] = dict(
                status="CHECKED" if m == f.modulus else "PENDING",
                links=links,
                derived=m,
                required=f.modulus,
            )
    return results


def correspondence(p, statement):
    e = statement.executable()
    if e is None:
        return "UNREVIEWED"
    if (
        statement.original == e.text()
        and not statement.assumptions
        and not statement.formal
        and statement.domain == "unspecified"
        and statement.quantifiers == "unspecified"
    ):
        return "CANONICAL_TEXT_MATCH"
    return "UNREVIEWED"
