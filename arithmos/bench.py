from time import perf_counter_ns

from .mathcore import Formula, scan, triage


def benchmark():
    records = []
    for c, m, s, true in [
        ([0, -1, 1], 2, 1, True),
        ([0, 0, 1], 4, 1, False),
        ([0, -1, 0, 1], 6, 1, True),
        ([0, 0, 1], 4, 2, True),
        ([0, -1, 0, 0, 0, 1], 5, 1, True),
        ([0, 1, 1], 3, 1, False),
    ]:
        f = Formula(coeff=c, modulus=m, step=s)
        for strategy in ["direct", "triage+scan"]:
            start = perf_counter_ns()
            for _ in range(20):
                if strategy == "direct":
                    result = all(f.audit(n * s) % m == 0 for n in range(m))
                else:
                    result = triage(f)["closed"] or scan(f, 0, m)[1] is None
            records.append(
                dict(
                    formula=f.model_dump(),
                    strategy=strategy,
                    correct=result == true,
                    ns20=perf_counter_ns() - start,
                )
            )
    return dict(
        records=records,
        evaluation=evaluation(),
        matched_codex="BLOCKED: no controlled paired model sessions or token telemetry",
        model_calls=0,
        scope="local known fixtures only",
    )


def evaluation():
    """Tiny, explicit labels. Benchmarks are public, not blind discovery tests."""
    from .domains import Goldbach, Moment, Prime, Squares, Sum, solve
    from .mathcore import fixed_divisor
    from .sources import literature

    labels = [
        ("hensel", "A Survey on Fixed Divisors"),
        ("Nat.mul_mod", "Nat.mul_mod"),
        ("Nat.add_mod", "Nat.add_mod"),
        ("Riemann hypothesis", None),
    ]
    searches = []
    for query, expected in labels:
        actual = [g[0]["name"] for g in literature(query)["matches"]]
        searches.append(dict(query=query, expected=expected, actual=actual))
    predicted = sum(len(r["actual"]) for r in searches)
    found = sum(r["expected"] in r["actual"] for r in searches)
    cases = [
        (Prime(kind="prime", a=1, b=1, c=41), 41, "REFUTED"),
        (Squares(kind="squares", target=3), 2, "NO_SOLUTION"),
        (Squares(kind="squares", target=325), 13, "EXISTENCE_WITNESS"),
        (Moment(kind="binomial_moment", exponent=3), 4, "SYMBOLIC_IDENTITY"),
        (Sum(kind="power_sum", exponent=5), 7, "SYMBOLIC_IDENTITY"),
        (Goldbach(kind="goldbach"), 100, "UNRESOLVED"),
    ]
    trials = []
    for t, n, expected in cases:
        start = perf_counter_ns()
        stop, status, w, proof = solve(t, 0, n)
        trials.append(
            dict(
                problem=t.model_dump(),
                cases=stop,
                correct=status == expected,
                ns=perf_counter_ns() - start,
            )
        )
    exact = []
    for coeff, m, s, truth, equivalent in [
        ([0, -1, 1], 2, 1, True, True),
        ([0, 0, 1], 4, 1, False, False),
        ([0, 0, 1], 4, 2, True, True),
        ([0, -1, 0, 1], 6, 1, True, False),
        ([0, -1, 0, 0, 0, 1], 5, 1, True, False),
    ]:
        f = Formula(coeff=coeff, modulus=m, step=s)
        t = triage(f)
        accepted = any(e["equivalent"] for e in t["edges"])
        exact.append(
            dict(
                formula=f.model_dump(),
                truth=truth,
                derived=t["closed"],
                equivalence=accepted,
                expected_equivalence=equivalent,
                full_check=(fixed_divisor(f)["fixed_divisor"] % m == 0) == truth,
            )
        )
    return dict(
        source_queries=searches,
        precision=found / predicted if predicted else None,
        missed_sources=3 - found,
        theorem_cases=exact,
        invalid_closures=sum(r["derived"] and not r["truth"] for r in exact),
        missed_true_by_library=sum(not r["derived"] and r["truth"] for r in exact),
        false_equivalences=sum(
            r["equivalence"] and not r["expected_equivalence"] for r in exact
        ),
        domains=trials,
    )
