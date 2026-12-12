"""Finite falsification check for generated affine recurrences, separate from holdout."""

from arithmos.modules.polymath.orbit import investigate, replay
from random import Random
from collections import Counter
import json
import re


def terms(a, b, c):
    return [dict(c=k, x=x, y=y) for k, x, y in [(a, 1, 0), (b, 0, 1), (c, 0, 0)] if k]


def run():
    r = Random(7691)
    out = Counter()
    for i in range(400):
        a, b, c, d, e, f = [r.randint(-2, 2) for _ in range(6)]
        x, y = r.randint(-2, 2), r.randint(-2, 2)
        doc = dict(
            initial=[x, y],
            transition=dict(kind="map", first=terms(a, b, c), second=terms(d, e, f)),
        )
        if i % 2:
            doc["goal"] = [dict(c=1, x=2), dict(c=-1, y=1)]
        report = investigate(doc)
        replay(json.loads(json.dumps(report, sort_keys=True)))
        status = report["status"]
        out[status] += 1
        if status == "UNRESOLVED":
            continue
        if i % 2:
            test = lambda x, y: x * x - y
        else:
            terms0 = []
            for term in (
                report["nodes"]["p0"]["predicate"].removesuffix(" = 0").split(" + ")
            ):
                m = re.fullmatch(
                    r"\((-?\d+)\)(?:\*\(x\)(?:\^(\d+))?)?(?:\*\(y\)(?:\^(\d+))?)?", term
                )
                terms0.append(
                    (int(m[1]), int(m[2] or ("x" in term)), int(m[3] or ("y" in term)))
                )
            test = lambda x, y: sum(k * x**u * y**v for k, u, v in terms0)
        for n in range(100):
            z = test(x, y)
            if z:
                if (
                    status != "REFUTED"
                    or report["nodes"]["witness"]["index"] != n
                    or report["nodes"]["witness"]["point"] != [x, y]
                ):
                    raise ValueError(f"witness mismatch at case {i}")
                break
            x, y = a * x + b * y + c, d * x + e * y + f
        else:
            if status != "PROVED_BY_INDUCTION":
                raise ValueError(f"false refutation at case {i}")
    return dict(seed=7691, states=100, counts=dict(out))


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True))
