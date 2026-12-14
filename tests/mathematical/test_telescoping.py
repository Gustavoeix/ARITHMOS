import os
import unittest
from unittest.mock import patch
from arithmos.discovery import audit, final, solve, start
from arithmos.hermes import seal
from arithmos.modules.genesis.telescoping import SumTask, synthesize
from arithmos.modules.theoretica.telescoping import check, evaluate


def problem(**kw):
    t = SumTask.model_validate(
        dict(
            dict(
                kind="recurrence_sum",
                a=[1],
                b=[1],
                c=[1],
                weight=[1],
                power=2,
                degree=4,
            ),
            **kw,
        )
    )
    return dict(
        task=t.model_dump(),
        original=t.text(),
        obstacle="Cancel the mixed term.",
        sufficient="An exact first difference.",
    )


class Telescoping(unittest.TestCase):
    def test_mixed(self):
        doc = problem()
        with patch(
            "arithmos.modules.theoretica.telescoping.source", side_effect=AssertionError
        ):
            c = audit(solve(start(doc)), doc)["state"]["checked"]["certificate"]
        self.assertTrue(any(c["Y"]))
        self.assertTrue(any(c["R"]))

        def F(n, x, y):
            return sum(
                evaluate(c[k], n) * m
                for k, m in zip("XYZPQR", (x * x, x * y, y * y, x, y, 1))
            )

        for x, y in [(7, -3), (0, 0), (-11, -5)]:
            initial = F(0, x, y)
            total = 0
            for n in range(30):
                self.assertEqual(F(n, x, y) - initial, c["scale"] * total)
                total += x * x
                x, y = y, x + y + 1

    def test_bounded_failure(self):
        p = problem(degree=0)
        s = solve(start(p))["state"]
        self.assertEqual(s["phase"], "THEORY")
        self.assertIn("obstruction", s["frontier"]["target"])
        self.assertIsNone(s["candidate"])
        t = SumTask.model_validate(p["task"])
        cert = synthesize(t)
        self.assertFalse(check(t, cert))
        cert["trace"][-1]["obstruction"] = {}
        with self.assertRaises(ValueError):
            check(t, cert)

    def test_corruption(self):
        p = problem()
        for field in ("X", "Y", "R", "scale", "trace"):
            s = solve(start(p))["state"]
            c = s["candidate"]["certificate"]
            if field == "trace":
                c[field][0]["obstruction"] = {}
            elif field == "scale":
                c[field] = 0
            else:
                c[field][0] += 1
            with self.assertRaises(ValueError):
                audit(seal(s), p)

    def test_variable_coefficients(self):
        # Difference of consecutive second-state terms minus first-state increment.
        p = problem(a=[2], b=[0, 1], c=[0], weight=[1, 1], power=1)
        t = SumTask.model_validate(p["task"])
        self.assertTrue(check(t, synthesize(t)))

    def test_statement(self):
        p = problem()
        p["original"] = p["original"].replace("integer", "positive")
        with self.assertRaises(ValueError):
            audit(solve(start(p)), p)

    @unittest.skipUnless(os.environ.get("ARITHMOS_LEAN24"), "requires Lean 4.24")
    def test_final(self):
        for p in (problem(), problem(power=1, weight=[2, 1], c=[1, 2])):
            s = final(
                audit(solve(start(p)), p), p, bool(os.getenv("ARITHMOS_MATHLIB_PATH"))
            )["state"]
            self.assertEqual(s["phase"], "VERIFIED", s.get("formal_failure"))
