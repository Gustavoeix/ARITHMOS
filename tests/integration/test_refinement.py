"""All examples are synthetic protocol fixtures."""

import json, subprocess, sys, unittest, tempfile
from pathlib import Path
from unittest.mock import patch
from arithmos.hermes import start, advance, assisted, handoff, seal, unpack
from arithmos.discovery import final
from arithmos.heuresis import recurrence_text, rank, scan, follow
from arithmos.modules.axioma.kernel import source
from arithmos.process import enabled, compatibility


def problem():
    return dict(
        original="Synthetic proposition about a finite space",
        assumptions=["finite"],
        references=["local note"],
        obstacle="global comparison",
        sufficient="an injection",
    )


def step(p, action, argument, **kw):
    return advance(
        p,
        dict(
            parent=p["sha256"], action=action, method="direct", argument=argument, **kw
        ),
    )


class Refinement(unittest.TestCase):
    def test_structure(self):
        p = start(problem())
        for i in range(5):
            p = step(
                p,
                "simplify",
                f"rank at most {5 - i}",
                focus="target" if not i else f"r{i - 1}",
                name=f"r{i}",
                measure=dict(name="dimension", before=6 - i, after=5 - i),
                sufficient="lift through the quotient",
            )
            self.assertEqual(p["state"]["phase"], "THEORY")
        with self.assertRaises(ValueError):
            step(
                p,
                "simplify",
                "no decrease",
                name="bad",
                sufficient="lift",
                measure=dict(name="dimension", before=2, after=2),
            )
        with self.assertRaises(ValueError):
            step(
                p,
                "equivalence",
                "circular",
                name="bad",
                sufficient="same",
                reverse="same",
            )

    def test_elimination(self):
        p = start(problem())
        p = step(p, "necessary", "parity")
        p = step(p, "eliminate", "odd case impossible", family="odd", remaining="even")
        self.assertEqual(p["state"]["stalls"], 0)
        with self.assertRaises(ValueError):
            step(p, "eliminate", "same again", family="ODD", remaining="even")
        p = step(
            p, "exclude", "contradictory requirements", family="all linear attempts"
        )
        self.assertEqual(p["state"]["phase"], "REVIEW")

    def test_sufficient(self):
        p = step(
            start(problem()),
            "reduce",
            "inject orbits",
            name="orbits",
            sufficient="a bijection lifts via chosen representatives",
            reason="removes symmetry",
        )
        p = step(
            p,
            "equivalence",
            "compare representatives",
            name="reps",
            sufficient="map each class to its representative",
            reverse="take classes of representatives",
        )
        self.assertEqual(p["state"]["stalls"], 0)

    def test_assisted(self):
        original = problem()
        p = step(start(original), "proof", "synthetic conventional proof")
        review = dict(
            parent=p["sha256"],
            reviewer="sequential",
            fidelity="same domain",
            attack="empty set",
            resolution="empty map",
            dependencies={
                "assumption:0": "used in counting",
                "reference:0": "definition",
            },
            gaps=[],
            translation="finite types and maps",
        )
        with self.assertRaises(ValueError):
            assisted(p, original, dict(review, dependencies={}))
        self.assertEqual(
            assisted(p, original, dict(review, gaps=["missing injectivity"]))["state"][
                "phase"
            ],
            "THEORY",
        )
        q = assisted(p, original, review)
        self.assertFalse(handoff(q, original, review)["automatic_verification"])
        with self.assertRaises(ValueError):
            final(q, original)
        altered = unpack(q)
        altered["candidate"]["argument"] = "replacement"
        with self.assertRaises(ValueError):
            handoff(seal(altered), original, review)

    def test_guard(self):
        with self.assertRaisesRegex(ValueError, "AXIOMA locked"):
            source({})
        with compatibility():
            self.assertTrue(enabled())
        self.assertFalse(enabled())
        from arithmos.modules.polymath.orbit import investigate

        data = dict(
            transition=dict(
                kind="map", first=[dict(x=1, c=1)], second=[dict(y=1, c=1)]
            ),
            initial=[0, 1],
            goal=[dict(x=1, c=1)],
        )
        with patch(
            "arithmos.modules.theoretica.orbit.lean", side_effect=AssertionError
        ):
            self.assertIsNone(investigate(data)["lean"])

    def test_cli(self):
        for args in [
            ["kernel", "source"],
            ["verify", "x"],
            ["orbit", "verify"],
            ["lab", "run"],
        ]:
            r = subprocess.run(
                [sys.executable, "-m", "arithmos.cli", *args],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("invalid choice", r.stderr)

    def test_pilots(self):
        def doc(n):
            p = dict(a=1, b=-2, first=1, second=2, avoid=n)
            return dict(original=recurrence_text(p), recurrence=p, paper="fixture")

        r = rank([doc(18), doc(26), doc(2)])
        self.assertEqual(len(r["verify"]), 2)
        self.assertEqual(len(r["audit"]), 1)
        self.assertFalse(r["deepen"])
        for c in r["candidates"]:
            t = c["trial"]
            self.assertEqual(c["siblings"], 2)
            if t["outcome"] == "REDUCTION":
                self.assertLess(t["surviving"], t["period"])
        with self.assertRaises(ValueError):
            rank([dict(doc(18), original="different")])

    def test_extraction(self):
        s = scan(
            [
                dict(
                    source="journal",
                    url="https://example.org/test",
                    excerpt="<i>Definition 1.</i> First. Conjecture 2. Claim. Proof. Test.",
                )
            ],
            ":memory:",
        )[0]
        self.assertEqual(
            [x["kind"] for x in s["sections"]], ["definition", "conjecture", "proof"]
        )
        with patch(
            "arithmos.heuresis.retrieve",
            side_effect=[
                "<feed><entry><title>New result</title></entry></feed>",
                json.dumps(
                    {
                        "message": {
                            "items": [
                                {
                                    "DOI": "10.1234/a",
                                    "update-to": [{"type": "correction"}],
                                }
                            ]
                        }
                    }
                ),
            ],
        ):
            r = follow(dict(title="Fixture", aliases=["alternative"]), ":memory:")
            self.assertIn("update-to", r["records"][1]["records"][0])
            self.assertEqual(r["records"][0]["records"][0]["title"], "New result")

    def test_inferred_law_is_not_a_proof(self):
        seq = [2, 7]
        for _ in range(10):
            seq.append(3 * seq[-1] - seq[-2])
        item = dict(original="fixture", paper="fixture", samples=seq)
        r = rank([item])
        self.assertTrue(r["explore"])
        self.assertFalse(r["deepen"])
        seq[-1] += 2
        self.assertEqual(
            rank([item])["candidates"][0]["trial"]["outcome"], "FALSIFIED_FIT"
        )

    def test_portable_rank(self):
        import runpy, zipfile

        with tempfile.TemporaryDirectory() as d:
            root = Path(__file__).resolve().parents[2]
            runpy.run_path(str(root / "scripts/package_v2.py"))["build"](d)
            with zipfile.ZipFile(Path(d, "arithmos-2.0-plugin.zip")) as z:
                z.extractall(d)
            path = Path(d, "skills/arithmos-discovery/scripts")
            p = dict(a=1, b=-2, first=1, second=2, avoid=18)
            docs = [dict(original=recurrence_text(p), paper="fixture", recurrence=p)]
            Path(d, "items").write_text(json.dumps(docs))
            out = subprocess.check_output(
                [sys.executable, "-I", path / "heuresis.py", "rank", "items"], cwd=d
            )
            self.assertEqual(json.loads(out), rank(docs))

    def test_escape_before_moduli(self):
        p = dict(a=3, b=2, first=1, second=2, avoid=68)
        r = rank([dict(original=recurrence_text(p), paper="fixture", recurrence=p)])
        self.assertEqual(r["candidates"][0]["trial"]["outcome"], "ESCAPE")
        self.assertFalse(r["deepen"])

    def test_modular_soundness(self):
        from arithmos.heuresis import modular_probe
        from itertools import product

        cache = {}
        for a, b, t in product(range(-2, 3), range(-2, 3), range(-4, 5)):
            r = modular_probe(dict(a=a, b=b, first=0, second=1, avoid=t), cache)
            u, v = 0, 1
            for n in range(170):
                if r["outcome"] in ("ESCAPE", "MODULAR_PROOF"):
                    self.assertNotEqual(u, t)
                if r["outcome"] == "WITNESS" and n == r["index"]:
                    self.assertEqual(u, t)
                if r["outcome"] == "REDUCTION" and u == t:
                    self.assertGreaterEqual(n, r["prefix"])
                    for law in r["laws"]:
                        self.assertIn(n % law["period"], law["residues"])
                u, v = v, a * v + b * u

    def test_default_install(self):
        root = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory() as d:
            subprocess.check_output(
                [sys.executable, root / "install_skill.py", "--repo", d]
            )
            folder = Path(d, ".agents/skills/arithmos-discovery")
            self.assertTrue((folder / "SKILL.md").is_file())
            for file in ["hermes.py", "heuresis.py"]:
                self.assertEqual(
                    (folder / "scripts" / file).read_bytes(),
                    (root / "src/arithmos" / file).read_bytes(),
                )
