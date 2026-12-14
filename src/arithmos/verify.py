from arithmos.process import formal_only
import hashlib
import io
import os
import shutil
import tempfile
import time
import zipfile
from pathlib import Path

from .artifacts import coverage, store
from .context import prior
from .domains import lean_task
from .identities import formal_identity
from .integrity import allowed_logs
from .invention import formal_map, formal_sum
from .ledger import Statement, audit, encode, graph
from .process import execute
from .publication import publish


def sha(data):
    return hashlib.sha256(data).hexdigest()


@formal_only
def positive(f):
    import math

    m = f.modulus
    if m > 32:
        raise ValueError("UNAVAILABLE: positive Lean certificates capped at modulus 32")

    def expr(x):
        term = f"({f.coeff[-1]}:Int)"
        for a in reversed(f.coeff[:-1]):
            term = f"(({a}:Int) + {x} * {term})"
        return term

    lhs = expr("(n:Int)")
    rhs = expr("r")
    if len(f.coeff) == 1:
        return f"theorem result : ∀ n : Nat, n % {f.step} = 0 → {lhs} % {m} = 0 := by\n  intro n hn\n  decide\n#print axioms result\n"
    steps = "    apply stepCong _ _ _ _ _ _ h\n" * (len(f.coeff) - 1)
    rs = range(0, m, math.gcd(f.step, m))
    cases = " ∨ ".join(f"r = {i}" for i in rs)
    branches = " | ".join("hr" for i in rs)
    return f"""theorem stepCong (a x y u v m : Int) (h : x % m = y % m) (e : u % m = v % m) :
    (a + x*u) % m = (a + y*v) % m := by
  rw [Int.add_emod a (x*u), Int.add_emod a (y*v), Int.mul_emod x u, Int.mul_emod y v, h, e]
theorem result : ∀ n : Nat, n % {f.step} = 0 → {lhs} % {m} = 0 := by
  intro n hn
  let r := (n:Int) % {m}
  have h : (n:Int) % {m} = r % {m} := (Int.emod_emod _ _).symm
  have e : {lhs} % {m} = {rhs} % {m} := by
{steps}    rfl
  rw [e]
  have cases : {cases} := by dsimp only [r]; omega
  rcases cases with {branches} <;> rw [hr] <;> decide
#print axioms result
"""


@formal_only
def formal(p):
    audit(p)
    return generate(p)


@formal_only
def generate(p):
    task = Statement.model_validate(p["statement"]).task
    if task and task.kind == "progression":
        from .periodic import formal_progression

        return formal_progression(task, p["status"], p["discovery"])
    if task and task.kind == "linear_family":
        from .linear import formal_family

        if p["status"] != "AFFINE_WITNESSES":
            raise ValueError("no affine witnesses")
        return formal_family(task, p["discovery"])
    if task and task.kind == "linear":
        from .linear import formal_linear

        if p["status"] not in ("EXISTENCE_WITNESS", "NO_SOLUTION"):
            raise ValueError("solve before formalizing")
        return formal_linear(task, p["witness"])
    if task and task.kind == "identity":
        return formal_identity(task, p["witness"], p["discovery"])
    if task and task.kind == "map":
        return formal_map(task, p["discovery"])
    if task and task.kind == "power_sum" and p["discovery"]:
        return formal_sum(task.exponent, p["discovery"])
    if task:
        return lean_task(task, p["witness"])
    if not p["witness"]:
        if p["status"] not in (
            "NEWTON_CERTIFICATE",
            "LIBRARY_DERIVATION",
            "RESIDUE_CERTIFICATE",
        ):
            raise ValueError("no certificate")
        return positive(Statement.model_validate(p["statement"]).formula)
    f = Statement.model_validate(p["statement"]).formula
    n = p["witness"]["n"]

    def expr(x):
        return " + ".join(f"({a}:Int)*({x}:Int)^{i}" for i, a in enumerate(f.coeff))

    return f"""theorem witness : ¬ (∀ n : Nat, n % {f.step} = 0 → ({expr("n")}) % {f.modulus} = 0) := by
  intro h
  have bad := h {n} (by decide)
  exact (by decide : ¬ ({expr(n)}) % {f.modulus} = 0) bad
#print axioms witness
"""


@formal_only
def verify(p):
    src = formal(p)
    extended = (p["statement"].get("task") or {}).get("kind") in (
        "map",
        "power_sum",
        "identity",
    )
    required = "4.24.0" if extended else "4.12.0"
    lean = shutil.which(os.getenv("ARITHMOS_LEAN24", "lean") if extended else "lean")
    if not lean:
        raise ValueError("UNAVAILABLE: lean " + required)
    logs = []
    for _ in range(2):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "Check.lean").write_text(src)

            def run(arg):
                return execute(lean, [arg], d)

            version = run("--version").stdout.strip()
            if f"version {required}," not in version:
                raise ValueError(
                    "expected Lean " + required + " (use ARITHMOS_LEAN24 for 4.24)"
                )
            r = run("Check.lean")
            if r.stderr or r.stdout.strip() not in allowed_logs(
                p["witness"],
                extended
                or (p["statement"].get("task") or {}).get("kind")
                in ("linear", "linear_family", "progression"),
            ):
                raise ValueError("axiom audit failed")
            logs.append(r.stdout.strip())
    return dict(
        statement=p["lock"],
        proof_sha256=sha(src.encode()),
        formal_sha256=sha(src.split("theorem ")[-1].split(" := by")[0].encode()),
        kernel=version,
        command="lean Check.lean",
        exit_status=0,
        mathlib=None,
        dependencies=["Init"],
        sandbox="fresh cwd, process timeout, Linux resource limits",
        logs=logs,
        scope="generated formula only",
        time_ns=time.time_ns(),
        independent_kernel=False,
    )


def report(p):
    audit(p)
    f = Statement.model_validate(p["statement"]).formula
    task = Statement.model_validate(p["statement"]).task
    t = p["triage"]
    lines = [
        "# ARITHMOS 1.1 research record",
        "## Locked question",
        encode(p["statement"]["original"]),
        p["lock"],
        "## Scope",
        f.text() if f else task.text() if task else "Manual only",
        "Correspondence to the original wording is unreviewed. Literature status and originality remain uncertain.",
        "## Executable result",
        p["status"],
    ]
    if task:
        lines.extend(
            [
                "## Scope of computation",
                t["method"],
                f"Indices [0, {p['cursor']})"
                + (" with n = 2i+4" if task.kind == "goldbach" else ""),
                t["obligations"][0],
                encode(p["discovery"] or p["witness"] or {}),
            ]
        )
    if f:
        lines.extend(
            [
                f"Tested n = {f.step}k for 0 ≤ k < {p['cursor']}. Period {f.period()}.",
                "Increasing k by the period changes n by a multiple of the modulus. Integer polynomials preserve congruence, so a complete period suffices.",
            ]
        )
        if p.get("discovery"):
            lines.append(
                "For Q(k) = P(step k), Newton interpolation gives Q(k) = Σ ΔʲQ(0) binom(k,j). Each difference is an integer combination of values and conversely. Thus the gcd of the differences equals the gcd of all values (zero for the zero polynomial). Coefficients and gcd follow."
            )
            lines.append(encode(p["discovery"]))
        if p["witness"]:
            lines.append("Direct substitution gives " + encode(p["witness"]))
        if t["closed"]:
            lines.append(
                "Each contributing lemma holds by its recorded complete period. On the target domain its polynomial agrees with the target modulo the indicated divisor by the recorded bridge remainders over a complete residue system. Their least common multiple gives the target modulus."
            )
        lines.extend(["## Local lemma search", encode(t)])
    lines.extend(
        [
            "## Origin and strategy",
            encode(dict(origin=p.get("origin"), policy=p.get("policy_version"))),
            "## Coverage",
            encode(coverage(p["runs"])),
            "## Sources",
            encode(prior(p)),
            "## Dependency review",
            encode(graph(p)),
            "## Formal receipts",
            encode(p["receipts"]),
            "Human review required before publication.",
        ]
    )
    return "\n\n".join(lines) + "\n"


def bundle(p, path, article=False):
    files = {
        "state.json": encode(p).encode(),
        "report.md": report(p).encode(),
        "graph.dot": graph(p)["dot"].encode(),
        "README.txt": b"Install pydantic==2.13.4 in Python 3.12. Run python -m arithmos.cli --legacy replay state.json. For formal receipts put Lean 4.12.0 on PATH or set ARITHMOS_LEAN24 to the Lean 4.24.0 executable for map, identity and power_sum. Review code before running.",
    }
    if (
        p["status"] == "AFFINE_WITNESSES"
        or (
            (p["statement"].get("task") or {}).get("kind") == "progression"
            and p["discovery"]
        )
        or (
            (p["statement"].get("task") or {}).get("kind") == "linear"
            and p["status"] == "NO_SOLUTION"
        )
        or (
            p["discovery"]
            and (p["statement"].get("task") or {}).get("kind")
            in ("map", "power_sum", "identity")
        )
        or (
            p["witness"]
            and (p["statement"].get("task") or {}).get("kind") != "goldbach"
        )
        or (
            p["statement"]["formula"]
            and p["status"] != "UNRESOLVED"
            and p["statement"]["formula"]["modulus"] <= 32
        )
    ):
        files["Check.lean"] = formal(p).encode()
    if article:
        files.update(publish(p))
    files["requirements.txt"] = b"pydantic==2.13.4\n"
    files["verification-receipts/lean.json"] = encode(p["receipts"]).encode()
    files["experiments/runs.json"] = encode(p["runs"]).encode()
    base = Path(__file__).parent
    for pattern in ("*.py", "core/*.toml"):
        for src in base.rglob(pattern):
            files["arithmos/" + src.relative_to(base).as_posix()] = src.read_bytes()
    files["SHA256SUMS"] = "".join(
        sha(v) + "  " + k + "\n" for k, v in files.items()
    ).encode()
    contents = io.BytesIO()
    with zipfile.ZipFile(contents, "w", zipfile.ZIP_DEFLATED) as z:
        for k, v in files.items():
            z.writestr(k, v)
    store(path, contents.getvalue())
    return sha(contents.getvalue())
