from arithmos.process import compatibility
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from arithmos.ledger import Ledger
from arithmos.modules.polymath.checker import check, confirm, review
from arithmos.modules.polymath.expedition import audit, command, initial, tick, witness
from arithmos.modules.polymath.formal import batch_source, compile_twice, source
from arithmos.modules.polymath.lift import lift, survey
from arithmos.verify import sha

ROOT = Path(__file__).resolve().parents[2] / "evidence" / "egyptian"


def fixture(name):
    return json.loads((ROOT / (name + ".json")).read_bytes())


class Expedition(unittest.TestCase):
    def test_resume(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d) / "ledger.sqlite"
            a = SimpleNamespace(action="create", limit=2)
            l = Ledger(db)
            try:
                command(l, a, "test")
                a.action = "run"
                self.assertEqual(command(l, a, "test")["processed"], 2)
            finally:
                l.db.close()
            l = Ledger(db)
            try:
                self.assertEqual(command(l, a, "test")["processed"], 4)
                a.action = "verify"
                with self.assertRaises(ValueError):
                    command(l, a, "test")
                a.action = "run"
                a.limit = 100
                result = command(l, a, "test")
                self.assertEqual(result["covered"], 9204)
                self.assertEqual(len(result["unresolved"]), 36)
                self.assertIsNone(result["receipt"])
                a.action = "audit"
                self.assertEqual(command(l, a, "test"), result)
            finally:
                l.db.close()

    def test_tamper(self):
        p = initial()
        tick(p)
        p["decisions"][0]["action"] = "consensus"
        with self.assertRaises(ValueError):
            audit(p, True)
        p["certificates"][0]["polys"][0][0] += 1
        with self.assertRaises(ValueError):
            audit(p)

    def test_independent(self):
        p = fixture("study")
        with patch(
            "arithmos.modules.polymath.expedition.propose", side_effect=AssertionError
        ):
            self.assertEqual(review(p["certificates"])["covered"], 9204)
            with self.assertRaises(ValueError):
                review(p["certificates"] * 2)
            for invalid in (0, True, -1):
                with self.assertRaises(ValueError):
                    check(4, 2, [[invalid], [1], [1]])

    def test_survey(self):
        p = fixture("study")
        s = survey(p, 100000)
        self.assertEqual(s, fixture("survey"))
        self.assertEqual(confirm(p["certificates"], s)["checked"], 99999)
        s["additional"].pop()
        with self.assertRaises(ValueError):
            confirm(p["certificates"], s)

    @compatibility()
    def test_archived_proofs(self):
        p = fixture("study")
        s = fixture("survey")
        report = fixture("certification")
        self.assertEqual(source(p["certificates"]), (ROOT / "Cover.lean").read_text())
        self.assertEqual(report["base"], p["receipt"])
        rows = s["additional"]
        hashes = [
            sha(batch_source(rows[i : i + 8]).encode()) for i in range(0, len(rows), 8)
        ]
        self.assertEqual(hashes, [b["sha256"] for b in report["batches"]])
        audit(p, True)

    def test_instance(self):
        p = fixture("study")
        for n in (2, 3, 169, 94441, 10**90 + 2):
            w = witness(p, n)
            x, y, z = w["denominators"]
            self.assertEqual(4 * x * y * z, n * (x * y + y * z + z * x))
        for n in (True, 1, 10**100):
            with self.assertRaises(ValueError):
                witness(p, n)
        self.assertEqual(lift(94441)["m"], 1188)

    @unittest.skipUnless(
        shutil.which(os.getenv("ARITHMOS_LEAN24", "lean-4.24.0")),
        "Lean 4.24 unavailable",
    )
    @compatibility()
    def test_lean(self):
        rows = [lift(94441), lift(169)]
        self.assertEqual(len(compile_twice(batch_source(rows), "test")["logs"]), 2)

    def test_prime_reduction(self):
        from arithmos.modules.polymath.lift import frontier

        p = fixture("study")
        s = frontier(p, 1000000)
        self.assertEqual(s, fixture("prime"))
        self.assertEqual(confirm(p["certificates"], s)["checked"], 999999)
        self.assertEqual(witness(p, 564001, s)["details"]["scale"], 751)
        self.assertEqual(witness(p, 196561, s)["status"], "CHECKED_INSTANCE")
        with self.assertRaises(ValueError):
            witness(p, 1000001, s)
        s["additional"].pop()
        with self.assertRaises(ValueError):
            confirm(p["certificates"], s)

    @compatibility()
    def test_prime_receipts(self):
        from arithmos.ledger import digest

        s = fixture("prime")
        report = fixture("prime-certification")
        self.assertEqual(report["survey_hash"], digest(s))
        self.assertEqual(report["report"], confirm(fixture("study")["certificates"], s))
        rows = s["additional"]
        hashes = [
            sha(batch_source(rows[i : i + 8]).encode()) for i in range(0, len(rows), 8)
        ]
        self.assertEqual(hashes, [b["sha256"] for b in report["batches"]])
