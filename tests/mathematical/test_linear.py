from arithmos.process import compatibility
import unittest, shutil
from arithmos.linear import Linear, solve_linear
from arithmos.ledger import create, Statement, advance, audit
from arithmos.verify import verify, formal


class LinearTests(unittest.TestCase):
    def test_grid(self):
        for a in range(1, 11):
            for b in range(1, 11):
                for c in range(41):
                    _, status, w, _ = solve_linear(
                        Linear(kind="linear", a=a, b=b, c=c), True
                    )
                    if w:
                        self.assertEqual(a * w["x"] + b * w["y"], c)
                    else:
                        self.assertEqual(status, "NO_SOLUTION")

    @unittest.skipUnless(shutil.which("lean"), "Lean unavailable")
    @compatibility()
    def test_formal(self):
        for c in (14, 15, 16, 0):
            p = create(
                Statement(
                    original="test",
                    source="fixture",
                    task=Linear(kind="linear", a=6, b=10, c=c),
                )
            )
            with self.assertRaises(ValueError):
                formal(p)
            advance(p)
            p["receipts"].append(verify(p))
            audit(p)
            p["witness"] = {"x": 2, "y": 9}
            with self.assertRaises(ValueError):
                audit(p)

    @compatibility()
    def test_limited_template(self):
        p = create(
            Statement(
                original="family",
                source="fixture",
                task=dict(kind="linear_family", a=2, b=3, c=2, step=1),
            )
        )
        advance(p)
        self.assertEqual(p["status"], "NO_AFFINE_TEMPLATE")
        audit(p)
        with self.assertRaises(ValueError):
            formal(p)

    @unittest.skipUnless(shutil.which("lean"), "Lean unavailable")
    @compatibility()
    def test_family(self):
        p = create(
            Statement(
                original="family",
                source="fixture",
                task=dict(kind="linear_family", a=6, b=10, c=16, step=22),
            )
        )
        advance(p)
        p["receipts"].append(verify(p))
        audit(p)
        p["discovery"]["slope"]["x"] += 1
        with self.assertRaises(ValueError):
            audit(p)
