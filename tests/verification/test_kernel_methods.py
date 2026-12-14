from arithmos.process import compatibility
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from arithmos.modules.axioma.kernel import source, verify_term
from arithmos.modules.genesis.composition import certify, forward, search
from arithmos.modules.polymath.cooperation import cooperate, replay_methods

ROOT = Path(__file__).resolve().parents[2]
LEAN = shutil.which(os.getenv("ARITHMOS_LEAN24", "lean-4.24.0"))


def example(name):
    return json.loads((ROOT / "examples" / (name + ".json")).read_bytes())


class Terms(unittest.TestCase):
    @compatibility()
    def test_reject_input(self):
        for node in (
            ["const", "True\n#eval 1"],
            ["var", "x"],
            ["sort", -1],
            ["nat", False],
            ["app", ["const", "Nat"]],
            ["raw", "sorry"],
        ):
            with self.assertRaises(ValueError):
                source({"goal": ["const", "True"], "proof": node})

    @compatibility()
    def test_missing(self):
        with (
            patch("arithmos.modules.axioma.kernel.shutil.which", return_value=None),
            self.assertRaisesRegex(ValueError, "unavailable"),
        ):
            verify_term(example("kernel"))

    def test_duplicate_models(self):
        with tempfile.TemporaryDirectory() as d:
            a = Path(d) / "example.gguf"
            a.write_bytes(b"GGUF")
            with self.assertRaisesRegex(ValueError, "duplicate"):
                cooperate(example("composition"), [a, a], 10)

    def test_no_cycles(self):
        self.assertEqual(
            search({"givens": {"loop": ["A", "A"]}, "target": "A"})["status"],
            "UNRESOLVED",
        )
        self.assertEqual(
            search(example("composition"), limit=1)["status"], "UNRESOLVED"
        )

    def test_order(self):
        p = example("composition")
        f = forward(p, 10, lambda env, start, goal, options: options[0])
        self.assertEqual(f["status"], "CANDIDATE")
        with self.assertRaises(ValueError):
            search(p, 10, lambda *args: "bad")
        p["givens"] = dict(reversed(p["givens"].items()))
        self.assertEqual(search(p)["document"]["goal"], f["document"]["goal"])

    @compatibility()
    def test_changed_goal(self):
        p = example("bounds")
        result = search(p)
        result["document"]["goal"] = ["const", "True"]
        with self.assertRaisesRegex(ValueError, "substitution"):
            certify(p, result)

    @unittest.skipUnless(LEAN, "Lean 4.24 unavailable")
    @compatibility()
    def test_term(self):
        p = example("kernel")
        receipt = verify_term(p)
        self.assertEqual(receipt["runs"][0]["axioms"], [])
        p["goal"][3][3][3] = ["nat", 1]
        with self.assertRaises(ValueError):
            verify_term(p)

    @unittest.skipUnless(LEAN, "Lean 4.24 unavailable")
    @compatibility()
    def test_unproved(self):
        for term in (
            ["const", "True.intro"],
            [
                "app",
                ["const", "sorryAx", 0],
                ["const", "False"],
                ["const", "Bool.false"],
            ],
        ):
            with self.assertRaises(ValueError):
                verify_term({"goal": ["const", "False"], "proof": term})

    @unittest.skipUnless(LEAN, "Lean 4.24 unavailable")
    @compatibility()
    def test_higher_order(self):
        p = {"givens": {}, "target": [["A", ["B", "C"]], [["A", "B"], ["A", "C"]]]}
        self.assertEqual(certify(p, search(p))["status"], "KERNEL_CHECKED")

    @unittest.skipUnless(LEAN, "Lean 4.24 unavailable")
    @compatibility()
    def test_concrete(self):
        p = example("bounds")
        self.assertEqual(certify(p, search(p))["status"], "KERNEL_CHECKED")
        p["specialization"]["terms"]["finishTwo"] = ["const", "True.intro"]
        with self.assertRaises(ValueError):
            certify(p, search(p))

    @unittest.skipUnless(LEAN, "Lean 4.24 unavailable")
    @compatibility()
    def test_team_replay(self):
        record = json.loads((ROOT / "evidence/composition/bounds.json").read_bytes())
        self.assertEqual(replay_methods(record)["distinct"], 2)
        record["attempts"][0]["result"]["program"] = ["const", "False"]
        with self.assertRaisesRegex(ValueError, "program changed"):
            replay_methods(record)
