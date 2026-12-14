from arithmos.process import compatibility
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from arithmos.evolution import BASE, configure, evolution, family, registry
from arithmos.identities import Identity
from arithmos.invention import MapTask, check, routes, search
from arithmos.lab import laboratory
from arithmos.ledger import Ledger, Statement, advance, audit, create
from arithmos.scheduler import migrate, overnight
from arithmos.verify import formal, verify


def project(name):
    return create(
        Statement.model_validate_json(Path("examples/" + name + ".json").read_bytes()),
        profile="MAXIMUM",
        budget=2500,
    )


has_lean = shutil.which(os.getenv("ARITHMOS_LEAN24", "lean-4.24.0"))


class Discovery(unittest.TestCase):
    def test_identity_inputs(self):
        for text in [
            "x+foo()",
            "x**100",
            "x**y",
            "x/2",
            "x.__class__",
            "x;import sys",
            "x & y",
            "x**6*x",
            "x^2",
            "x+[1]",
            "x #hello\nimport os",
        ]:
            with self.assertRaises(ValueError):
                Identity(kind="identity", left=text, right="x")

    @compatibility()
    def test_checked_identity(self):
        p = project("identity")
        advance(p, 10)
        self.assertEqual(p["status"], "UNRESOLVED")
        with self.assertRaises(ValueError):
            formal(p)
        advance(p)
        self.assertEqual(p["cursor"], 625)
        self.assertEqual(p["status"], "SYMBOLIC_IDENTITY")

    def test_domain(self):
        for terms in [
            [dict(x=4, c=2)],
            [dict(x=1, c=1)] * 2,
            [dict(x=-1, c=1)],
            [dict(c=0)],
        ]:
            with self.assertRaises(ValueError):
                MapTask(kind="map", first=terms, second=[])

    def test_nonlinear(self):
        p = project("shear")
        advance(p, 4)
        self.assertEqual(p["status"], "UNRESOLVED")
        advance(p)
        self.assertEqual(p["discovery"]["degree"], 3)
        t = Statement.model_validate(p["statement"]).task
        p["discovery"]["terms"][0]["c"] += 2
        with self.assertRaises(ValueError):
            check(t, p["discovery"])
        with self.assertRaises(ValueError):
            audit(p)

    def test_telescope(self):
        p = project("telescope")
        advance(p)
        self.assertEqual(p["discovery"]["scale"], 4)
        self.assertEqual([v["c"] for v in p["discovery"]["terms"]], [1, -2, 1])

    @compatibility()
    def test_no_invention(self):
        t = MapTask(kind="map", first=[dict(c=2, x=1)], second=[dict(c=3, y=1)])
        p = create(Statement(original=t.text(), task=t, source="test"))
        advance(p)
        self.assertEqual(p["status"], "UNRESOLVED")
        self.assertIsNone(p["discovery"])
        with self.assertRaises(ValueError):
            formal(p)

    def test_translation(self):
        for i in range(3, 30):
            for s in (-1, 1):
                t = family(i, s, 3)
                cert = search(t, 0, len(routes(t)))[3]
                self.assertEqual(cert["sign"], s)
                check(t, cert)

    @unittest.skipUnless(has_lean, "optional Lean 4.24")
    @compatibility()
    def test_kernels(self):
        for name in ("identity", "pell", "shear", "telescope", "sum"):
            p = project(name)
            advance(p)
            p["receipts"] = [verify(p)]
            audit(p)
            p["receipts"][0]["logs"] = ["sorryAx"] * 2
            with self.assertRaises(ValueError):
                audit(p)

    @unittest.skipUnless(has_lean, "optional Lean 4.24")
    @compatibility()
    def test_false_identity(self):
        p = create(
            Statement(
                original="square",
                source="test",
                task=dict(kind="identity", left="(x+y)**2", right="x**2+y**2"),
            )
        )
        advance(p)
        self.assertEqual(p["status"], "REFUTED")
        self.assertEqual(
            verify(p)["logs"][0], "'witness' does not depend on any axioms"
        )


class Adaptive(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        path = Path(d.name, "db")
        self.l = Ledger(path)
        self.addCleanup(self.l.db.close)
        self.a = SimpleNamespace(
            id="demo",
            action="create",
            generate=6,
            members=[],
            profile="LOW",
            budget=32,
            db=str(path),
            duration="1m",
            limit=32,
        )
        with self.l.db:
            migrate(self.l.db)
            self.l.db.execute("BEGIN IMMEDIATE")
            laboratory(self.l, self.a)

    def run_lab(self):
        return overnight(self.l, "@!lab-demo", self.a, laboratory)

    def test_insufficient(self):
        with self.assertRaises(ValueError):
            evolution(self.l, "evaluate", "")
        self.assertEqual(registry(self.l)["active"], BASE)

    def test_no_lean(self):
        with patch("arithmos.lab.verify", side_effect=ValueError("unavailable")):
            self.assertEqual(self.run_lab()["reason"], "BLOCKED")
        self.assertEqual(len(self.l.load("@!lab-demo")["blocked"]), 6)
        self.assertFalse(self.l.load("demo-map-1")["receipts"])

    @unittest.skipUnless(has_lean, "optional Lean 4.24")
    @compatibility()
    def test_rollback(self):
        self.a.limit = 2
        self.assertEqual(self.run_lab()["reason"], "CASE_CAP")
        self.a.limit = 30
        self.assertEqual(self.run_lab()["reason"], "DONE")
        p = self.l.load("demo-map-1")
        with self.l.db:
            self.l.db.execute("BEGIN IMMEDIATE")
            r = evolution(self.l, "evaluate", "")
            self.assertTrue(r["evaluation"]["eligible"])
            with self.assertRaises(ValueError):
                evolution(self.l, "promote", "invalid")
            evolution(self.l, "promote", r["version"])
            q = configure(self.l, project("pell"))
            self.assertEqual(q["policy_version"], r["version"])
            self.assertEqual(p, self.l.load("demo-map-1"))
            evolution(self.l, "rollback", BASE)
            self.assertEqual(registry(self.l)["active"], BASE)

    @unittest.skipUnless(has_lean, "optional Lean 4.24")
    @compatibility()
    def test_generalization(self):
        with self.l.db:
            self.l.db.execute("BEGIN IMMEDIATE")
            self.a.id = "general"
            self.a.generalize = True
            self.a.budget = 500
            self.a.limit = 500
            laboratory(self.l, self.a)
        self.assertEqual(
            overnight(self.l, "@!lab-general", self.a, laboratory)["reason"], "DONE"
        )
        for suffix in ("plus", "minus"):
            p = self.l.load("general-law-" + suffix)
            self.assertEqual(p["status"], "SYMBOLIC_IDENTITY")
            self.assertIn("z", p["discovery"]["variables"])
            self.assertEqual(len(p["origin"]["parents"]), 3)
            self.assertTrue(p["receipts"])

    def test_regression_veto(self):
        from arithmos.evolution import assess

        training = {}
        for i in range(3, 9):
            training[i] = (str(i), {"discovery": {"sign": -1}}, family(i, -1))
        t = MapTask(
            kind="map", first=[dict(c=1, x=1)], second=[dict(c=-2, y=1)], degree=2
        )
        training[0] = ("bad", {"discovery": {"sign": 1}}, t)
        with patch("arithmos.evolution.training", return_value=training):
            result = assess(self.l, {})
            self.assertFalse(result["eligible"])
            self.assertGreater(
                result["trials"][6]["after"], result["trials"][6]["before"]
            )
