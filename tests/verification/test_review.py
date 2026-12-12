import unittest
from arithmos.ledger import Statement, Claim, create
from arithmos.mathcore import Formula
from arithmos.review import review, revise


class Review(unittest.TestCase):
    def setUp(self):
        self.f = Formula(coeff=[0, 2], modulus=2)
        self.p = create(
            Statement(original=self.f.text(), formula=self.f, source="fixture")
        )
        self.p["claims"] = {
            "a": Claim(text="unrelated prose", formula=self.f).model_dump(),
            "b": Claim(
                text=self.f.text(), formula=self.f, dependencies=["a"]
            ).model_dump(),
        }
        self.first = review(self.p)
        self.key = self.first["claims"]["a"]["fingerprint"]

    def test_scope(self):
        self.assertEqual(self.first["correspondence"], "CANONICAL_TEXT_MATCH")
        self.assertEqual(self.first["claims"]["a"]["receipt"]["wording"], "UNREVIEWED")
        self.assertEqual(
            self.first["claims"]["b"]["receipt"]["premises"]["a"], self.key
        )

    def test_revision(self):
        update = Claim(
            text=self.f.text(),
            formula=self.f,
            obligations=["open"],
            evidence=["CHECKED"],
        )
        p, changes = revise(self.p, "a", self.key, update)
        self.assertEqual(changes["b"]["current"], "PENDING")
        self.assertEqual(changes["a"]["current"], "PENDING")
        with self.assertRaises(ValueError):
            revise(p, "a", self.key, update)
        update.obligations = []
        _, changes = revise(p, "a", changes["a"]["fingerprint"], update)
        self.assertEqual(changes["b"]["current"], "CHECKED")

    def test_cycle_and_substitution(self):
        for replacement in [
            Claim(text="cycle", formula=self.f, dependencies=["b"]),
            Claim(text="erase"),
        ]:
            with self.assertRaises(ValueError):
                revise(self.p, "a", self.key, replacement)
        self.assertEqual(review(self.p), self.first)
