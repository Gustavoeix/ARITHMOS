"""Opt-in paired model evaluation on fixed public inputs only."""

import json
import shutil
import subprocess
import tempfile
import time

from .ledger import Statement, advance, create


def paired(model, cap):
    if not model or not 2 <= cap <= 6 or cap % 2:
        raise ValueError(
            "specify --model and even --limit from 2 through 6 for model calls"
        )
    cli = shutil.which("codex")
    if not cli:
        raise ValueError("Codex CLI unavailable")
    records = []
    for idx, (a, b, c) in enumerate([(1, 1, 41), (1, 1, 17), (2, 3, 53)][: cap // 2]):
        question = f"For every natural n including 0 is {a}n^2+{b}n+{c} prime?"
        task = Statement(
            original=question,
            source="public benchmark",
            task={"kind": "prime", "a": a, "b": b, "c": c},
        )
        st = time.perf_counter_ns()
        p = create(task, profile="HIGH")
        advance(p)
        overhead = time.perf_counter_ns() - st
        if not p["witness"]:
            raise ValueError("incomplete reference answer")
        for assisted in [False, True] if idx % 2 == 0 else [True, False]:
            prompt = (
                question
                + " No tools. Answer only with the first counterexample n, or UNIVERSAL."
            )
            if assisted:
                prompt += " ARITHMOS local computation: " + json.dumps(p["witness"])
            start = time.perf_counter_ns()
            row = dict(
                assisted=assisted,
                question=question,
                local_ns=overhead if assisted else 0,
                model=model,
                usage=None,
                status="BLOCKED",
            )
            records.append(row)
            with tempfile.TemporaryDirectory() as d:
                try:
                    proc = subprocess.run(
                        [
                            cli,
                            "exec",
                            "--ephemeral",
                            "--skip-git-repo-check",
                            "--sandbox",
                            "read-only",
                            "--json",
                            "-m",
                            model,
                            "-c",
                            'model_reasoning_effort="low"',
                            prompt,
                        ],
                        stdin=subprocess.DEVNULL,
                        capture_output=True,
                        text=True,
                        cwd=d,
                        timeout=45,
                    )
                    if proc.returncode:
                        row["exit"] = proc.returncode
                        return records
                    events = [json.loads(line) for line in proc.stdout.splitlines()]
                    items = [
                        e["item"] for e in events if e.get("type") == "item.completed"
                    ]
                    if any(
                        i["type"] not in ("agent_message", "reasoning") for i in items
                    ):
                        raise ValueError("unexpected tool use")
                    answer = next(
                        i["text"] for i in items if i["type"] == "agent_message"
                    ).strip()
                    row.update(
                        status="CORRECT"
                        if answer == str(p["witness"]["n"])
                        else "INVALID",
                        usage=next(
                            (
                                e.get("usage")
                                for e in events
                                if e["type"] == "turn.completed"
                            ),
                            None,
                        ),
                    )
                except (
                    subprocess.TimeoutExpired,
                    ValueError,
                    StopIteration,
                    KeyError,
                ) as exc:
                    row["error"] = type(exc).__name__
                    return records
                finally:
                    row["wall_ns"] = time.perf_counter_ns() - start
    return records
