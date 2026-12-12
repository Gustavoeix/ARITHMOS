"""Construct higher-order proof programs from user-defined implication types."""

from ...ledger import digest, encode
from ..axioma.kernel import identifier, verify_term


class Exhausted(Exception):
    pass


def arrow(t, atoms, depth=0):
    if depth > 16:
        raise ValueError("type nesting exceeds 16")
    if isinstance(t, str):
        atoms.add(identifier(t))
        return t
    if not isinstance(t, list) or len(t) != 2:
        raise ValueError("use an atom or [domain,codomain]")
    return tuple(arrow(v, atoms, depth + 1) for v in t)


def parse(problem):
    if (
        not isinstance(problem, dict)
        or set(problem) - {"specialization"} != {"givens", "target"}
        or len(encode(problem)) > 4096
    ):
        raise ValueError("invalid problem")
    if not isinstance(problem["givens"], dict) or len(problem["givens"]) > 16:
        raise ValueError("at most sixteen givens")
    atoms = set()
    givens = {
        identifier(k): arrow(v, atoms) for k, v in sorted(problem["givens"].items())
    }
    target = arrow(problem["target"], atoms)
    if len(atoms) > 16:
        raise ValueError("at most sixteen atoms")
    if any(s.startswith(("local_", "ty_", "arg_")) for s in givens):
        raise ValueError("reserved name")
    return sorted(atoms), givens, target


def expr(t, i=0):
    if isinstance(t, str):
        return ["var", "ty_" + t]
    return ["pi", f"arg_{i}", expr(t[0], i + 1), expr(t[1], i + 1)]


def render(t):
    if isinstance(t, str):
        return t
    return "(" + render(t[0]) + " -> " + render(t[1]) + ")"


def search(problem, limit=1000, choose=None):
    if type(limit) != int or not 1 <= limit <= 10000:
        raise ValueError("limit 1..10000")
    _atoms, givens, target = parse(problem)
    trace = []
    steps = 0

    def prove(goal, env, ancestors, depth):
        nonlocal steps
        if steps >= limit:
            raise Exhausted
        steps += 1
        if depth >= 24:
            return None
        mark = goal, frozenset(env.values())
        if mark in ancestors:
            return None
        seen = ancestors | {mark}
        if isinstance(goal, tuple):
            name = f"local_{depth}"
            body = prove(goal[1], {**env, name: goal[0]}, seen, depth + 1)
            return ["lam", name, expr(goal[0]), body] if body else None
        routes = []
        for name, t in env.items():
            args = []
            while isinstance(t, tuple):
                args.append(t[0])
                t = t[1]
            if t == goal:
                routes.append((name, args))
        routes.sort(key=lambda route: len(route[1]))
        if len(routes) > 1 and choose and len(trace) < 6:
            options = [name for name, _ in routes[:16]]
            pick = choose({k: render(v) for k, v in env.items()}, goal, options)
            if pick not in options:
                raise ValueError("unlisted route")
            trace.append({"goal": goal, "options": options, "pick": pick})
            routes.sort(key=lambda route: route[0] != pick)
        for name, args in routes:
            parts = []
            for arg in args:
                part = prove(arg, env, seen, depth + 1)
                if not part:
                    break
                parts.append(part)
            else:
                head = ["var", name]
                return ["app", head, *parts] if parts else head
        return None

    try:
        proof = prove(target, givens, set(), 0)
    except Exhausted:
        proof = None
    result = {"steps": steps, "choices": trace, "problem_hash": digest(problem)}
    if proof is None:
        return dict(
            result,
            status="UNRESOLVED",
            reason="budget" if steps >= limit else "bounded search",
        )
    return close(problem, proof, result)


def close(problem, proof, result):
    atoms, givens, target = parse(problem)
    result["program"] = proof
    goal = expr(target)
    binders = [("ty_" + a, ["sort", 0]) for a in atoms] + [
        (k, expr(v)) for k, v in givens.items()
    ]
    for name, t in reversed(binders):
        goal = ["pi", name, t, goal]
        proof = ["lam", name, t, proof]
    if "specialization" in problem:
        spec = problem["specialization"]
        params, goal = specialized_goal(spec)
        if set(spec["atoms"]) != set(atoms) or set(spec["terms"]) != set(givens):
            raise ValueError("supply all atoms and implementations")
        for arg in [spec["atoms"][a] for a in atoms] + [
            spec["terms"][k] for k in givens
        ]:
            proof = ["app", proof, arg]
        for name, t in reversed(params):
            proof = ["lam", name, t, proof]
    return dict(result, status="CANDIDATE", document={"goal": goal, "proof": proof})


def specialized_goal(spec):
    if not isinstance(spec, dict) or set(spec) != {
        "parameters",
        "atoms",
        "terms",
        "conclusion",
    }:
        raise ValueError("invalid specialization")
    params = spec["parameters"]
    if (
        not isinstance(params, list)
        or len(params) > 8
        or not all(isinstance(pair, list) and len(pair) == 2 for pair in params)
    ):
        raise ValueError("invalid parameters")
    if not isinstance(spec["atoms"], dict) or not isinstance(spec["terms"], dict):
        raise TypeError("invalid bindings")
    goal = spec["conclusion"]
    for name, t in reversed(params):
        goal = ["pi", identifier(name), t, goal]
    return params, goal


def certify(problem, attempt):
    if attempt["problem_hash"] != digest(problem):
        raise ValueError("problem mismatch")
    if attempt["status"] == "UNRESOLVED":
        return attempt
    atoms, givens, target = parse(problem)
    expected = expr(target)
    for k, v in reversed(list(givens.items())):
        expected = ["pi", k, expr(v), expected]
    for a in reversed(atoms):
        expected = ["pi", "ty_" + a, ["sort", 0], expected]
    if "specialization" in problem:
        _, expected = specialized_goal(problem["specialization"])
    if attempt["document"]["goal"] != expected:
        raise ValueError("goal substitution")
    receipt = verify_term(attempt["document"])
    return {**attempt, "receipt": receipt, "status": "KERNEL_CHECKED"}


def forward(problem, limit, choose):
    """Emit a chain directly from model decisions, checking every edge type."""
    _, env, target = parse(problem)
    trace = []
    if isinstance(target, tuple) and all(isinstance(t, str) for t in target):
        start, goal = target
        current = start
        path = ["var", "local_0"]
        used = {start}
        for _ in range(min(limit, 8)):
            options = [
                k
                for k, t in env.items()
                if isinstance(t, tuple)
                and t[0] == current
                and isinstance(t[1], str)
                and t[1] not in used
            ]
            if not options:
                break
            pick = choose(
                {k: render(v) for k, v in env.items()}, current, goal, options
            )
            if pick not in options:
                raise ValueError("unlisted edge")
            trace.append(
                {"start": current, "goal": goal, "options": options, "pick": pick}
            )
            path = ["app", ["var", pick], path]
            current = env[pick][1]
            used.add(current)
            if current == goal:
                return close(
                    problem,
                    ["lam", "local_0", expr(start), path],
                    {
                        "steps": len(trace),
                        "choices": trace,
                        "problem_hash": digest(problem),
                        "mode": "forward",
                    },
                )
    return {
        "status": "UNRESOLVED",
        "steps": len(trace),
        "choices": trace,
        "problem_hash": digest(problem),
        "mode": "forward",
    }
