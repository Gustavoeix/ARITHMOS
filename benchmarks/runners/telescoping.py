"""Offline regression with the optional symbolic extra. Run without -O."""

from arithmos.modules.genesis.telescoping import SumTask, synthesize
from arithmos.modules.theoretica.telescoping import check, evaluate
from random import Random
import sympy as sp

r = Random(71)
samples = []
for i in range(60):

    def draw():
        return (
            [r.randint(-2, 2), r.choice([-1, 1])] if i % 3 == 0 else [r.randint(-2, 2)]
        )

    t = SumTask(
        kind="recurrence_sum",
        a=draw(),
        b=draw(),
        c=draw(),
        weight=[1, r.choice([-1, 1])],
        degree=i % 4,
        power=1 + (i // 4) % 2,
    )
    cert = synthesize(t)
    ok = check(t, cert)
    samples.append([t.model_dump(), ok])
    if not ok:
        continue
    x, y = r.randint(-7, 7), r.randint(-7, 7)

    def val(n):
        return sum(
            evaluate(cert[k], n) * v
            for k, v in zip("XYZPQR", (x * x, x * y, y * y, x, y, 1))
            if k in cert
        )

    total = 0
    base = val(0)
    for n in range(21):
        assert val(n) - base == cert["scale"] * total
        total += evaluate(t.weight, n) * x**t.power
        x, y = y, evaluate(t.a, n) * y + evaluate(t.b, n) * x + evaluate(t.c, n)
x, y, n = sp.symbols("x y n")
for task, ok in samples:

    def val(k):
        return sum(a * n**i for i, a in enumerate(task[k]))

    z = val("a") * y + val("b") * x + val("c")
    p = task["power"]
    cols = [
        sp.Poly((n + 1) ** k * y**i * z**j - n**k * x**i * y**j, x, y, n).as_dict()
        for i in range(p + 1)
        for j in range(p + 1 - i)
        for k in range(task["degree"] + 1)
    ]
    cols.append(sp.Poly(val("weight") * x**p, x, y, n).as_dict())
    M = sp.Matrix([[c.get(m, 0) for c in cols] for m in set().union(*cols)])
    assert (M.rank() == M[:, :-1].rank()) == ok
print(
    "All ranks agree.",
    len(samples),
    "cases,",
    sum(ok for _, ok in samples),
    "constructions",
)
