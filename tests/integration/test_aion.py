import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from arithmos import aion as a, hermes as h


class Persistence(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.path = Path(d.name) / "case.json"
        self.original = json.loads(
            (
                Path(__file__).resolve().parents[2] / "examples/v2-synthetic.json"
            ).read_text()
        )
        self.p = h.start(self.original)

    def command(self, op="", **kw):
        return a.control(self.path, self.original, "Arithmos Persistence " + op, **kw)[
            "data"
        ]

    def run_steps(self, fn):
        return a.run(self.path, self.original, fn)["data"]

    def attempt(self, b):
        return dict(
            parent=b["parent"],
            action="necessary",
            method="direct",
            argument="Constraint " + str(b["remaining_actions"]),
            observed_tokens=5,
        )

    def test_move_and_resume(self):
        self.command(packet=self.p, actions=1)
        s = self.run_steps(self.attempt)
        self.assertEqual(s["reason"], "actions")
        new = self.path.with_name("new.json")
        shutil.copy(self.path, new)
        self.path = new
        self.assertEqual(self.command("Status"), s)
        self.command("Resume", actions=4)
        self.assertEqual(
            self.run_steps(
                lambda b: self.attempt(b) if b["role"] != "APORIA" else None
            )["packet"]["state"]["phase"],
            "REVIEW",
        )
        self.assertEqual(self.command("Status")["used"], 10)

    def test_interruption(self):
        self.command("Start", packet=self.p)

        def interrupt(b):
            self.command("Pause")
            return self.attempt(b)

        self.assertEqual(self.run_steps(interrupt)["actions"], 0)
        self.command("Resume")
        self.assertEqual(self.run_steps(lambda b: None)["reason"], "host interrupted")
        self.command("Stop")
        with self.assertRaises(ValueError):
            self.command("Resume")
        self.run_steps(lambda b: self.fail())

    def test_time(self):
        with patch.object(a.time, "time", return_value=100):
            self.command(packet=self.p, seconds=5)
        self.assertEqual(self.run_steps(lambda b: self.fail())["reason"], "deadline")

    def test_tokens(self):
        self.command(packet=self.p, tokens=5)
        self.assertEqual(self.run_steps(self.attempt)["reason"], "tokens")
        self.command("Resume", tokens=9)
        self.assertEqual(
            self.run_steps(lambda b: dict(parent=b["parent"], action="solve"))[
                "reason"
            ],
            "usage unavailable",
        )

    def test_closure(self):
        self.command(packet=self.p)
        with patch("arithmos.discovery.final", side_effect=AssertionError):
            s = self.run_steps(
                lambda b: dict(
                    parent=b["parent"],
                    action="audit" if b["role"] == "ELEGCHOS" else "solve",
                )
            )
            self.assertEqual(self.command("Status"), s)
            self.assertEqual((s["status"], s["actions"]), ("solved", 2))

    def test_false_solution(self):
        self.original = dict(
            original="Arbitrary question", obstacle="gap", sufficient="all cases"
        )
        self.command(packet=h.start(self.original), actions=1)
        s = self.run_steps(
            lambda b: dict(
                action="proof", method="direct", argument="obvious", parent=b["parent"]
            )
        )
        self.assertEqual(s["status"], "paused")
        self.command("Resume", actions=3)
        with self.assertRaises(ValueError):
            self.run_steps(lambda b: dict(parent=b["parent"], action="audit"))
        s["status"] = "solved"
        self.path.write_text(h.encode(a.pack(s)))
        with self.assertRaises(ValueError):
            self.command("Status")

    def test_integrity(self):
        self.command(packet=self.p)
        with self.assertRaises(ValueError):
            a.load(self.path, dict(self.original, original="other"))
        self.path.write_text(self.path.read_text().replace("active", "stopped"))
        with self.assertRaises(ValueError):
            self.command("Status")

    def test_optional_api(self):
        client = Mock()
        with self.assertRaises(ValueError):
            a.persistent_response(client, {})
        client.responses.create.assert_not_called()
        a.persistent_response(client, {}, enabled=True)
        self.assertEqual(
            client.responses.create.call_args.kwargs["tools"], [{"type": "clock"}]
        )

    def test_goal(self):
        self.command(packet=self.p)
        setter = Mock()
        a.bind_goal(self.path, self.original, setter)
        self.assertIn(h.digest(self.original), setter.call_args.kwargs["objective"])
        self.command("Pause")
        with self.assertRaises(ValueError):
            a.bind_goal(self.path, self.original, setter)
        setter.assert_called_once()

    def test_reopen(self):
        self.original = dict(
            original="Question", obstacle="case", sufficient="all cases"
        )
        self.command(packet=h.start(self.original), actions=2)

        def propose(b):
            if b["role"] == "ELEGCHOS":
                return dict(
                    action="challenge", parent=b["parent"], argument="boundary missing"
                )
            return dict(
                action="proof",
                method="direct",
                argument="interior only",
                parent=b["parent"],
            )

        s = self.run_steps(propose)
        self.assertEqual(s["packet"]["state"]["phase"], "THEORY")
        self.assertEqual(
            s["packet"]["state"]["frontier"]["target"]["review"], "boundary missing"
        )

    def test_isolated_skill(self):
        import runpy, subprocess, sys, zipfile

        root = Path(__file__).resolve().parents[2]
        d = self.path.parent
        self.command(packet=self.p)
        runpy.run_path(str(root / "scripts/package_v2.py"))["build"](d)
        with zipfile.ZipFile(d / "arithmos-3.0-skill.zip") as archive:
            archive.extractall(d)
        subprocess.run(
            [
                sys.executable,
                "-I",
                d / "arithmos-discovery/scripts/aion.py",
                "Arithmos Persistence Pause",
                self.path,
                root / "examples/v2-synthetic.json",
            ],
            capture_output=True,
            check=True,
        )
        self.assertEqual(self.command("Status")["status"], "paused")
        self.assertEqual(self.command("Resume")["packet"], self.p)

    def test_active_and_terminal_checkpoint_cap(self):
        self.command("START", packet=self.p, checkpoints=2)
        self.assertEqual(self.command("ACTIVE")["status"], "active")
        with self.assertRaises(ValueError):
            self.command("START", checkpoints=15)
        self.command("PAUSE")
        saved = self.path.read_bytes()
        self.assertEqual(self.command("ACTIVE")["status"], "paused")
        self.assertEqual(self.path.read_bytes(), saved)
        self.command("RESUME")
        seen = []

        def work(b):
            seen.append(b["remaining_checkpoints"])
            return self.attempt(b)

        end = self.run_steps(work)
        self.assertEqual(seen, [2, 1])
        self.assertEqual(
            (end["status"], end["reason"]), ("stopped", "checkpoint limit")
        )
        self.assertEqual(self.command("STATUS"), end)
        with self.assertRaises(ValueError):
            self.command("RESUME", checkpoints=3)
        self.run_steps(lambda b: self.fail())

    def test_old_checkpoint_and_last_audit(self):
        self.command(packet=self.p)
        self.assertNotIn("checkpoint_limit", self.command("ACTIVE"))
        self.command("RESUME", checkpoints=2)
        s = self.run_steps(
            lambda b: dict(
                parent=b["parent"],
                action="audit" if b["role"] == "ELEGCHOS" else "solve",
            )
        )
        self.assertEqual((s["status"], s["actions"]), ("solved", 2))
        with self.assertRaises(ValueError):
            self.command("RESUME")

    def test_limits_rejected(self):
        for cap in [0, False, -1, 2.5]:
            with self.assertRaises(ValueError):
                self.command("START", packet=self.p, checkpoints=cap)
        self.command("START", packet=self.p, checkpoints=1)
        with self.assertRaises(ValueError):
            self.command("ACTIVE", checkpoints=10)
        self.command("STOP")
        self.assertEqual(self.command("ACTIVE")["status"], "stopped")
