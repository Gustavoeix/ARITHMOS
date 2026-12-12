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
        matched_codex="BLOCKED: no controlled paired model sessions or token telemetry",
        model_calls=0,
        scope="local known fixtures only",
    )
