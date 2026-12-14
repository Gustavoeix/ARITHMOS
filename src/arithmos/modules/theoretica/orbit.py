"""Justification DAG. Induction hypotheses are scoped inside the step rule."""

from arithmos.process import formal_only
from graphlib import TopologicalSorter, CycleError
from ...invention import display, value


def audit(nodes):
    deps = {k: v["requires"] for k, v in nodes.items()}
    if any(d not in nodes for ds in deps.values() for d in ds):
        raise ValueError("undeclared premise")
    try:
        return list(TopologicalSorter(deps).static_order())
    except CycleError as e:
        raise ValueError("circular argument") from e


def verify_step(p, basis, q, a, b):
    if len(q) != len(basis):
        raise ValueError("unbound induction hypothesis")
    # Independent check on a complete interpolation grid.
    degree = lambda f: max((sum(m) for m in f), default=0)
    bound = max(
        degree(p) * max(degree(a), degree(b)),
        max(degree(c) + degree(g) for c, g in zip(q, basis)),
    )
    for x in range(bound + 1):
        for y in range(bound + 1):
            if value(p, value(a, x, y), value(b, x, y)) != sum(
                value(c, x, y) * value(g, x, y) for c, g in zip(q, basis)
            ):
                raise ValueError("invalid inductive implication")


def close(nodes, basis, steps, initial, a, b):
    obligations = []
    for i, (p, q) in enumerate(zip(basis, steps, strict=True)):
        if value(p, *initial):
            raise ValueError("false base case")
        verify_step(p, basis, q, a, b)
        base, step = f"base{i}", f"step{i}"
        nodes[base] = dict(kind="theorem", requires=[f"p{i}"], point=initial)
        used = [j for j, c in enumerate(q) if c]
        nodes[step] = dict(
            kind="theorem",
            rule="ideal membership",
            requires=[f"p{i}"] + [f"p{j}" for j in used if j != i],
            coefficients={f"p{j}": display(q[j]) for j in used},
            scope="assuming listed predicates at n, establish target at n+1",
        )
        obligations.extend([base, step])
    nodes["induction"] = dict(
        kind="strategy", rule="simultaneous Nat induction", requires=obligations
    )
    for i in range(len(basis)):
        nodes[f"all{i}"] = dict(
            kind="theorem", predicate=f"p{i}", requires=["induction"]
        )


@formal_only
def lean(basis, steps, start, a, b, *, witness_index=None):
    body = [
        "set_option linter.unusedVariables false",
        "set_option linter.unusedSimpArgs false",
        "set_option maxHeartbeats 2000000",
        f"def advancePair (x y : Int) : Int × Int := ({display(a)}, {display(b)})",
        "def orbit : Nat → Int × Int",
        f"  | 0 => ({start[0]}, {start[1]})",
        "  | n+1 => advancePair (orbit n).1 (orbit n).2",
    ]
    for i, p in enumerate(basis):
        body.append(f"def g{i} (x y : Int) : Int := {display(p)}")
    if witness_index is not None:
        if type(witness_index) != int or not 0 <= witness_index <= 12:
            raise ValueError("invalid orbit index")
        body.extend(
            [
                "theorem witness : ¬ (∀ n : Nat, g0 (orbit n).1 (orbit n).2 = 0) := by",
                "  intro h",
                f"  have bad := h {witness_index}",
                "  revert bad",
                "  decide",
                "#print axioms witness",
            ]
        )
        return "\n".join(body) + "\n"
    predicates = [f"g{i} x y = 0" for i in range(len(basis))]
    body.append("def holds (x y : Int) : Prop := " + " ∧ ".join(predicates))
    body.append(
        "theorem step (x y : Int) (h : holds x y) : holds (advancePair x y).1 (advancePair x y).2 := by"
    )
    names = [f"h{i}" for i in range(len(basis))]
    body.append("  unfold holds at *")
    if len(names) > 1:
        body.append("  obtain ⟨" + ", ".join(names) + "⟩ := h")
    else:
        body.append("  have h0 := h")
    for i, q in enumerate(steps):
        rhs = (
            " + ".join(f"({display(c)}) * g{j} x y" for j, c in enumerate(q) if c)
            or "0"
        )
        body.append(
            f"  have e{i} : g{i} (advancePair x y).1 (advancePair x y).2 = {rhs} := by"
        )
        body.append(
            "    simp only [advancePair, "
            + ", ".join(f"g{j}" for j in range(len(basis)))
            + "]"
        )
        body.append("    grind")
        if any(q):
            body.append(
                f"  simp only ["
                + ", ".join(names)
                + f", Int.mul_zero, Int.add_zero] at e{i}"
            )
    terms = ", ".join(f"e{i}" for i in range(len(basis)))
    body.append("  exact " + ("⟨" + terms + "⟩" if len(basis) > 1 else terms))
    body.extend(
        [
            "theorem simultaneous (n : Nat) : holds (orbit n).1 (orbit n).2 := by",
            "  induction n with",
            "  | zero => unfold holds; decide",
            "  | succ n ih => exact step _ _ ih",
            "theorem result (n : Nat) : g0 (orbit n).1 (orbit n).2 = 0 := by",
            "  exact (simultaneous n)" + (".1" if len(basis) > 1 else ""),
            "#print axioms result",
        ]
    )
    return "\n".join(body) + "\n"


@formal_only
def mathlib(source):
    return "import Mathlib.Tactic.Ring.Basic\n" + source.replace(
        "  grind\n", "  ring1\n"
    )


@formal_only
def certify(source, use_mathlib=False):
    import os, shutil, tempfile
    from pathlib import Path
    from ...integrity import allowed_logs
    from ...process import execute
    from ...verify import sha

    binary = shutil.which(os.getenv("ARITHMOS_LEAN24", "lean"))
    if not binary:
        raise ValueError("Lean 4.24.0 unavailable")
    search_path = None
    if use_mathlib:
        source = mathlib(source)
        search_path = os.getenv("ARITHMOS_MATHLIB_PATH")
        if not search_path:
            raise ValueError(
                "supply trusted ARITHMOS_MATHLIB_PATH from lake env printenv LEAN_PATH"
            )
    logs = []
    for _ in range(2):
        with tempfile.TemporaryDirectory() as d:
            version = execute(binary, ["--version"], d).stdout.strip()
            if "version 4.24.0," not in version:
                raise ValueError("expected Lean 4.24.0")
            Path(d, "Check.lean").write_text(source)
            result = execute(binary, ["Check.lean"], d, lean_path=search_path)
            allowed = allowed_logs(None, True)
            if "theorem witness " in source:
                allowed = {log.replace("'result'", "'witness'") for log in allowed}
            if result.stderr or result.stdout.strip() not in allowed:
                raise ValueError("unexpected compiler logs or axioms")
            logs.append(result.stdout.strip())
    return dict(
        kernel=version,
        logs=logs,
        sha256=sha(source.encode()),
        mathlib=use_mathlib,
        scope="result for the specified orbit",
    )


def locus_theorems(candidates, a, b, nodes):
    """Recognize pullback(P)=C·P. The zero locus, not P's value, is invariant."""
    from ..genesis.orbit import divide, pullback

    for i, p in enumerate(candidates):
        name = f"locus{i}"
        nodes[name] = dict(
            kind="conjecture", requires=["observations"], predicate=display(p) + " = 0"
        )
        try:
            q, r = divide(pullback(p, a, b), [p])
        except OverflowError:
            continue
        if r:
            nodes[name]["obstruction"] = display(r)
            continue
        verify_step(p, [p], q, a, b)
        nodes[name + "Law"] = dict(
            kind="theorem",
            requires=[name],
            rule="invariant zero locus",
            cofactor=display(q[0]),
        )
        yield p, name + "Law"
