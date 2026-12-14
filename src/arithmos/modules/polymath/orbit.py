"""Cooperative symbolic exploration with replayable, scoped obligations."""

from ...invention import poly, display, value
from ...ledger import encode, digest
from ..genesis.orbit import Orbit, add, discover, divide, pullback, transport, fit_loci
from ..theoretica.orbit import audit, close, locus_theorems


def investigate(doc, memory=None, *, theory_only=False):
    if theory_only and memory is not None:
        raise ValueError("use compact strategy memory in theory mode")
    task = Orbit.model_validate(doc)
    t = task.transition
    a, b = poly(t.first), poly(t.second)
    start = task.initial
    nodes = {}
    preferred = None
    saved = None
    transferred = None
    if memory is not None:
        ancestor = memory
        for _ in range(8):
            ancestor = ancestor["memory"]
            if ancestor is None:
                break
        else:
            raise ValueError("history exceeds eight transfers")
        prior = replay(memory)
        if prior["status"] != "PROVED_BY_INDUCTION":
            raise ValueError("only successful strategies may be reused")
        saved = prior["problem"]
        preferred = prior["route"]
        if "aux" in prior["nodes"]:
            transferred = transport(t, prior["nodes"]["aux"]["certificate"])
        nodes["memory"] = dict(
            kind="strategy",
            requires=[],
            origin=digest(saved),
            area=saved["area"],
            route=preferred,
        )
    if transferred:
        p, cert, change = transferred
        attempts = [[cert["degree"], cert["sign"]]]
        nodes["memory"]["substitution"] = change
    else:
        p, cert, attempts = discover(t, preferred)
    route = attempts[-1] if cert else None

    def finish(status, source=None):
        return dict(
            problem=task.model_dump(),
            memory=memory,
            route=route,
            nodes=nodes,
            order=audit(nodes),
            status=status,
            lean=source,
        )

    nodes["search"] = dict(
        kind="strategy", requires=["memory"] if saved else [], attempts=attempts
    )
    invariant = None
    if cert:
        invariant = add(p, {(0, 0): value(p, *start)}, -1)
        nodes["aux"] = dict(
            kind="construction",
            requires=["search"],
            certificate=cert,
            operation="square" if cert["sign"] == -1 else "identity",
        )
        nodes["conservation"] = dict(
            kind="theorem",
            requires=["aux"],
            statement=display(invariant) + " is conserved",
        )
    goal = poly(task.goal) if task.goal else invariant
    points = []
    x, y = start
    for _ in range(13):
        if (x, y) in points or max(x.bit_length(), y.bit_length()) > 64:
            break
        points.append((x, y))
        x, y = value(a, x, y), value(b, x, y)
    nodes["observations"] = dict(kind="strategy", requires=[], points=points)
    library = [(invariant, "conservation")] if invariant else []
    library.extend(locus_theorems(fit_loci(points, t.degree), a, b, nodes))
    if not goal and library:
        goal = library[0][0]
    if not goal:
        return finish("UNRESOLVED")
    nodes["p0"] = dict(
        kind="conjecture",
        requires=[] if task.goal else [library[0][1]],
        predicate=display(goal) + " = 0",
    )
    x, y = start
    for n in range(13):
        residual = value(goal, x, y)
        if residual:
            nodes["witness"] = dict(
                kind="counterexample",
                requires=["p0"],
                index=n,
                point=[x, y],
                residual=residual,
            )
            return finish("REFUTED")
        x, y = value(a, x, y), value(b, x, y)
        if max(x.bit_length(), y.bit_length()) > 512:
            break

    basis = [goal]
    steps = []

    def extend(i):
        if i == len(basis):
            return True
        p = basis[i]
        image = pullback(p, a, b)
        q, r = divide(image.copy(), basis)
        for invariant, law in library:
            if not r or len(basis) >= 10:
                break
            if invariant in basis:
                continue
            # Retrieve a conserved quantity only when it closes this obligation.
            alt, left = divide(image.copy(), [invariant, *basis])
            if not left and alt[0]:
                nodes[f"p{len(basis)}"] = dict(
                    kind="lemma",
                    requires=[law],
                    predicate=display(invariant) + " = 0",
                    origin=f"p{i}",
                )
                basis.append(invariant)
                q, r = alt[1:] + alt[:1], {}
        if r:
            if len(basis) >= 10 or max(map(sum, r)) > 8 or value(r, *start):
                nodes["frontier"] = dict(
                    kind="obligation", requires=[f"p{i}"], residual=display(r)
                )
                return False
            nodes[f"p{len(basis)}"] = dict(
                kind="lemma", requires=[], origin=f"p{i}", predicate=display(r) + " = 0"
            )
            basis.append(r)
            q.append({(0, 0): 1})
        steps.append(q)
        return extend(i + 1)

    try:
        if not extend(0):
            return finish("UNRESOLVED")
    except OverflowError:
        return finish("UNRESOLVED")
    for row in steps:
        row.extend({} for _ in range(len(basis) - len(row)))
    close(nodes, basis, steps, start, a, b)
    from ...process import enabled
    if theory_only or not enabled():
        return finish("PROVED_BY_INDUCTION")
    from ..theoretica.orbit import lean

    return finish("PROVED_BY_INDUCTION", lean(basis, steps, start, a, b))


def replay(report):
    audit(report["nodes"])
    saved = report["memory"]
    fresh = investigate(report["problem"], saved)
    if encode(report) != encode(fresh):
        raise ValueError("altered search graph or proof")
    return fresh
