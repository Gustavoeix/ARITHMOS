"""Generate one universal Lean theorem, keeping the unsolved residues explicit."""

from arithmos.process import formal_only
import os
import shutil
import tempfile
from pathlib import Path

from ...integrity import allowed_logs
from ...process import execute
from ...verify import sha
from .checker import check, review

NEXT = {1: 4, 4: 12, 12: 24, 24: 120, 120: 840, 840: 9240}


def polynomial(p):
    return "(" + " + ".join(str(c) + "*k" * i for i, c in enumerate(p)) + ")"


@formal_only
def source(rows):
    summary = review(rows)
    if not rows:
        raise ValueError("empty certificate")
    missing = summary["missing"]
    if len(missing) > 64:
        raise ValueError("finish the search before formalizing")
    exceptions = f"({missing} : List Nat).contains (n % 9240) = true"
    lines = [
        "def Good (n : Nat) : Prop :=",
        "  (∃ x y z : Nat, 0 < x ∧ 0 < y ∧ 0 < z ∧ 4*x*y*z = n*(x*y+x*z+y*z)) ∨",
        "  " + exceptions,
    ]
    cert = {(row["m"], row["r"]): row["polys"] for row in rows}

    def emit(m, r):
        label = f"case_{m}_{r}"
        head = f"theorem {label} (k : Nat) : Good ({m}*k+{r}) := by"
        if (m, r) in cert:
            x, y, z = map(polynomial, cert[m, r])
            lines.extend(
                [
                    head,
                    "  apply Or.inl",
                    f"  refine ⟨{x}, {y}, {z}, ?_, ?_, ?_, ?_⟩",
                    "  · omega",
                    "  · omega",
                    "  · omega",
                    "  · grind",
                ]
            )
        elif m == 9240:
            lines.extend(
                [
                    head,
                    "  apply Or.inr",
                    f"  rw [show ({m}*k+{r}) % {m} = {r % m} by omega]",
                    "  decide",
                ]
            )
        else:
            child = NEXT[m]
            f = child // m
            branches = [emit(child, r + m * i) for i in range(f)]
            lines.append(head)
            for i, branch in enumerate(branches):
                prefix = "  "
                if i + 1 < f:
                    lines.append(f"  by_cases h{i} : k % {f} = {i}")
                    prefix += "· "
                lines.append(
                    f"{prefix}rw [show {m}*k+{r} = {child}*(k/{f})+{r + m * i} by omega]"
                )
                lines.append(" " * len(prefix) + f"exact {branch} (k/{f})")
        return label

    emit(1, 2)
    lines.extend(
        [
            "theorem result (n : Nat) (h : 2 ≤ n) : Good n := by",
            "  have e : 1*(n-2)+2=n := by omega",
            "  rw [← e]",
            "  exact case_1_2 (n-2)",
            "#print axioms result",
        ]
    )
    return "\n".join(lines) + "\n"


def verify_cover(rows):
    return compile_twice(
        source(rows), "positive denominators outside the stated exceptions"
    )


@formal_only
def compile_twice(src, scope):
    lean = shutil.which(os.getenv("ARITHMOS_LEAN24", "lean"))
    if not lean:
        raise ValueError("Lean 4.24.0 unavailable")
    logs = []
    for _ in range(2):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "Check.lean").write_text(src, encoding="utf8")
            kernel = execute(lean, ["--version"], d).stdout.strip()
            if not kernel.startswith("Lean (version 4.24.0,"):
                raise ValueError("Lean 4.24.0 required")
            result = execute(lean, ["Check.lean"], d)
            if result.stderr or result.stdout.strip() not in allowed_logs(None, True):
                raise ValueError("unexpected Lean output")
            logs.append(result.stdout.strip())
    if logs[0] != logs[1]:
        raise ValueError("inconsistent replay")
    return {
        "kernel": kernel,
        "sha256": sha(src.encode()),
        "logs": logs,
        "scope": scope,
    }


@formal_only
def lifted_source(row):
    m, r = row["m"], row["r"]
    check(m, r, row["polys"])
    x, y, z = map(polynomial, row["polys"])
    return f"""theorem result (k : Nat) : ∃ x y z : Nat, 0 < x ∧ 0 < y ∧ 0 < z ∧
    4*x*y*z = ({m}*k+{r})*(x*y+x*z+y*z) := by
  refine ⟨{x}, {y}, {z}, ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
#print axioms result
"""


@formal_only
def batch_source(rows):
    if not 1 <= len(rows) <= 8:
        raise ValueError("batch size")
    goals = []
    proofs = []
    for row in rows:
        m, r = row["m"], row["r"]
        check(m, r, row["polys"])
        goals.append(
            f"(∃ x y z : Nat, 0 < x ∧ 0 < y ∧ 0 < z ∧ 4*x*y*z = ({m}*k+{r})*(x*y+x*z+y*z))"
        )
        x, y, z = map(polynomial, row["polys"])
        proofs.extend(
            [
                f"  · refine ⟨{x}, {y}, {z}, ?_, ?_, ?_, ?_⟩",
                "    · omega",
                "    · omega",
                "    · omega",
                "    · grind",
            ]
        )
    if len(goals) == 1:
        return lifted_source(rows[0])
    return (
        "set_option maxHeartbeats 2000000 in\ntheorem result (k : Nat) :\n  "
        + " ∧\n  ".join(goals)
        + " := by\n  refine ⟨"
        + ", ".join(["?_"] * len(rows))
        + "⟩\n"
        + "\n".join(proofs)
        + "\n#print axioms result\n"
    )
