import json
import unittest
from unittest.mock import patch

from arithmos.exact import Norm, Integral, Trees, Partitions
from arithmos.holdout import decode, generate, seal, evaluate
from arithmos.ledger import Statement, create, advance, audit
from arithmos.identities import Identity
from arithmos.modules.polymath.dialogue import inspect, alternatives, discuss


class ExactTests(unittest.TestCase):
    def test_ledger(self):
        for t in generate("development", 5):
            p = create(Statement(original=t.text(), source="unit", task=t))
            audit(p)
            advance(p)
            audit(p)
            self.assertEqual(p["status"], "EXACT_RESULT")
            p["discovery"]["answer"] = "tampered"
            with self.assertRaises(ValueError):
                audit(p)

    def test_boundaries(self):
        for t, expected in [
            (Norm(kind="quadratic_norm", a=1, b=1, d=3, power=3), -8),
            (Norm(kind="quadratic_norm", a=1, b=2, d=-1, power=2), 25),
            (
                Integral(kind="integral", coefficients=[0, 0, 1], lower=1, upper=0),
                "-1/3",
            ),
            (Partitions(kind="set_partitions", n=0, k=0), 1),
            (Partitions(kind="set_partitions", n=3, k=4), 0),
            (Trees(kind="spanning_trees", n=1, edges=[]), 1),
            (Trees(kind="spanning_trees", n=4, edges=[[0, 1], [2, 3]]), 0),
            (
                Trees(
                    kind="spanning_trees",
                    n=4,
                    edges=[[i, j] for i in range(4) for j in range(i + 1, 4)],
                ),
                16,
            ),
        ]:
            for review in [True, False]:
                self.assertEqual(str(t.value(review)), str(expected))

    def test_invalid(self):
        for edges in [[[0, 1], [0, 1]], [[0, 0]], [[1, 0]], [[0, 2]], [[True, 1]]]:
            with self.assertRaises(ValueError):
                Trees(kind="spanning_trees", n=2, edges=edges)
        with self.assertRaises(ValueError):
            Norm(kind="quadratic_norm", a=1, b=2, d=-12, power=4)

    def test_routes(self):
        goal = Identity(kind="identity", left="(x+y)**2", right="x**2+2*x*y+y**2")
        self.assertGreaterEqual(len(alternatives(goal)), 2)
        self.assertEqual(inspect(goal, "open('x')")["status"], "INVALID_CHAIN")
        self.assertTrue(inspect(goal, "x+y")["lemmas"][0]["witness"])
        self.assertEqual(
            inspect(goal, "(x+y)*(x+y);x*(x+y)+y*(x+y)")["status"], "CHECKED_CHAIN"
        )
        bad = goal.model_copy(update={"right": "x"})
        self.assertFalse(any(r["status"] == "CHECKED_CHAIN" for r in alternatives(bad)))

    def test_dialogue(self):
        prefix = "arithmos.modules.polymath.dialogue."
        goal = dict(kind="identity", left="(x+y)**2", right="x**2+2*x*y+y**2")
        with (
            patch(prefix + "weights", return_value=(["a", "b"], ["1", "2"])),
            patch(
                prefix + "inference",
                side_effect=lambda req: dict(
                    architecture=req["path"],
                    result="x" if req["bridge"] else "bad lemma",
                ),
            ),
        ):
            r = discuss(goal, [])
        self.assertEqual(r["checked_routes"], 0)
        self.assertIn("bad lemma", r["transcript"][3]["prompt"])
        self.assertEqual(r["transcript"][2]["agent"], 1 - r["transcript"][3]["agent"])

    def test_protocol(self):
        m = seal(1)
        with patch("arithmos.holdout.attempt", return_value=dict(status="BLOCKED")):
            self.assertIsNone(evaluate(m, "dummy")["paired_accuracy"])
        with patch(
            "arithmos.holdout.attempt",
            side_effect=lambda t, a, *_: dict(
                status="ANSWER", answer=str(t.value(False)) if a != "codex" else "?"
            ),
        ):
            self.assertEqual(
                evaluate(m, "dummy")["paired_accuracy"],
                dict(assisted=1, sympy=1, codex=0),
            )
        m["ids"].reverse()
        with self.assertRaises(ValueError):
            evaluate(m)
        with self.assertRaises(ValueError):
            decode(
                json.dumps(
                    dict(type="item.started", item=dict(type="command_execution"))
                )
            )
