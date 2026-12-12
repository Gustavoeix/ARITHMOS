"""Generate fresh instances only after fixing solver code. No labels in prompts."""

import hashlib
import json
import random
import re
import secrets
import subprocess
import sys
import tempfile
import time
from itertools import combinations
from pathlib import Path

from .exact import Norm, Integral, Partitions, Trees
from .ledger import digest, encode
from .domains import solve

ROOT = Path(__file__).parent
ARMS = ("codex", "assisted", "sympy")
SECONDS = 45
TOKEN_LIMIT = 16384


def freeze():
    return digest(
        {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in [
                Path(__file__),
                ROOT / "domains.py",
                ROOT / "exact.py",
                ROOT / "symbolic_worker.py",
            ]
        }
    )


def generate(seed, blocks):
    rng = random.Random(seed)
    pick = rng.randint
    cases = []
    for _ in range(blocks):
        n = pick(6, 9)
        edges = sorted(
            rng.sample(list(combinations(range(n), 2)), pick(n + 2, min(15, n + 6)))
        )
        cases.extend(
            [
                Norm(
                    kind="quadratic_norm",
                    a=pick(2, 39),
                    b=pick(2, 17),
                    d=rng.choice([-19, -7, -3, 2, 3, 5, 13]),
                    power=pick(3, 11),
                ),
                Integral(
                    kind="integral",
                    coefficients=[pick(-30, 30) for _ in range(pick(5, 11))],
                    lower=pick(-9, -1),
                    upper=pick(1, 9),
                ),
                Partitions(kind="set_partitions", n=pick(16, 75), k=pick(3, 15)),
                Trees(kind="spanning_trees", n=n, edges=[list(e) for e in edges]),
            ]
        )
    rng.shuffle(cases)
    return cases


def seal(blocks):
    if not 1 <= blocks <= 10:
        raise ValueError("specify --limit 1..10 blocks of four")
    code = freeze()
    while True:
        seed = secrets.token_hex(32)
        ids = [digest(t.model_dump()) for t in generate(seed, blocks)]
        if len(set(ids)) == len(ids):
            return dict(code=code, seed=seed, blocks=blocks, ids=ids)


def decode(stdout):
    events = [json.loads(line) for line in stdout.splitlines()]
    items = [e["item"] for e in events if e.get("type") == "item.completed"]
    if any(
        e["item"]["type"] not in ("reasoning", "agent_message")
        for e in events
        if e.get("type", "").startswith("item.")
    ):
        raise ValueError("tool use")
    messages = [i["text"].strip() for i in items if i["type"] == "agent_message"]
    usage = [e["usage"] for e in events if e.get("type") == "turn.completed"]
    if len(messages) != 1 or len(usage) != 1:
        raise ValueError("incomplete turn")
    return dict(answer=messages[0], usage=usage[0])


def attempt(t, arm, model, python):
    start = time.monotonic()
    row = dict(arm=arm, status="BLOCKED")
    try:
        with tempfile.TemporaryDirectory() as cwd:
            data = None
            if arm == "sympy":
                cmd = [python, "-I", str(ROOT / "symbolic_worker.py")]
                data = encode(t.model_dump())
            else:
                prompt = (
                    t.text()
                    + " No tools. Output only a reduced fraction p/q or an integer, no formatting."
                )
                if arm == "assisted":
                    value = solve(t, 0, 1)[3]["answer"]
                    prompt += " ARITHMOS computation: " + value
                cmd = [
                    "codex",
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
                ]
            p = subprocess.run(
                cmd,
                input=data or "",
                capture_output=True,
                text=True,
                cwd=cwd,
                timeout=max(0, SECONDS - (time.monotonic() - start)),
            )
            if p.returncode:
                row["exit"] = p.returncode
                return row
            row.update(json.loads(p.stdout) if arm == "sympy" else decode(p.stdout))
            usage = row.get("usage")
            row["status"] = (
                "OVER_BUDGET"
                if arm != "sympy"
                and usage["input_tokens"] + usage["output_tokens"] > TOKEN_LIMIT
                else "ANSWER"
            )
    except subprocess.TimeoutExpired:
        row["status"] = "TIMEOUT"
    except (OSError, ValueError, KeyError, TypeError) as exc:
        row["error"] = type(exc).__name__
    finally:
        row["seconds"] = time.monotonic() - start
        if row["seconds"] > SECONDS:
            row["status"] = "TIMEOUT"
    return row


def evaluate(manifest, model=None, python=sys.executable):
    if (
        manifest["code"] != freeze()
        or not 1 <= manifest["blocks"] <= 10
        or not re.fullmatch("[0-9a-f]{64}", manifest["seed"])
    ):
        raise ValueError("invalid manifest or changed code")
    cases = generate(manifest["seed"], manifest["blocks"])
    if [digest(t.model_dump()) for t in cases] != manifest["ids"]:
        raise ValueError("case mismatch")
    rows = []
    blocked = not model
    for i, t in enumerate(cases):
        results = {}
        for arm in ARMS if i % 2 == 0 else ARMS[::-1]:
            if blocked and arm != "sympy":
                row = dict(status="SKIPPED", arm=arm)
            else:
                row = attempt(t, arm, model, python)
                if arm != "sympy" and row["status"] == "BLOCKED":
                    blocked = True
            results[arm] = row
        key = str(t.value(True))
        for r in results.values():
            if r["status"] == "ANSWER":
                r["status"] = "CORRECT" if r["answer"] == key else "WRONG"
        rows.append(dict(task=t.model_dump(), expected=key, results=results))
    paired = [
        r
        for r in rows
        if all(v["status"] not in ("BLOCKED", "SKIPPED") for v in r["results"].values())
    ]
    return dict(
        manifest=manifest,
        model=model,
        seconds=SECONDS,
        token_ceiling=TOKEN_LIMIT,
        paired_cases=len(paired),
        paired_accuracy={
            arm: sum(r["results"][arm]["status"] == "CORRECT" for r in paired)
            / len(paired)
            for arm in ARMS
        }
        if paired
        else None,
        rows=rows,
    )
