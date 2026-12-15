"""Synthetic fixtures only. No live literature, model or Lean calls."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from datetime import date
from arithmos import (
    hermes as h,
    heuresis as k,
    discovery as d,
    positivity as poly,
    aion,
)


def node(statement, weight):
    return dict(
        statement=statement,
        weight=weight,
        basis="relative difficulty of the required argument",
        obstacle=statement,
        assumptions=[],
        quantifiers="for every real x",
    )


def event(p, action, **kw):
    return dict(parent=p["sha256"], action=action, method="algebra", **kw)


def step(p, action, **kw):
    return h.advance(p, event(p, action, **kw))


def link(name, goal, needs, nodes):
    return dict(
        name=name,
        goal=goal,
        needs=needs,
        nodes=nodes,
        lift="Add the two given nonnegative terms",
        gain="each summand can be squared",
        pilot="complete one square at x=1",
        risk="sign of remainder",
        cost=2,
    )


def data(coeff, depth=4):
    t = dict(kind="positivity", coefficients=coeff, depth=depth)
    return dict(
        task=t,
        original=poly.statement(t),
        obstacle="mixed signs",
        sufficient="a nonnegative expansion",
    )


def evidence():
    return [
        dict(
            kind=kind,
            url="https://" + ("a" if i else "b") + ".example.org/n",
            finding="synthetic",
            date=date.today().isoformat(),
            verdict="clear" if i else "open",
        )
        for i, kind in enumerate(
            ("primary", "solutions", "equivalence", "corrections", "related")
        )
    ]


class Graph(unittest.TestCase):
    def setUp(self):
        self.original = dict(
            original="For all real x, 2*x*x+1 >= 0", obstacle="sign", sufficient="sum"
        )
        self.p = h.start(self.original)
        self.nodes = dict(
            target=node(self.original["original"], 1),
            A=node("x*x >= 0", 8),
            B=node("x*x+1 >= 0", 1),
        )
        self.g = step(
            self.p, "route", **link("split", "target", ["A", "B"], self.nodes)
        )

    def test_weight_retraction(self):
        self.assertIsNone(h.report(self.p)["percent"])
        self.assertEqual(h.report(self.g)["route"]["focus"], "A")
        p = step(
            self.g,
            "record",
            name="A",
            status="demonstrated",
            argument="real square",
            review="zero included",
        )
        self.assertEqual(h.report(p)["percent"], 80)
        q = step(p, "refute", name="A", argument="review withdrawn")
        self.assertEqual(h.report(q)["percent"], 0)
        self.assertEqual(h.report(q)["change"]["trend"], "worse")
        p = step(
            p,
            "record",
            name="B",
            status="demonstrated",
            argument="square plus one",
            review="positive even at zero",
        )
        self.assertEqual(h.report(p)["percent"], 90)
        self.assertEqual(d.route(p)["role"], "SYNTHESIS")

    def test_alternatives(self):
        p = step(
            self.g,
            "route",
            **link("other", "target", ["C"], dict(C=node("2*x*x >= 0", 3))),
        )
        self.assertEqual(h.report(p)["route"]["critical"], ["C"])
        p = step(p, "retire", name="other", argument="unsupported pilot")
        self.assertEqual(h.report(p)["route"]["critical"], ["A", "B"])
        self.assertIn("C", h.unpack(p)["graph"]["nodes"])

    def test_recursive_shared(self):
        p = step(self.g, "route", **link("usingA", "B", ["A"], {}))
        self.assertEqual(h.plan(h.unpack(p))["residual"], 10)
        self.assertEqual(h.report(p)["route"]["critical"], ["A"])
        with self.assertRaisesRegex(ValueError, "circular"):
            step(p, "route", **link("usingB", "A", ["B"], {}))

    def test_dependent_reopening(self):
        p = step(self.g, "route", **link("usingA", "B", ["A"], {}))
        proof = dict(status="demonstrated", argument="by square", review="checked sign")
        with self.assertRaises(ValueError):
            step(p, "record", name="B", via="usingA", **proof)
        p = step(p, "record", name="A", **proof)
        p = step(p, "record", name="B", via="usingA", **proof)
        self.assertEqual(h.report(p)["percent"], 90)
        p = step(p, "refute", name="A", argument="review withdrawn")
        self.assertEqual(h.report(p)["percent"], 0)
        self.assertEqual(h.unpack(p)["graph"]["nodes"]["B"]["status"], "conditional")

    def test_reject(self):
        for change in (
            dict(lift=""),
            dict(needs=["absent"]),
            dict(needs=["A"]),
            dict(needs=["target", "A", "B"]),
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                step(
                    self.p,
                    "route",
                    **dict(link("split", "target", ["A", "B"], self.nodes), **change),
                )
        for key, change in [
            ("target", dict(statement="changed")),
            ("A", dict(assumptions=["x>0"])),
            ("A", dict(incompatible=["B"])),
            ("B", dict(statement="x*x >= 0")),
        ]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                step(
                    self.p,
                    "route",
                    **link(
                        "split",
                        "target",
                        ["A", "B"],
                        dict(self.nodes, **{key: dict(self.nodes[key], **change)}),
                    ),
                )

    def test_experiment_stagnation(self):
        p = step(
            self.g, "record", name="A", status="experimental", argument="five cases"
        )
        self.assertEqual(h.report(p)["percent"], 0)
        p = h.advance(
            p,
            dict(
                event(
                    p, "record", name="B", status="conditional", argument="assuming A"
                ),
                method="direct",
            ),
        )
        self.assertEqual(d.route(p)["role"], "APORIA")
        with self.assertRaises(ValueError):
            step(p, "record", name="B", status="demonstrated", argument="more cases")

    def test_resume_compact(self):
        with tempfile.TemporaryDirectory() as root:
            f = Path(root) / "g"
            aion.control(f, self.original, packet=self.g, actions=1)

            def work(b):
                self.assertEqual(b["attack"]["focus"], "A")
                return event(
                    self.g,
                    "record",
                    name="A",
                    status="demonstrated",
                    argument="x" * 8000,
                    review="synthetic review",
                )

            aion.run(f, self.original, work)
            p = aion.load(f, self.original)["data"]["packet"]
            brief = h.context(p, limit=1000)["context"]
            self.assertLessEqual(len(h.encode(brief)), 1000)
            self.assertEqual(brief["attack"]["focus"], "B")
            self.assertEqual(len(h.unpack(p)["graph"]["nodes"]["A"]["argument"]), 8000)


class Opportunity(unittest.TestCase):
    def test_no_requery(self):
        p = h.start(data([1, 1]))
        fetch = Mock(return_value=[dict(url="https://example.org")])
        q = k.consult(p, "initial", "x   y", None, fetch=fetch)
        self.assertEqual(k.consult(q, "initial", "x y", None, fetch=fetch), q)
        with self.assertRaises(ValueError):
            k.consult(q, "research", "x", dict(trigger="periodic"), fetch=fetch)
        with self.assertRaises(ValueError):
            k.consult(q, "final", "x", None, fetch=fetch)
        fetch.assert_called_once()
        fetch.return_value = [dict(status="UNAVAILABLE")]
        with self.assertRaises(ValueError):
            k.consult(q, "initial", "another", None, fetch=fetch)

    def test_selection(self):
        item = dict(data([1, -4, 4]), paper="synthetic", evidence=evidence())
        p = k.select([item])
        self.assertEqual(p["state"]["phase"], "CANDIDATE")
        self.assertEqual(p["state"]["mode"], "autonomous")
        with patch.object(k, "rank", side_effect=AssertionError):
            self.assertEqual(k.select([], p), p)
            target = h.start(data([1]))
            self.assertEqual(k.select([], target), target)
        item["evidence"][0]["verdict"] = "solved"
        self.assertEqual(k.select([item])["decision"], "need evidence")

    def test_certificates(self):
        for c, route in [
            ([1, 2], "monomials"),
            ([1, -6, 9], "square"),
            ([1, -4, 4, 0], "bernstein"),
            ([1, -8, 8], "counterexample"),
            ([1, -6, 9, 0], "failed"),
        ]:
            with self.subTest(c=c):
                problem = data(c)
                p = d.solve(h.start(problem))
                if route == "failed":
                    self.assertEqual(p["state"]["phase"], "THEORY")
                    continue
                result = p["state"]["candidate"]
                self.assertEqual(result.get("route", result["kind"]), route)
                self.assertIsNone(d.status(p)["percent"])
                audited = d.audit(p, problem)
                self.assertEqual(d.status(audited, problem)["percent"], 100)
                with self.assertRaises(ValueError):
                    d.final(audited, problem)
                if route == "bernstein":
                    s = h.unpack(p)
                    s["candidate"]["cover"][0][2][0] = "3"
                    with self.assertRaises(ValueError):
                        d.audit(h.seal(s), problem)

    def test_final_search(self):
        original = data([2])
        audited = d.audit(d.solve(h.start(original)), original)
        saved = {}
        rows = [dict(url="https://example.org")]
        p = k.consult(
            audited,
            "final",
            "novelty",
            None,
            fetch=lambda _: rows,
            archive=saved.__setitem__,
        )
        self.assertEqual(saved[h.digest(rows)], rows)
        self.assertEqual(d.status(p, original)["percent"], 100)
        self.assertNotEqual(h.report(p)["originality"], "original")

    def test_false_claim(self):
        problem = data([1])
        with self.assertRaises(ValueError):
            d.solve(h.start(dict(problem, original="all values negative")))
        s = h.unpack(h.start(problem))
        s.update(phase="AUDITED", candidate=dict(kind="proof", route="monomials"))
        with self.assertRaises(ValueError):
            d.status(h.seal(s), problem)


class History(unittest.TestCase):
    def test_delta_replay(self):
        original = data([1, -4, 4, 0])
        p = h.start(original)
        with tempfile.TemporaryDirectory() as root:
            f = Path(root) / "active"
            aion.control(f, original, packet=p)

            def step(b):
                return dict(
                    action="solve" if b["phase"] == "THEORY" else "audit",
                    parent=b["parent"],
                )

            result = aion.run(f, original, step, journal=root)["data"]
            head = result["journal"]
            self.assertEqual(aion.replay(p, original, root, head), result["packet"])
            Path(root, head + ".json").write_text("{}")
            with self.assertRaises(ValueError):
                aion.replay(p, original, root, head)
