"""ARITHMOS 3.0. Local and offline by default. Import expensive tools on demand."""

import argparse, json, re, subprocess
from pathlib import Path
from .hermes import (
    accept,
    assess,
    assisted,
    handoff,
    advance,
    charge,
    context,
    digest,
    encode,
    require,
    seal,
    start,
    unpack,
)


def route(packet, obstacle=None, native=None):
    s = unpack(packet)
    choices = {
        "opportunity": "HEURESIS",
        "source": "EPISTEME",
        "reduction": "ANALYSIS",
        "construction": "GENESIS",
        "argument": "THEORIA",
        "experiment": "COMPUTATIO",
        "join": "SYNTHESIS",
        "transfer": "HERMES",
        "recall": "MNEMOSYNE",
        "budget": "OIKONOMIA",
        "compare": "POLYMATH",
        "plan": "STRATEGOS",
    }
    role = {
        "REVIEW": "APORIA",
        "CANDIDATE": "ELEGCHOS",
        "ASSISTED_REVIEW": "HERMES",
        "AUDITED": "AXIOMA",
        "VERIFIED": "STOP",
    }.get(s["phase"])
    if not role:
        if "graph" in s and not obstacle:
            from .hermes import report

            obstacle = (
                "join" if report(packet)["next_role"] == "SYNTHESIS" else "argument"
            )
        role = choices[obstacle or "argument"]
        if sum(s["spent"].values()) >= s["total"]:
            role = "OIKONOMIA"
    if role == "AXIOMA":
        return dict(role="AXIOMA", next="local final command rechecks the audit")
    if role == "OIKONOMIA" and sum(s["spent"].values()) >= s["total"]:
        return dict(role=role, mode="stop", reason="action budget exhausted")
    job = dict(
        role=role,
        packet=packet["sha256"],
        mode="sequential",
        protocol=f"references/{role.lower()}.md",
    )
    if role == "STOP":
        return {"role": "STOP"}
    if native is not None:
        require(callable(native), "provide an authorized native agent adapter")
        return dict(
            job, mode="native", proposal=native(role, context(packet)["context"])
        )
    return job


def polynomial(node):
    """Sparse monomial normal form over Z, after validation by identities.parse."""
    import ast
    from collections import Counter

    if isinstance(node, ast.Name):
        return Counter({node.id: 1})
    if isinstance(node, ast.Constant):
        return Counter({"": node.value})
    if isinstance(node, ast.UnaryOp):
        return Counter({k: -v for k, v in polynomial(node.operand).items()})
    a, b = polynomial(node.left), polynomial(node.right)

    def mul(u, v):
        out = Counter()
        for i, x in u.items():
            for j, y in v.items():
                out["".join(sorted(i + j))] += x * y
        return out

    if isinstance(node.op, ast.Pow):
        out = Counter({"": 1})
        for _ in range(node.right.value):
            out = mul(out, a)
        return out
    if isinstance(node.op, ast.Mult):
        return mul(a, b)
    if isinstance(node.op, ast.Sub):
        a.subtract(b)
    else:
        a.update(b)
    return a


def orbit_data(task):
    from .modules.genesis.orbit import Orbit
    from .invention import poly

    require(
        set(task) == {"kind", "data"} and task["data"].get("goal"),
        "explicit orbit target required",
    )
    doc = Orbit.model_validate(task["data"])
    return (
        poly(doc.goal),
        doc.initial,
        poly(doc.transition.first),
        poly(doc.transition.second),
    )


def direct_orbit(task):
    # Try one sufficient implication before fitting auxiliary polynomials.
    from .modules.genesis.orbit import divide, pullback
    from .modules.theoretica.orbit import verify_step
    from .invention import value

    p, start, a, b = orbit_data(task)
    if value(p, *start):
        return None
    try:
        q, r = divide(pullback(p, a, b), [p])
    except OverflowError:
        return None
    if r:
        return None
    verify_step(p, [p], q, a, b)
    return [p], [q], start, a, b


def check_orbit_witness(task, w):
    from .invention import value

    p, (x, y), a, b = orbit_data(task)
    require(0 <= w["index"] <= 12, "invalid witness index")
    for _ in range(w["index"]):
        require(max(x.bit_length(), y.bit_length()) <= 512, "oversized witness")
        x, y = value(a, x, y), value(b, x, y)
    require(
        w["point"] == [x, y] and w["residual"] == value(p, x, y) != 0,
        "invalid counterexample",
    )


def derive(task):
    if task["kind"] == "positivity":
        from .positivity import attack

        return attack(task)
    if task["kind"] == "recurrence_sum":
        from .modules.genesis.telescoping import SumTask
        from .modules.theoretica.telescoping import derive_sum

        return derive_sum(SumTask.model_validate(task))
    if task["kind"] == "identity":
        from .identities import Identity, identity_search

        t = Identity.model_validate(task)
        d, n, left, right = t.parts()
        a, b = polynomial(left[3]), polynomial(right[3])
        if a == b:
            return dict(
                kind="proof",
                argument="Expand both sides by distributivity and collect equal monomials. Both yield "
                + encode({k or "1": v for k, v in a.items() if v})
                + ". Hence equality holds for every integer input.",
                dependencies=["integer ring laws"],
                roles=["ANALYSIS", "SYNTHESIS"],
            )
        _, status, w, _ = identity_search(t, 0, t.size())
        require(status == "REFUTED", "inconsistent normal form")
        return dict(
            kind="counterexample",
            argument="Substitution gives unequal integer values. " + encode(w),
            witness=w,
            dependencies=["integer evaluation"],
            roles=["ANALYSIS", "COMPUTATIO"],
        )
    if task["kind"] == "orbit":
        from .modules.polymath.orbit import investigate

        require(
            set(task) == {"kind", "data"} and task["data"].get("goal"),
            "explicit orbit target required",
        )
        closure = direct_orbit(task)
        if closure:
            from .invention import display

            (p,), ((cofactor,),), initial, _, _ = closure
            return dict(
                kind="proof",
                route="direct",
                argument=f"Write P = {display(p)}. At {initial}, P vanishes. Expanding the transition gives P(F) = ({display(cofactor)}) P. Thus zero is preserved, and induction proves the claim.",
                dependencies=["integer ring laws", "induction"],
                roles=["ANALYSIS", "THEORIA"],
            )
        r = investigate(task["data"], theory_only=True)
        nodes = r["nodes"]
        if r["status"] == "REFUTED":
            return dict(
                kind="counterexample",
                argument="Iterating the stated transition from its initial pair gives "
                + encode(nodes["witness"]),
                witness=nodes["witness"],
                dependencies=["integer iteration"],
                roles=["GENESIS", "COMPUTATIO"],
            )
        if r["status"] == "PROVED_BY_INDUCTION":
            equations = {
                k: v["predicate"]
                for k, v in nodes.items()
                if k.startswith("p") and k[1:].isdigit()
            }
            steps = {
                k: v["coefficients"] for k, v in nodes.items() if k.startswith("step")
            }
            return dict(
                kind="proof",
                argument="Set each predicate to zero: "
                + encode(equations)
                + ". Substitution at "
                + encode(task["data"]["initial"])
                + " gives zero for all. Expanding after one transition gives these linear combinations of the current residuals: "
                + encode(steps)
                + ". Hence simultaneous induction gives p0 at every natural index.",
                dependencies=["simultaneous induction", "integer ring laws"],
                roles=["GENESIS", "THEORIA", "SYNTHESIS"],
            )
        return dict(
            kind="failed", argument=encode(nodes.get("frontier", "No bounded closure"))
        )
    raise ValueError("use HERMES for open-ended theory")


def solve(packet):
    s = unpack(packet)
    task = s["problem"]["task"]
    if task["kind"] == "positivity":
        from .positivity import statement

        require(statement(task) == s["problem"]["original"], "statement mismatch")
    require(
        s["phase"] == "THEORY" and set(s["frontier"]) == {"target"} and not s["facts"],
        "open subordinate obligations or review",
    )
    method = (
        "algebra"
        if task["kind"] in ("identity", "recurrence_sum", "positivity")
        else "invariant"
    )
    require(s.get("required_method", method) == method, "wrong strategy")
    require(method not in s.get("retired", {}).get("target", []), "retired method")
    charge(s, method, digest(["derive", task]))
    result = derive(task)
    if result["kind"] == "failed":
        retry = advance(
            packet,
            dict(
                action="failed",
                argument=result["argument"],
                method=method,
                parent=packet["sha256"],
            ),
        )
        failed = unpack(retry)
        if "certificate" in result:
            failed["frontier"]["target"]["obstruction"] = result["certificate"][
                "trace"
            ][-1]["obstruction"]
            failed["frontier"]["target"]["excluded_degree"] = task.get("degree", 5)
            assess(failed, "target", method, "certificate_exclusion", True)
        failed["seen"].append(digest(["derive", task]))
        return seal(failed)
    s.update(phase="CANDIDATE", candidate=result, parent=packet["sha256"])
    return seal(s)


def audit(packet, anchor):
    """The verifier reconstructs the argument. Never trust imported statuses."""
    s = unpack(packet)
    require(
        s["phase"] in ("CANDIDATE", "AUDITED")
        and encode(anchor) == encode(s["problem"]),
        "candidate or trusted original required",
    )
    require(
        set(s["frontier"]) == {"target"} and not anchor.get("assumptions"),
        "open gaps or extra assumptions",
    )
    require(
        "task" in anchor,
        "free-text proof requires manual review; automatic promotion disabled",
    )
    task = anchor["task"]
    if task["kind"] == "positivity":
        from .positivity import statement, check

        require(statement(task) == anchor["original"], "statement mismatch")
        require(check(task, s["candidate"]), "invalid positivity certificate")
        expected = s["candidate"]["kind"]
    elif task["kind"] == "identity":
        from .identities import Identity, identity_search

        t = Identity.model_validate(task)
        require(t.text() == anchor["original"], "statement mismatch")
        _, status, w, cert = identity_search(t, 0, t.size())
        expected = "counterexample" if w else "proof"
    elif task["kind"] == "recurrence_sum":
        from .modules.genesis.telescoping import SumTask
        from .modules.theoretica.telescoping import check

        t = SumTask.model_validate(task)
        require(t.text() == anchor["original"], "statement mismatch")
        if "certificate" in s["candidate"]:
            require(check(t, s["candidate"]["certificate"]), "invalid construction")
        expected = "proof"
    else:
        require(
            task["kind"] == "orbit"
            and anchor["original"]
            == "For every n >= 0, the specified orbit satisfies goal = 0. "
            + encode(task["data"]),
            "orbit statement mismatch",
        )
        expected = s["candidate"]["kind"]
        require(expected in ("proof", "counterexample"), "unknown claim")
    result = derive(task)
    require(
        result["kind"] == expected and result["kind"] == s["candidate"]["kind"],
        "candidate does not establish goal or unsupported certificate",
    )
    if task["kind"] == "identity":
        require(result.get("witness") == w, "counterexample mismatch")
    elif task["kind"] == "orbit" and expected == "counterexample":
        check_orbit_witness(task, result["witness"])
    s.update(
        phase="AUDITED",
        checked=result,
        audit=dict(
            statement=s["lock"],
            candidate=digest(s["candidate"]),
            reconstructed=digest(result),
            scope="reconstructed solution only",
            submitted_argument="exact match"
            if encode(result) == encode(s["candidate"])
            else "not certified; replaced by independently reconstructed proof",
            gaps=[],
        ),
    )
    return seal(s)


def final(packet, anchor, mathlib=True):
    from .process import authorize

    with authorize(packet, anchor):
        require(
            anchor["task"]["kind"] != "positivity",
            "positivity needs manual formalization",
        )
        return _compile(unpack(packet), anchor, mathlib)


def _compile(s, anchor, mathlib):
    task = anchor["task"]
    from .modules.theoretica.orbit import certify

    if task["kind"] == "identity":
        from .identities import Identity, formal_identity

        source = formal_identity(
            Identity.model_validate(task), s["checked"].get("witness"), True
        )
    elif task["kind"] == "recurrence_sum":
        from .modules.genesis.telescoping import SumTask
        from .modules.theoretica.telescoping import source as sum_source

        source = sum_source(SumTask.model_validate(task), s["checked"]["certificate"])
    else:
        from .modules.polymath.orbit import investigate

        from .modules.theoretica.orbit import lean

        if s["checked"]["kind"] == "counterexample":
            p, start, a, b = orbit_data(task)
            source = lean(
                [p], [], start, a, b, witness_index=s["checked"]["witness"]["index"]
            )
        elif s["checked"].get("route") == "direct":
            source = lean(*direct_orbit(task))
        else:
            source = investigate(task["data"])["lean"]
    require(
        source
        and not re.search(r"\b(sorry|admit|axiom|unsafe|native_decide)\b", source),
        "forbidden proof",
    )
    try:
        receipt = certify(source, mathlib)
    except (OSError, ValueError, subprocess.SubprocessError) as err:
        s.update(phase="THEORY", candidate=None, formal_failure=str(err)[:400])
        s["frontier"]["target"]["review"] = (
            "Check the mathematical step and toolchain before retrying"
        )
        s.pop("audit")
        s.pop("checked")
        return seal(s)
    s.update(phase="VERIFIED", receipt=receipt, frontier={})
    return seal(s)


def status(packet, original=None):
    from .hermes import report

    out = report(packet)
    if original:
        require(digest(original) == packet["state"]["lock"], "wrong original")
    if original and out["phase"] == "VERIFIED":
        s = unpack(packet)
        require(s.pop("receipt", None) and not s["frontier"], "missing receipt")
        s.update(
            phase="AUDITED",
            frontier={
                "target": dict(
                    obstacle=original["obstacle"], sufficient=original["sufficient"]
                )
            },
        )
        packet = seal(s)
    if original and out["phase"] in ("AUDITED", "VERIFIED"):
        require(audit(packet, original) == packet, "invalid audit")
        out.update(
            percent=100,
            remaining=0,
            confidence="reconstructed",
            formal="receipt reported, not replayed"
            if out["phase"] == "VERIFIED"
            else "pending",
            next_role="STOP",
            route=None,
        )
    return out


def read(path):
    require(path and Path(path).stat().st_size <= 1048576, "expected file <= 1 MiB")
    return json.loads(Path(path).read_bytes())


def main():
    import sys

    if sys.argv[1:2] == ["aion"]:
        from .aion import main as persistence

        return persistence(sys.argv[2:])
    if sys.argv[1:] == ["doctor"]:
        from .diagnostics import inspect

        print(encode(inspect("arithmos.sqlite")))
        return
    if sys.argv[1:2] == ["--legacy"]:
        from .cli import legacy
        from .process import compatibility

        with compatibility():
            return legacy(sys.argv[2:])
    p = argparse.ArgumentParser(
        allow_abbrev=False, epilog="Use --legacy COMMAND for archived 1.1 operations."
    )
    p.add_argument(
        "action",
        choices="start route accept context solve audit final rank scan follow review handoff status select consult".split(),
    )
    p.add_argument("file")
    p.add_argument("--original")
    p.add_argument("--events")
    p.add_argument("--review")
    p.add_argument("--query", default="")
    p.add_argument("--total", type=int, default=24)
    p.add_argument("--per-method", type=int, default=6)
    p.add_argument("--output")
    p.add_argument("--archive")
    p.add_argument("--lean-only", action="store_true")
    a = p.parse_args()
    try:
        if a.output:
            require(not Path(a.output).exists(), "choose a new output file")
        doc = read(a.file)
        if a.action == "start":
            out = start(doc, a.total, a.per_method)
        elif a.action == "status":
            out = status(doc, read(a.original) if a.original else None)
        elif a.action == "consult":
            from .heuresis import consult

            request = read(a.events)

            def archive(key, rows):
                from .artifacts import store

                location = Path(a.archive) / (key + ".json")
                if location.exists():
                    require(digest(read(location)) == key, "archive conflict")
                else:
                    store(str(location), (encode(rows) + "\n").encode())

            out = consult(
                doc,
                request["stage"],
                request["query"],
                request.get("reason"),
                archive=archive if a.archive else None,
            )
        elif a.action == "select":
            from .heuresis import select

            out = select(doc, read(a.original) if a.original else None)
        elif a.action == "route":
            out = route(doc, a.query)
        elif a.action == "context":
            out = context(doc, a.query)
        elif a.action == "accept":
            out = accept(doc, read(a.events))
        elif a.action == "solve":
            out = solve(doc)
        elif a.action in ("review", "handoff"):
            out = (assisted if a.action == "review" else handoff)(
                doc, read(a.original), read(a.review)
            )
        elif a.action == "audit":
            out = audit(doc, read(a.original))
        elif a.action == "final":
            out = final(doc, read(a.original), not a.lean_only)
        else:
            from .heuresis import rank, scan, follow

            out = {"rank": rank, "scan": scan, "follow": follow}[a.action](doc)
        if a.output:
            from .artifacts import store

            store(a.output, (encode(out) + "\n").encode())
        else:
            print(encode(out))
    except (ValueError, KeyError, TypeError, OSError, AttributeError) as e:
        p.error(str(e))
