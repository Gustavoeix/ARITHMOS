"""Untrusted proposals are checked as chains of polynomial equalities."""

from ...identities import Identity, identity_search, parse
from .cooperation import inference, weights


def inspect(goal, raw):
    steps = [part.strip() for part in raw.split(";")]
    chain = [goal.left, *steps, goal.right]
    try:
        if not 1 <= len(steps) <= 3 or len(raw) > 768:
            raise ValueError("bridge length")
        normalized = [parse(x)[2] for x in chain]
        if len(set(normalized)) != len(chain):
            raise ValueError("repeated step")
        lemmas = []
        for a, b in zip(chain, chain[1:]):
            lemma = Identity(kind="identity", left=a, right=b)
            _, status, witness, certificate = identity_search(lemma, 0, lemma.size())
            lemmas.append(
                dict(
                    statement=lemma.model_dump(),
                    status=status,
                    witness=witness,
                    certificate=certificate,
                )
            )
        return dict(
            status="CHECKED_CHAIN"
            if all(x["status"] == "SYMBOLIC_IDENTITY" for x in lemmas)
            else "FAILED_CHAIN",
            lemmas=lemmas,
        )
    except (ValueError, SyntaxError, RecursionError):
        return dict(status="INVALID_CHAIN", lemmas=[])


def discuss(doc, paths):
    goal = Identity.model_validate(doc)
    paths, hashes = weights(paths)
    transcript = []

    def ask(i, phase, question):
        prompt = goal.text() + "\n" + question
        row = inference(
            dict(path=str(paths[i]), research=prompt, bridge=phase != "critique")
        )
        transcript.append(dict(agent=i, phase=phase, prompt=prompt, **row))
        return row["result"]

    instruction = (
        "Give 1 to 3 distinct intermediate expressions joining the two sides by equality. "
        "Use integer polynomials in the same variables, * and **. Separate expressions by ;. "
        "Do not repeat either side. Output expressions only."
    )
    routes = []
    for i in range(2):
        note = (
            "" if not i else " Take a different approach from " + routes[0]["raw"][:180]
        )
        raw = ask(i, "proposal", instruction + note)
        routes.append(dict(agent=i, raw=raw, **inspect(goal, raw)))
    if (
        not transcript[0]["architecture"]
        or not transcript[1]["architecture"]
        or transcript[0]["architecture"] == transcript[1]["architecture"]
    ):
        raise ValueError("different architectures required")
    for i in range(2):
        peer = routes[1 - i]
        evidence = [item["witness"] for item in peer["lemmas"] if item["witness"]]
        critique = ask(
            i,
            "critique",
            "Check each equality in this peer bridge: "
            + peer["raw"][:200]
            + ". Find errors or suggest a different mathematical derivation. Checker: "
            + peer["status"]
            + str(evidence)[:180],
        )
        raw = ask(
            1 - i,
            "revision",
            instruction
            + " Revise your earlier bridge "
            + peer["raw"][:180]
            + " using this critique: "
            + critique[:350],
        )
        routes.append(dict(agent=1 - i, raw=raw, **inspect(goal, raw)))
    _, status, witness, cert = identity_search(goal, 0, goal.size())
    return dict(
        goal=doc,
        symbolic_routes=alternatives(goal),
        weights=hashes,
        transcript=transcript,
        routes=routes,
        independent_check=dict(status=status, witness=witness, certificate=cert),
        checked_routes=len(
            {
                tuple(x["statement"]["right"] for x in r["lemmas"])
                for r in routes
                if r["status"] == "CHECKED_CHAIN"
            }
        ),
    )


def alternatives(goal):
    """Search one-step rewrites anywhere in either AST, then check both links."""
    import ast
    import copy

    found = {}
    for expr in (goal.left, goal.right):
        tree = parse(expr)[3]
        for i, node in enumerate(ast.walk(tree)):
            if len(found) >= 8:
                return list(found.values())
            if not isinstance(node, ast.BinOp):
                continue
            a, b = node.left, node.right
            replacement = None
            if isinstance(node.op, ast.Pow) and b.value > 1:
                replacement = ast.BinOp(
                    a,
                    ast.Mult(),
                    a
                    if b.value == 2
                    else ast.BinOp(a, node.op, ast.Constant(b.value - 1)),
                )
            elif isinstance(node.op, ast.Mult):
                for factor, terms in ((a, b), (b, a)):
                    if isinstance(terms, ast.BinOp) and isinstance(
                        terms.op, (ast.Add, ast.Sub)
                    ):
                        replacement = ast.BinOp(
                            ast.BinOp(factor, ast.Mult(), terms.left),
                            terms.op,
                            ast.BinOp(factor, ast.Mult(), terms.right),
                        )
                        break
            elif (
                isinstance(node.op, ast.Add)
                and isinstance(a, ast.BinOp)
                and isinstance(a.op, ast.Add)
            ):
                replacement = ast.BinOp(a.left, node.op, ast.BinOp(a.right, node.op, b))
            if replacement:
                new = copy.deepcopy(tree)
                target = list(ast.walk(new))[i]
                target.left, target.op, target.right = (
                    replacement.left,
                    replacement.op,
                    replacement.right,
                )
                raw = ast.unparse(new)
                result = inspect(goal, raw)
                if result["status"] != "INVALID_CHAIN":
                    found[raw] = dict(raw=raw, **result)
    return list(found.values())
