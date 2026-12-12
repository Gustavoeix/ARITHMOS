from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from arithmos.cli import campaign
from arithmos.ledger import Ledger, Statement, create, advance
from arithmos.modules.mnemosyne import recall, reindex


class Index(TestCase):
    def setUp(self):
        self.l = Ledger(":memory:")
        self.addCleanup(self.l.db.close)
        self.l.db.execute("BEGIN")

    def add(self, key, coeff=None, m=101, step=1, task=None, run=False):
        f = dict(coeff=coeff, modulus=m, step=step) if coeff else None
        p = create(
            Statement(original="fixture", source="test", formula=f, task=task),
            strategy="EXHAUSTIVE",
        )
        if run:
            advance(p)
        self.l.save(key, p, "new", True)

    def test_delta(self):
        self.add("query", [0, 1], 2)
        self.add("other", [0, 3], 3)
        self.assertEqual(reindex(self.l)["indexed"], 2)
        with patch.object(self.l, "load", wraps=self.l.load) as load:
            self.assertEqual(recall(self.l, "query")["matches"], [])
            self.assertEqual(load.call_count, 1)
        self.l.db.execute("SAVEPOINT experiment")
        p = self.l.load("other")
        p["claims"]["a"] = dict(
            text="counterexample", formula=dict(coeff=[0, 1], modulus=5)
        )
        self.l.save("other", p, "revise")
        self.assertEqual(recall(self.l, "query")["matches"][0]["node"], "a")
        self.l.db.execute("ROLLBACK TO experiment")
        self.assertEqual(recall(self.l, "query")["matches"], [])
        self.add("later", [0, 1], 5, run=True)
        self.assertEqual(
            recall(self.l, "query"), recall(self.l, "query", indexed=False)
        )

    def test_equivalence(self):
        for m in range(2, 14):
            self.add(
                str(m), [0, -1, 0, 1] if m % 2 else [0, m], m, step=m % 3 + 1, run=True
            )
        for i in range(3):
            self.add("task" + str(i), task=dict(kind="squares", target=i))
        for key in self.l.names():
            self.assertEqual(
                recall(self.l, key, 20), recall(self.l, key, 20, indexed=False)
            )

    def test_corruption(self):
        self.add("q", [0, 1])
        self.add("source", [0, 2])
        reindex(self.l)
        self.l.db.execute("UPDATE history SET hash='bad' WHERE id='source'")
        with self.assertRaisesRegex(ValueError, "checkpoint integrity"):
            recall(self.l, "q")

    def test_adaptive(self):
        self.add("slow", [0, 101])
        self.add("fast", [0, 2, -3, 1])
        self.add("prior", [0, 2, -3, 1], 103, run=True)
        args = SimpleNamespace(
            action="create",
            members=["slow", "fast"],
            budget=6,
            id="test",
            adaptive=True,
            explore_every=3,
        )
        campaign(self.l, args)
        args.action = "resume"
        for _ in range(3):
            result = campaign(self.l, args)
        last = result["decisions"][-1]
        self.assertEqual(last["reason"]["selected"]["source"]["project"], "prior")
        self.assertEqual(last["project"], "fast")
        self.assertEqual(self.l.load("fast")["status"], "REFUTED")
        self.assertEqual(sum(d["pilot"] for d in result["decisions"]), 6)
        self.assertEqual(result["state"], "EXHAUSTED")
        self.assertEqual(self.l.load("slow")["cursor"], 2)

    def test_concepts(self):
        from arithmos.modules.mnemosyne import search

        self.add("mod", [0, 1])
        self.add("linear", task=dict(kind="linear", a=2, b=4, c=10))
        self.assertEqual(search(self.l, "divisível"), search(self.l, "divisibility"))
        self.assertEqual(
            search(self.l, "equações diofantinas")["matches"][0]["project"], "linear"
        )
        self.assertFalse(search(self.l, "diophantine primes")["matches"])
        with self.assertRaises(ValueError):
            search(self.l, "unknown")
