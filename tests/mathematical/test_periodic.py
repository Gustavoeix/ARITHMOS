from arithmos.process import compatibility
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from arithmos.ledger import create, Statement, advance, audit
from arithmos.periodic import Progression, synthesize
from arithmos.verify import formal, verify


def project(a=2, b=3, c=2, step=1, budget=100):
    t = Progression(kind="progression", a=a, b=b, c=c, step=step)
    return create(Statement(original=t.text(), source="test", task=t), budget=budget)


class Periodic(unittest.TestCase):
    @compatibility()
    def test_resume_and_tampering(self):
        p = project()
        advance(p, 1)
        self.assertEqual(p["state"], "PAUSED")
        with self.assertRaises(ValueError):
            formal(p)
        advance(p, 1)
        self.assertEqual(p["discovery"]["period"], 2)
        p["discovery"]["bases"][1]["x"] += 1
        with self.assertRaises(ValueError):
            audit(p)

    def test_budget(self):
        p = project(15, 16, 210, budget=8)
        advance(p)
        self.assertEqual(p["state"], "EXHAUSTED")
        self.assertEqual(p["status"], "UNRESOLVED")
        self.assertIsNone(p["discovery"])

    def test_late_gap(self):
        p = project(7, 11, 58)
        advance(p)
        self.assertEqual(p["discovery"], dict(n=1, value=59))
        self.assertEqual(p["status"], "REFUTED")
        p["discovery"]["n"] = 0
        with self.assertRaises(ValueError):
            audit(p)

    def test_enumeration(self):
        for a in range(1, 7):
            for b in range(1, 7):
                achievable = {a * x + b * y for x in range(61) for y in range(61)}
                for c in range(12):
                    for step in range(1, 5):
                        t = Progression(kind="progression", a=a, b=b, c=c, step=step)
                        end, status, _, proof = synthesize(t, 0, t.bound())
                        gap = next(
                            (i for i in range(12) if c + step * i not in achievable),
                            None,
                        )
                        if gap is not None:
                            self.assertEqual((status, proof["n"]), ("REFUTED", gap))
                        else:
                            self.assertEqual(status, "PERIODIC_WITNESSES")
                            self.assertEqual(
                                end,
                                next(i for i in range(1, 7) if i * step in achievable),
                            )
                            for n in (0, 1, 9, 1000001):
                                q, r = divmod(n, end)
                                x, y = [
                                    proof["bases"][r][k] + q * proof["slope"][k]
                                    for k in ("x", "y")
                                ]
                                self.assertEqual(a * x + b * y, c + step * n)

    def test_extension(self):
        with tempfile.TemporaryDirectory() as d:

            def run(*args):
                return json.loads(
                    subprocess.check_output(
                        [sys.executable, "-m", "arithmos.cli", "--legacy", "--db", d + "/db", *args]
                    )
                )

            run(
                "project",
                "create",
                "parent",
                "--file",
                str(Path(__file__).resolve().parents[2] / "examples/parity.json"),
            )
            run("research", "start", "parent")
            parent = run("project", "inspect", "parent")
            run("project", "extend", "parent", "--child", "child")
            run("research", "start", "child")
            p = run("project", "inspect", "child")
            self.assertEqual(p["status"], "PERIODIC_WITNESSES")
            self.assertIn(parent["lock"], p["statement"]["source"])
            self.assertEqual(run("project", "inspect", "parent"), parent)

    @unittest.skipUnless(shutil.which("lean"), "Lean unavailable")
    @compatibility()
    def test_formal(self):
        for args in [(2, 3, 2), (7, 11, 58), (15, 16, 210)]:
            p = project(*args)
            advance(p)
            p["receipts"].append(verify(p))
            audit(p)

    def test_witness(self):
        from arithmos.periodic import evaluate_progression

        p = project()
        with self.assertRaises(ValueError):
            evaluate_progression(p, 0)
        advance(p)
        for n in (0, 1, 2, 101, 10**100 - 1):
            result = evaluate_progression(p, n)
            self.assertEqual(2 * result["x"] + 3 * result["y"], 2 + n)
        for n in (-1, True, 10**100, None):
            with self.assertRaises(ValueError):
                evaluate_progression(p, n)
        p["discovery"]["period"] = 1
        with self.assertRaises(ValueError):
            evaluate_progression(p, 1)
