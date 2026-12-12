import unittest
from arithmos.ledger import graph, Statement, create


class Dependencies(unittest.TestCase):
    def test_transitive_invalidation(self):
        p = create(Statement(original="test", source="fixture"))
        for key, parent in (("a", []), ("b", ["a"]), ("c", ["b"]), ("independent", [])):
            p["claims"][key] = dict(
                text=key, dependencies=parent, formula=dict(coeff=[0, 2], modulus=2)
            )
        self.assertEqual(graph(p)["unresolved"], [])
        p["claims"]["a"]["formula"]["coeff"] = [0, 1]
        g = graph(p)
        self.assertEqual(set(g["review"]), {"b", "c"})
        self.assertEqual(set(g["unresolved"]), {"b", "c"})
        self.assertEqual(g["proof_nodes"]["independent"]["status"], "CHECKED")
