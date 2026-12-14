"""Construct kernel expressions from data. No caller-provided Lean commands."""

from arithmos.process import formal_only
import os
import re
import shutil
import tempfile
from pathlib import Path

from ...ledger import digest, encode
from ...process import execute
from ...verify import sha


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(
        r"[a-zA-Z_][a-zA-Z_0-9']{0,63}", value
    ):
        raise ValueError("invalid identifier")
    return value


def lean_name(value):
    if not isinstance(value, str) or len(value) > 256:
        raise ValueError("invalid constant")
    parts = value.split(".")
    if len(parts) > 12:
        raise ValueError("constant path too deep")
    result = "Name.anonymous"
    for part in parts:
        result = f'(Name.str {result} "{identifier(part)}")'
    return result


def level(value):
    if type(value) != int or not 0 <= value <= 8:
        raise ValueError("concrete universe expected")
    return "(Level.succ " * value + "Level.zero" + ")" * value


def term(node, scope=(), depth=0):
    if depth > 64 or not isinstance(node, list) or not node:
        raise ValueError("invalid kernel expression")
    op, *args = node
    if op == "var" and len(args) == 1:
        return f"(mkBVar {scope.index(identifier(args[0]))})"
    if op == "sort" and len(args) == 1:
        return f"(mkSort {level(args[0])})"
    if (
        op == "nat"
        and len(args) == 1
        and type(args[0]) is int
        and 0 <= args[0] < 10**100
    ):
        return f"(mkNatLit {args[0]})"
    if op == "const" and 1 <= len(args) <= 9:
        levels = ", ".join(level(x) for x in args[1:])
        return f"(mkConst {lean_name(args[0])} [{levels}])"
    if op in ("lam", "pi") and len(args) == 3:
        name = identifier(args[0])
        if name in scope:
            raise ValueError("shadowed binder")
        domain = term(args[1], scope, depth + 1)
        body = term(args[2], (name, *scope), depth + 1)
        constructor = "mkLambda" if op == "lam" else "mkForall"
        return f"({constructor} {lean_name(name)} .default {domain} {body})"
    if op == "app" and 2 <= len(args) <= 32:
        fn = term(args[0], scope, depth + 1)
        rest = ", ".join(term(x, scope, depth + 1) for x in args[1:])
        return f"(mkAppN {fn} #[{rest}])"
    raise ValueError("unsupported kernel expression")


@formal_only
def source(doc):
    if (
        not isinstance(doc, dict)
        or set(doc) != {"goal", "proof"}
        or len(encode(doc)) > 32000
    ):
        raise ValueError("provide a goal and proof within 32k characters")
    goal = term(doc["goal"])
    proof = term(doc["proof"])
    return f"""import Lean
open Lean
set_option maxRecDepth 1024
run_meta do
  let target := {goal}
  let cert := {proof}
  unless ← Meta.isProp target do throwError "expected a proposition"
  addDecl <| .thmDecl {{ name := `arithmosResult, levelParams := [], type := target, value := cert }}
#print axioms arithmosResult
"""


@formal_only
def verify_term(doc):
    src = source(doc)
    lean = shutil.which(os.getenv("ARITHMOS_LEAN24", "lean"))
    if not lean:
        raise ValueError("Lean 4.24.0 unavailable")
    runs = []
    for _ in range(2):
        with tempfile.TemporaryDirectory() as d:
            version = execute(lean, ["--version"], d).stdout.strip()
            if not version.startswith("Lean (version 4.24.0,"):
                raise ValueError("Lean 4.24.0 required")
            Path(d, "Check.lean").write_text(src, encoding="utf8")
            process = execute(lean, ["Check.lean"], d)
            output = process.stdout.strip()
            if process.stderr:
                raise ValueError("unexpected compiler diagnostics")
            axioms = []
            if output != "'arithmosResult' does not depend on any axioms":
                match = re.fullmatch(
                    r"'arithmosResult' depends on axioms: \[([A-Za-z., ]+)\]", output
                )
                if not match:
                    raise ValueError("unexpected kernel output")
                axioms = match[1].split(", ")
                if set(axioms) - {"Classical.choice", "propext", "Quot.sound"}:
                    raise ValueError("unapproved axiom")
            runs.append({"kernel": version, "axioms": axioms})
    if runs[0] != runs[1]:
        raise ValueError("non-reproducible proof")
    return {
        "status": "KERNEL_CHECKED",
        "goal_hash": digest(doc["goal"]),
        "proof_hash": digest(doc["proof"]),
        "source_hash": sha(src.encode()),
        "runs": runs,
        "scope": "exact encoded proposition",
    }
