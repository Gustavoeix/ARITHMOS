from arithmos.process import compatibility
import unittest
import shutil
from unittest.mock import patch
from arithmos.ledger import Ledger, Statement, advance, create, audit
from arithmos.periodic import Progression, synthesize
from arithmos.residue_policy import manage, BASE, measure
from arithmos.evolution import configure
from arithmos.verify import verify


def job(c):
    t = Progression(kind="progression", a=2, b=3, c=c, step=1)
    return create(Statement(original=t.text(), task=t, source="fixture"))


class Reuse(unittest.TestCase):
    def setUp(self):
        self.l = Ledger(":memory:")
        self.addCleanup(self.l.db.close)
        self.l.db.execute("BEGIN")

    def test_invalid_entries(self):
        t = Progression(kind="progression", a=4, b=6, c=8, step=2)
        for table in [{"0": 3}, {"2": 1}, {"0": False}]:
            with self.assertRaises(ValueError):
                measure(t, table)

    def test_partial(self):
        for c in range(20):
            t = Progression(kind="progression", a=4, b=6, c=c, step=2)
            expected = synthesize(t, 0, t.bound(), review=True)
            for table in ({"0": 0}, {"0": 0, "4": 1, "2": 2}):
                self.assertEqual(measure(t, table)[0], expected)

    def test_unverified(self):
        for k in ("a", "b"):
            p = job(2)
            advance(p)
            self.l.save(k, p, "fixture", True)
        with self.assertRaisesRegex(ValueError, "verified positive"):
            manage(self.l, "evaluate", members=["a", "b"])

    def test_stale_and_regression(self):
        with patch(
            "arithmos.residue_policy.evaluate",
            side_effect=[
                dict(eligible=True, sources={}),
                dict(eligible=False, sources={}),
                dict(eligible=False, sources={}),
                dict(eligible=False, sources={}),
            ],
        ):
            for _ in range(2):
                key = manage(self.l, "evaluate")["version"]
                with self.assertRaises(ValueError):
                    manage(self.l, "promote", key)
                self.assertEqual(manage(self.l, "status")["active"], BASE)

    @unittest.skipUnless(shutil.which("lean"), "Lean unavailable")
    @compatibility()
    def test_promotion(self):
        for c in (2, 4):
            p = job(c)
            advance(p)
            p["receipts"].append(verify(p))
            self.l.save(str(c), p, "fixture", True)
        result = manage(self.l, "evaluate", members=["2", "4"])
        self.assertTrue(result["evaluation"]["eligible"])
        self.assertEqual(result["active"], BASE)
        manage(self.l, "promote", result["version"])
        p = configure(self.l, job(5))
        self.assertEqual(p["residue_version"], result["version"])
        manage(self.l, "rollback", BASE)
        self.assertNotIn("residues", configure(self.l, job(5)))
        with patch("arithmos.periodic.solve_linear", side_effect=AssertionError):
            advance(p)
        p["receipts"].append(verify(p))
        audit(p)
        p["residues"]["0"] = 1
        with self.assertRaises(ValueError):
            audit(p)
