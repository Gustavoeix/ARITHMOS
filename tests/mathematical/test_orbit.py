from arithmos.process import compatibility
import json
import os
import unittest
from pathlib import Path
from arithmos.modules.polymath.orbit import investigate, replay
from arithmos.modules.theoretica.orbit import certify, verify_step


def example(name):
    return json.loads(
        (
            Path(__file__).resolve().parents[2] / "examples" / (name + ".json")
        ).read_text()
    )


class OrbitTests(unittest.TestCase):
    def test_decomposition(self):
        r = investigate(example("triangle"))
        nodes = r["nodes"]
        self.assertEqual(nodes["p2"]["origin"], "p1")
        self.assertEqual(nodes["p2"]["predicate"], "(2)*(x)*(y) = 0")
        self.assertEqual(len(nodes["induction"]["requires"]), 6)
        replay(json.loads(json.dumps(r, sort_keys=True)))

    def test_invariant_locus(self):
        r = investigate(example("parabola"))
        self.assertEqual(r["nodes"]["p1"]["requires"], ["locus0Law"])
        self.assertEqual(
            r["nodes"]["locus0Law"]["cofactor"], "(2) + (1)*(y) + (1)*(x)^2"
        )
        self.assertIsNone(r["route"])
        task = example("parabola")
        del task["goal"]
        self.assertEqual(
            investigate(task)["nodes"]["p0"]["predicate"], "(-1)*(y) + (1)*(x)^2 = 0"
        )

    def test_interpolation_alone_is_not_proof(self):
        from arithmos.modules.theoretica.orbit import locus_theorems

        nodes = {}
        candidates = [{(1, 0): 1}]
        self.assertFalse(list(locus_theorems(candidates, {(0, 1): 1}, {}, nodes)))
        self.assertIn("obstruction", nodes["locus0"])

    def test_transport(self):
        prior = investigate(example("cubes-orbit"))
        r = investigate(example("cubic-curve"), prior)
        self.assertTrue(r["nodes"]["memory"]["substitution"]["swap"])
        self.assertEqual(r["nodes"]["p1"]["requires"], ["conservation"])
        replay(r)
        prior["nodes"]["aux"]["certificate"]["sign"] = -1
        with self.assertRaises(ValueError):
            replay(r)

    def test_false_conjecture(self):
        doc = example("triangle")
        doc["goal"] = [dict(c=1, x=1)]
        r = investigate(doc)
        self.assertEqual(r["nodes"]["witness"]["index"], 2)
        self.assertIsNone(r["lean"])
        with self.assertRaises(ValueError):
            investigate(doc, r)

    @compatibility()
    def test_scope(self):
        for dep in ("all0", "extra"):
            r = investigate(example("triangle"))
            r["nodes"]["base0"]["requires"].append(dep)
            with self.assertRaises(ValueError):
                replay(r)
        r = investigate(example("triangle"))
        r["lean"] += "axiom hidden : False"
        with self.assertRaises(ValueError):
            replay(r)
        with self.assertRaises(ValueError):
            verify_step({(1, 0): 1}, [{(1, 0): 1}], [{}], {(0, 1): 1}, {})

    def test_no_candidate(self):
        doc = example("cassini")
        doc["transition"]["degree"] = 1
        self.assertEqual(investigate(doc)["status"], "UNRESOLVED")
        doc["assumptions"] = ["x>0"]
        with self.assertRaises(ValueError):
            investigate(doc)

    def test_anti_invariant(self):
        r = investigate(example("cassini"))
        self.assertEqual(r["nodes"]["aux"]["operation"], "square")
        self.assertEqual(r["status"], "PROVED_BY_INDUCTION")

    @unittest.skipUnless(os.getenv("ARITHMOS_LEAN24"), "requires Lean 4.24")
    @compatibility()
    def test_lean(self):
        for name in ("triangle", "cassini", "cubes-orbit", "cubic-curve", "parabola"):
            source = investigate(example(name))["lean"]
            self.assertEqual(len(certify(source)["logs"]), 2)
            if os.getenv("ARITHMOS_MATHLIB_PATH"):
                self.assertTrue(certify(source, True)["mathlib"])
