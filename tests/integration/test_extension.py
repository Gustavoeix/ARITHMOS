from arithmos.process import compatibility
import math
import shutil
import tempfile
import unittest
import zipfile
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from arithmos.bench import evaluation
from arithmos.branches import Proposal, change, frontier, synthesize
from arithmos.cli import campaign
from arithmos.context import compile_packet, prior
from arithmos.domains import antidifference, moment
from arithmos.ledger import Ledger, Statement, advance, audit, create, graph
from arithmos.providers import endpoint, fetch, parse
from arithmos.publication import dashboard, escape
from arithmos.scheduler import backup, duration, migrate, overnight, status
from arithmos.trials import paired
from arithmos.verify import bundle, verify


def job(k, **kwargs):
    return create(
        Statement.model_validate_json(Path("examples", k + ".json").read_bytes()),
        **kwargs,
    )


class Math(unittest.TestCase):
    def test_euler(self):
        p = job("prime")
        advance(p)
        self.assertEqual(p["status"], "UNRESOLVED")
        advance(p)
        self.assertEqual(p["witness"]["n"], 40)
        p["witness"]["n"] = 1
        with self.assertRaises(ValueError):
            audit(p)

    def test_squares(self):
        for n in range(300):
            p = create(
                Statement(
                    original="squares",
                    source="test",
                    task=dict(kind="squares", target=n),
                )
            )
            advance(p)
            self.assertEqual(
                p["status"] == "EXISTENCE_WITNESS",
                any(x * x + y * y == n for x in range(18) for y in range(18)),
            )

    def test_moments(self):
        for d in range(13):
            w = moment(d)["weights"]
            for n in range(25):
                self.assertEqual(
                    sum(
                        w[j] * math.perm(n, j) * 2 ** (n - j)
                        for j in range(min(d, n) + 1)
                    ),
                    sum(math.comb(n, k) * k**d for k in range(n + 1)),
                )

    def test_power(self):
        for d in range(13):
            q = list(map(Fraction, antidifference(d)["coefficients"]))
            for n in [0, 1, 5, 20, 100]:
                self.assertEqual(
                    sum(a * n**j for j, a in enumerate(q)),
                    sum(i**d for i in range(1, n + 1)),
                )

    def test_universal(self):
        p = job("goldbach", profile="MAXIMUM", budget=10000)
        advance(p)
        self.assertEqual(p["status"], "UNRESOLVED")
        self.assertEqual(p["cursor"], 10000)
        p.update(status="CHECKED", state="DONE")
        with self.assertRaises(ValueError):
            audit(p)

    def test_partial(self):
        p = job("sum", budget=3)
        advance(p)
        self.assertIsNone(p["discovery"])
        p["runs"][0]["samples"][1] = 7
        with self.assertRaises(ValueError):
            audit(p)

    def test_scope(self):
        p = job("squares")
        p["statement"]["formula"] = {"coeff": [0], "modulus": 2}
        with self.assertRaises(ValueError):
            audit(p)

    def test_claim_closure(self):
        p = job("prime")
        for m in (2, 3, 6):
            p["claims"][str(m)] = dict(
                text="lemma",
                formula=dict(coeff=[0, -1, 0, 1], modulus=m),
                dependencies=["2", "3"] if m == 6 else [],
            )
        p["claims"]["other"] = dict(text="unrelated")
        self.assertEqual(graph(p)["proof_nodes"]["6"]["status"], "CHECKED")
        self.assertEqual(
            set(compile_packet(p, "6")["context"]["claims"]), {"2", "3", "6"}
        )
        p["claims"]["3"]["obligations"] = ["unproved"]
        self.assertIn("6", graph(p)["unresolved"])
        p["claims"]["3"].update(obligations=[], formula=dict(coeff=[0, 1], modulus=3))
        self.assertEqual(graph(p)["review"], ["6"])

    def test_branch(self):
        p = job("prime")
        b = synthesize(p)
        change(p, "add", "a", b)
        with self.assertRaises(ValueError):
            change(p, "add", "b", b)
        p["branches"].pop("b")
        change(
            p,
            "add",
            "b",
            Proposal.model_validate_json(Path("examples/bridge.json").read_bytes()),
        )
        change(
            p,
            "merge",
            "c",
            b.model_copy(update=dict(parents=["a", "b"], objective="merge")),
        )
        for action in ["pause", "resume", "prune"]:
            change(p, action, "c")
        with self.assertRaises(ValueError):
            change(p, "resume", "c")
        self.assertEqual(frontier(p, "adversary")["model_calls"], 0)

    def test_score(self):
        r = evaluation()
        self.assertEqual(r["invalid_closures"] + r["false_equivalences"], 0)
        self.assertTrue(all(x["correct"] for x in r["domains"]))

    @compatibility()
    def test_formal_unavailable(self):
        p = job("squares")
        advance(p)
        with (
            patch("arithmos.verify.shutil.which", return_value=None),
            self.assertRaises(ValueError),
        ):
            verify(p)

    @unittest.skipUnless(shutil.which("lean"), "no Lean")
    @compatibility()
    def test_receipts(self):
        for k in ["prime", "squares"]:
            p = job(k, profile="HIGH")
            advance(p)
            r = verify(p)
            p["receipts"] = [r]
            audit(p)
            for name, value in [
                ("proof_sha256", "fake"),
                ("logs", ["sorryAx"] * 2),
                ("independent_kernel", True),
                ("statement", "bad"),
            ]:
                p["receipts"] = [dict(r, **{name: value})]
                with self.assertRaises(ValueError):
                    audit(p)

    def test_no_fake_proof(self):
        p = job("manual")
        p["receipts"] = [{}]
        with self.assertRaises(ValueError):
            audit(p)


class Integration(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.l = Ledger(self.dir / "test.sqlite")
        self.addCleanup(self.l.db.close)
        self.args = SimpleNamespace(
            duration="1h",
            limit=50,
            db=str(self.dir / "test.sqlite"),
            id="pool",
            members=["goldbach", "sum", "prime"],
            action="create",
            explore_every=2,
            budget=65,
        )
        with self.l.db:
            migrate(self.l.db)
            self.l.db.execute("BEGIN IMMEDIATE")
            for name in self.args.members:
                self.l.save(name, job(name), "init", True)
            campaign(self.l, self.args)

    def test_budget(self):
        r = overnight(self.l, "@pool", self.args, campaign)
        self.assertEqual(r["cases"], 50)
        self.assertEqual(self.l.load("@pool")["remaining"], 15)
        self.assertEqual(overnight(self.l, "@pool", self.args, campaign)["cases"], 15)
        self.assertEqual(status(self.l.db, "@pool")["state"], "EXHAUSTED")

    def test_recovery(self):
        with self.l.db:
            self.l.db.execute("INSERT INTO worker VALUES ('prime','old',0,0,'RUNNING')")
        self.assertEqual(status(self.l.db, "prime")["state"], "STALE")
        self.assertEqual(overnight(self.l, "prime", self.args, campaign)["cases"], 41)
        backup(self.l, self.dir / "copy.sqlite")
        restored = Ledger(self.dir / "copy.sqlite")
        self.assertEqual(restored.load("prime"), self.l.load("prime"))
        restored.db.close()

    def test_interrupt(self):
        with patch("arithmos.scheduler.time.sleep", side_effect=KeyboardInterrupt):
            self.assertEqual(
                overnight(self.l, "prime", self.args, campaign)["reason"], "INTERRUPTED"
            )
        self.assertEqual(self.l.load("prime")["cursor"], 32)
        self.assertEqual(overnight(self.l, "prime", self.args, campaign)["cases"], 9)

    def test_duration(self):
        self.assertEqual(duration("72h"), 259200)
        for v in ["-1", "73h", "360000s", "0h"]:
            with self.assertRaises(ValueError):
                duration(v)

    def test_fetch(self):
        for x in ("../x", "/etc/passwd", "1?x=1", "https://a"):
            with self.assertRaises(ValueError):
                endpoint("erdos", x)
        with patch("arithmos.providers.build_opener") as op:
            op.return_value.open.side_effect = OSError
            self.assertIn("unavailable", fetch(self.l.db, "arxiv", "1709.08026"))
        with self.assertRaises(ValueError):
            fetch(self.l.db, "arxiv", "1709.08026")
        self.l.db.execute("UPDATE requests SET at=0")
        with patch("arithmos.providers.build_opener") as op:
            op.return_value.open.return_value.__enter__.return_value.read.return_value = b'<meta name="citation_title" content="Example">'
            one = fetch(self.l.db, "arxiv", "1709.08026")
            self.assertEqual(one, fetch(self.l.db, "arxiv", "1709.08026"))
            self.assertEqual(op.return_value.open.call_count, 1)
            self.assertTrue(prior(dict(sources=[dict(one, expires=0)]))["expired"])

    def test_parsing(self):
        data = b"@[category research solved]\ntheorem erdos_1 : True := by sorry"
        self.assertIn("not checked", parse("erdos", "1", data)["location"])
        with self.assertRaises(ValueError):
            parse("crossref", "10.1000/a", b'{"message":{"DOI":"other"}}')

    def test_no_model(self):
        with (
            patch("arithmos.trials.shutil.which", return_value=None),
            self.assertRaises(ValueError),
        ):
            paired("model", 2)
        with self.assertRaises(ValueError):
            paired("model", 99)

    def test_dashboard(self):
        with self.l.db:
            self.l.db.execute("BEGIN IMMEDIATE")
            self.l.save(
                "note",
                create(Statement(original="<script>alert(1)</script>", source="test")),
                "new",
                True,
            )
        f = self.dir / "snapshot.html"
        dashboard(self.l, f)
        self.assertIn("&lt;script&gt;", f.read_text())
        self.assertNotIn("<script>alert", f.read_text())
        with self.assertRaises(FileExistsError):
            dashboard(self.l, f)

    @compatibility()
    def test_article(self):
        self.assertNotIn(r"\input", escape(r"\input{danger}"))
        p = job("sum")
        advance(p)
        bundle(p, self.dir / "article.zip", True)
        with zipfile.ZipFile(self.dir / "article.zip") as z:
            self.assertIn("publications/article.tex", z.namelist())
            if shutil.which("pdflatex"):
                self.assertTrue(z.read("publications/article.pdf").startswith(b"%PDF"))


class Policy(unittest.TestCase):
    def test_presets(self):
        from arithmos.strategies import REGISTRY, decision

        for preset in REGISTRY:
            p = job("newton", strategy=preset)
            self.assertEqual(decision(p)["preset"], preset)
            advance(p)
            if preset == "FRONTIER":
                self.assertEqual(p["cursor"], 4)
                advance(p)
            self.assertEqual(p["cursor"], 8 if preset == "SYNTHESIZE" else 14)
        with self.assertRaises(ValueError):
            job("prime", goal="REFUTE", strategy="SYNTHESIZE")

    def test_cache_invalidation(self):
        l = Ledger(":memory:")
        with l.db:
            l.db.execute("BEGIN IMMEDIATE")
            l.save("a", job("prime"), "new", True)
            l.load("a")
            l.db.execute("UPDATE history SET data='{}'")
            with self.assertRaises(ValueError):
                l.load("a")
        l.db.close()

    def test_ranges(self):
        from arithmos.artifacts import coverage

        self.assertEqual(
            coverage(
                [dict(start=2, end=4), dict(start=0, end=2), dict(start=5, end=6)]
            )["intervals"],
            [[0, 4], [5, 6]],
        )
        with self.assertRaises(ValueError):
            coverage([dict(start=1, end=4), dict(start=3, end=5)])

    def test_doctor(self):
        from arithmos.diagnostics import inspect

        with tempfile.TemporaryDirectory() as d:
            path = Path(d, "database")
            self.assertEqual(inspect(path)["mandatory_failures"], [])
            path.write_bytes(b"garbage" * 100)
            self.assertTrue(inspect(path)["mandatory_failures"])
