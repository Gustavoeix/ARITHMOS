import unittest
from unittest.mock import patch
from arithmos.ledger import Ledger, Statement, create, advance
from arithmos.mathcore import Formula
from arithmos.modules.mnemosyne import recall
from arithmos.modules.episteme import history
from arithmos.providers import fetch


class Memory(unittest.TestCase):
    def setUp(self):
        self.l = Ledger(":memory:")
        self.addCleanup(self.l.db.close)

    def save(self, key, m, coeff, step=1):
        p = create(
            Statement(
                original="private text",
                source="local",
                formula=Formula(coeff=coeff, modulus=m, step=step),
            )
        )
        if key != "target":
            advance(p)
        with self.l.db:
            self.l.db.execute("BEGIN")
            self.l.save(key, p, "fixture", True)

    def test_recall(self):
        self.save("target", 2, [0, 1])
        self.save("wrong", 3, [0, 1])
        self.save("other", 2, [0, 2])
        result = recall(self.l, "target", 1)
        self.assertEqual(result["matches"][0]["witness"], dict(n=1, value=1))
        self.assertNotIn("private text", str(result))
        self.assertEqual(self.l.load("target")["status"], "UNRESOLVED")

    def test_implication(self):
        self.save("target", 2, [0, -1, 0, 1])
        self.save("strong", 6, [0, -1, 0, 1])
        self.save("restricted", 2, [0, -1, 0, 1], 2)
        hits = recall(self.l, "target")["matches"]
        self.assertEqual([h["relation"] for h in hits], ["implies", "same_polynomial"])
        with self.assertRaises(ValueError):
            recall(self.l, "target", 21)

    def test_cache(self):
        db = self.l.db
        args = (db, "arxiv", "1709.08026")
        with (
            patch("arithmos.providers.build_opener") as op,
            patch("time.time", return_value=100) as clock,
        ):
            read = op.return_value.open.return_value.__enter__.return_value.read
            read.side_effect = [
                b'<meta name="citation_title" content="First">',
                b'<meta name="citation_title" content="Second">',
                OSError(),
            ]
            first = fetch(*args)
            db.execute("DROP TABLE source_observations")
            self.assertEqual(history(*args)["observations"], [first])
            clock.return_value += 86401
            fetch(*args)
            self.assertEqual(
                history(*args)["changes"][0]["fields"], ["name", "statement"]
            )
            clock.return_value += 86401
            self.assertIn("unavailable", fetch(*args))
            self.assertEqual(history(*args)["freshness"], "stale")
            self.assertEqual(len(history(*args)["observations"]), 2)
