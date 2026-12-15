import json, os, sys, tempfile, subprocess, unittest, zipfile, runpy
from pathlib import Path
from unittest.mock import patch
from datetime import date
from arithmos.discovery import start, solve, audit, final, route
from arithmos.hermes import advance, accept, context, seal, unpack
from arithmos.heuresis import scan, rank

ROOT = Path(__file__).resolve().parents[2]


def problem():
    return json.loads((ROOT / "examples/v2-synthetic.json").read_bytes())


def event(p, action, method="direct", argument="first observation", **extra):
    return dict(
        action=action, method=method, argument=argument, parent=p["sha256"], **extra
    )


def step(p, *args, **kw):
    return advance(p, event(p, *args, **kw))


def orbit():
    from arithmos.hermes import encode

    data = dict(
        initial=[1, 2],
        transition=dict(kind="map", first=[dict(c=2, x=1)], second=[dict(c=2, y=1)]),
        goal=[dict(c=2, x=1), dict(c=-1, y=1)],
    )
    return dict(
        original="For every n >= 0, the specified orbit satisfies goal = 0. "
        + encode(data),
        task=dict(kind="orbit", data=data),
        obstacle="inductive step",
        sufficient="preservation",
    )


class Discovery(unittest.TestCase):
    def test_lazy(self):
        with (
            patch("arithmos.modules.theoretica.orbit.lean", side_effect=AssertionError),
            patch("arithmos.identities.formal_identity", side_effect=AssertionError),
            patch("arithmos.process.execute", side_effect=AssertionError),
        ):
            for q in (problem(), orbit()):
                p = start(q)
                with self.assertRaises(ValueError):
                    final(p, q)
                r = solve(p)
                with self.assertRaises(ValueError):
                    final(r, q)
                self.assertEqual(audit(r, q)["state"]["phase"], "AUDITED")

    def test_direct_before_expensive_search(self):
        with patch(
            "arithmos.modules.polymath.orbit.investigate", side_effect=AssertionError
        ):
            self.assertEqual(
                solve(start(orbit()))["state"]["candidate"]["route"], "direct"
            )

    def test_selective(self):
        p = start(problem())
        self.assertEqual(route(p)["role"], "THEORIA")
        called = []
        route(p, "construction", lambda role, c: called.append(role))
        self.assertEqual(called, ["GENESIS"])
        self.assertEqual(route(solve(p))["role"], "ELEGCHOS")

    def test_pivot(self):
        p = step(start(problem()), "necessary")
        with self.assertRaises(ValueError):
            step(p, "failed", argument=" First   observation ")
        r = step(p, "failed", argument="no descent")
        self.assertEqual(route(r)["role"], "APORIA")
        with self.assertRaises(ValueError):
            step(r, "proof")
        with self.assertRaises(ValueError):
            step(r, "pivot", change="repeat")
        r = step(r, "pivot", "algebra", "change basis", change="coefficient comparison")
        self.assertEqual(solve(r)["state"]["phase"], "CANDIDATE")

    def test_budget(self):
        p = step(start(problem(), 1, 1), "failed", observed_tokens=30)
        self.assertEqual(route(p)["role"], "OIKONOMIA")
        self.assertEqual(context(p)["context"]["measured_tokens"], 30)
        with self.assertRaises(ValueError):
            solve(p)

    def test_memory(self):
        p = start(problem())
        for i in range(3):
            name = "a" + str(i)
            p = step(
                p,
                "reduce",
                argument="step " + str(i),
                name=name,
                sufficient="substitution into target",
            )
            p = step(
                p,
                "establish",
                focus=name,
                argument=("special " if i == 0 else "other ") + "x" * 900,
            )
        c = context(p, "special", 1550)
        self.assertEqual(list(c["context"]["facts"]), ["a0"])
        self.assertIsNone(c["context"]["measured_tokens"])
        with self.assertRaises(ValueError):
            step(p, "proof", depends=["a0"])

    def test_integrity(self):
        p = start(problem())
        with self.assertRaises(ValueError):
            accept(p, [dict(event(p, "proof"), parent="fake")])
        with self.assertRaises(ValueError):
            step(p, "proof", depends=["missing"])
        with self.assertRaises(ValueError):
            step(p, "proof", audit=True)
        r = solve(p)
        r["state"]["problem"]["original"] = "other"
        with self.assertRaises(ValueError):
            unpack(r)
        with self.assertRaises(ValueError):
            audit(seal(r["state"]), problem())
        q = problem()
        q["original"] = "Weakened version"
        with self.assertRaises(ValueError):
            audit(solve(start(q)), q)

    def test_challenge(self):
        p = step(start(problem()), "proof", argument="Unjustified")
        q = accept(
            p,
            [
                {
                    "action": "challenge",
                    "argument": "missing equality",
                    "parent": p["sha256"],
                }
            ],
        )
        self.assertEqual(q["state"]["phase"], "THEORY")
        with self.assertRaises(ValueError):
            step(q, "proof", argument="Unjustified")

    def test_reopen(self):
        q = problem()
        p = audit(solve(start(q)), q)
        with patch(
            "arithmos.modules.theoretica.orbit.certify", side_effect=ValueError("gap")
        ):
            self.assertEqual(final(p, q)["state"]["phase"], "THEORY")
        p["state"]["checked"]["argument"] = "invented"
        with self.assertRaises(ValueError):
            final(seal(p["state"]), q)

    @unittest.skipUnless(os.getenv("ARITHMOS_LEAN24"), "requires Lean 4.24")
    def test_synthetic_final(self):
        false = problem()
        false["original"] = false["original"].replace("9", "8")
        false["task"]["right"] = "x**2-8"
        false_orbit = orbit()
        false_orbit["task"]["data"]["transition"]["second"][0]["c"] = 3
        from arithmos.hermes import encode

        false_orbit["original"] = (
            "For every n >= 0, the specified orbit satisfies goal = 0. "
            + encode(false_orbit["task"]["data"])
        )
        for q in [problem(), false, orbit(), false_orbit]:
            r = final(
                audit(solve(start(q)), q), q, bool(os.getenv("ARITHMOS_MATHLIB_PATH"))
            )["state"]
            self.assertEqual(r["phase"], "VERIFIED", r.get("formal_failure"))

    def test_portable(self):
        with tempfile.TemporaryDirectory() as d:
            build = runpy.run_path(str(ROOT / "scripts/package_v2.py"))["build"]
            self.assertEqual(build(d), build(d))
            p = start(problem())
            es = [
                event(
                    p,
                    "proof",
                    argument="Expand x² + 3x − 3x − 9. Opposite terms cancel for every integer x.",
                )
            ]
            for k, data in [("parent", p), ("delta", es)]:
                Path(d, k).write_text(json.dumps(data))
            for f in Path(d).glob("*.zip"):
                with zipfile.ZipFile(f) as z:
                    self.assertIsNone(z.testzip())
                    self.assertEqual(sum("/references/" in n for n in z.namelist()), 15)
                    if "plugin" in f.name:
                        self.assertEqual(
                            json.loads(z.read("plugin.json"))["version"], "3.0.2"
                        )
                    script = next(n for n in z.namelist() if n.endswith("hermes.py"))
                    z.extractall(d)
                    raw = subprocess.check_output(
                        [sys.executable, "-I", script, "parent", "delta"], cwd=d
                    )
                    self.assertEqual(json.loads(raw), accept(p, es))
                    self.assertEqual(
                        audit(json.loads(raw), problem())["state"]["phase"], "AUDITED"
                    )

    def test_triage(self):
        ev = [
            dict(
                kind=k,
                finding="synthetic review",
                url=f"https://{k}.example.org/record",
                date="2026-01-02",
                verdict="open" if k == "primary" else "clear",
            )
            for k in ("primary", "solutions", "equivalence", "related", "corrections")
        ]
        doc = dict(
            original="Synthetic claim",
            paper="demo",
            evidence=ev,
            signals=["finite"],
            plan=dict(method="induction", obstacle="step case", test="base cases"),
        )
        now = date(2026, 1, 3)
        self.assertFalse(rank([doc], today=now)["deepen"])
        from arithmos.heuresis import recurrence_text

        params = dict(a=1, b=-2, first=1, second=2, avoid=18)
        doc.update(original=recurrence_text(params), recurrence=params)
        self.assertTrue(rank([doc], today=now)["deepen"])
        self.assertFalse(rank([doc], today=date(2026, 6, 1))["deepen"])
        ev[1]["verdict"] = "solved"
        self.assertEqual(rank([doc], today=now)["candidates"][0]["status"], "EXCLUDED")
        rows = scan(
            [
                dict(
                    source="left-to-solve",
                    url="https://example.org/a",
                    excerpt="Conjecture 1. test",
                ),
                dict(source="arxiv", url="https://localhost/a"),
            ],
            ":memory:",
        )
        self.assertTrue(rows[0]["leads"])
        self.assertEqual(rows[1]["status"], "UNAVAILABLE")

    def test_benchmark(self):
        api = runpy.run_path(str(ROOT / "benchmarks/runners/v2.py"))
        with tempfile.TemporaryDirectory() as d:
            Path(d, "test.txt").write_text("synthetic")
            reg = api["register"](d, "fixture", 10, 100)
            k, order = next(iter(reg["cases"].items()))
            rows = [
                dict(
                    case=k,
                    position=i,
                    arm=a,
                    model="fixture",
                    budget_seconds=10,
                    budget_tokens=100,
                    elapsed=1,
                    tokens=None,
                    verdict="invalid",
                    claimed=True,
                    review="wrong base",
                    discharged=0,
                    obligations=2,
                    rigor=0,
                )
                for i, a in enumerate(order)
            ]
            self.assertFalse(api["score"](reg, rows)["token_comparability"])
            with self.assertRaises(ValueError):
                api["score"](reg, rows[:-1])
