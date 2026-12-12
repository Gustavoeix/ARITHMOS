"""Sequential model-guided searches with independent kernel adjudication."""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from ...ledger import encode
from ..genesis.composition import certify, parse


def inference(request):
    with tempfile.TemporaryDirectory() as d:
        env = {
            "HOME": d,
            "TMPDIR": d,
            "PATH": os.defpath,
            "OPENBLAS_NUM_THREADS": "1",
            "OMP_NUM_THREADS": "2",
        }
        if os.name == "nt":
            env["SystemRoot"] = os.environ["SystemRoot"]
        proc = subprocess.run(
            [sys.executable, "-I", "-m", "arithmos.modules.polymath.local_worker"],
            input=encode(request),
            capture_output=True,
            check=False,
            text=True,
            timeout=120,
            cwd=d,
            env=env,
        )
        if proc.returncode:
            raise ValueError("local model failed: " + proc.stderr[-350:])
        return json.loads(proc.stdout)


def weights(paths):
    if len(paths) != 2:
        raise ValueError("two local GGUF paths required")
    paths = [Path(p).resolve(strict=True) for p in paths]
    hashes = []
    for path in paths:
        if not path.is_file() or path.suffix.lower() != ".gguf":
            raise ValueError("expected local GGUF")
        with path.open("rb") as f:
            if f.read(4) != b"GGUF":
                raise ValueError("missing GGUF header")
            f.seek(0)
            hashes.append(hashlib.file_digest(f, "sha256").hexdigest())
    if hashes[0] == hashes[1]:
        raise ValueError("duplicate model weights")
    return paths, hashes


def cooperate(problem, paths, limit):
    parse(problem)
    paths, hashes = weights(paths)
    runs = []
    for i, path in enumerate(paths):
        row = inference(
            {"path": str(path), "problem": problem, "limit": limit, "reverse": bool(i)}
        )
        row["weights_sha256"] = hashes[i]
        row["result"] = certify(problem, row["result"])
        runs.append(row)
    if (
        not all(r["architecture"] for r in runs)
        or runs[0]["architecture"] == runs[1]["architecture"]
    ):
        raise ValueError("use different GGUF architectures for independent proposals")
    valid = [i for i, r in enumerate(runs) if r["result"]["status"] == "KERNEL_CHECKED"]
    # Ask a second research question only if both independent searches converged.
    if (
        len(valid) == 2
        and runs[0]["result"]["program"] == runs[1]["result"]["program"]
        and runs[1]["result"]["choices"]
    ):
        first = runs[1]["result"]["choices"][0]
        if "pick" in first and len(first["options"]) > 1:
            row = inference(
                {
                    "path": str(paths[1]),
                    "problem": problem,
                    "limit": limit,
                    "reverse": True,
                    "avoid": first["pick"],
                }
            )
            row["weights_sha256"] = hashes[1]
            row["result"] = certify(problem, row["result"])
            row["challenge"] = "seek an alternative to " + first["pick"]
            if row["result"]["status"] == "KERNEL_CHECKED":
                valid.append(len(runs))
            runs.append(row)
    reviews = []
    if len(valid) >= 2:
        proofs = [runs[i]["result"]["program"] for i in (valid[0], valid[-1])]
        for path in paths:
            reviews.append(inference({"path": str(path), "review": proofs}))
    selected = (
        min(
            valid,
            key=lambda i: (
                len(encode(runs[i]["result"]["document"]["proof"])),
                runs[i]["result"]["steps"],
            ),
        )
        if valid
        else None
    )
    return {
        "status": "KERNEL_CHECKED" if valid else "UNRESOLVED",
        "problem": problem,
        "attempts": runs,
        "selected": selected,
        "reviews": reviews,
        "scope": "local model route preferences with symbolic backtracking, advisory reviews",
        "model_calls": sum(len(r["calls"]) for r in runs + reviews),
    }


def replay_methods(record):
    problem = record["problem"]
    attempts = (
        [r["result"] for r in record["attempts"]] if "attempts" in record else [record]
    )
    if not 1 <= len(attempts) <= 3:
        raise ValueError("invalid attempt count")
    proofs = []
    from ..genesis.composition import close

    for attempt in attempts:
        if attempt["status"] == "UNRESOLVED":
            continue
        if attempt["status"] != "KERNEL_CHECKED":
            raise ValueError("invalid status")
        candidate = close(
            problem, attempt["program"], {"problem_hash": attempt["problem_hash"]}
        )
        if candidate["document"] != attempt["document"]:
            raise ValueError("program changed")
        checked = certify(problem, candidate)
        if checked["receipt"] != attempt["receipt"]:
            raise ValueError("receipt mismatch")
        proofs.append(checked["receipt"]["proof_hash"])
    if not proofs:
        raise ValueError("no checked programs")
    if "attempts" in record:
        i = record["selected"]
        if (
            type(i) != int
            or not 0 <= i < len(attempts)
            or attempts[i]["status"] != "KERNEL_CHECKED"
            or record["status"] != "KERNEL_CHECKED"
        ):
            raise ValueError("invalid selection")
    return {
        "verified": len(proofs),
        "distinct": len(set(proofs)),
        "scope": "proofs only, model provenance not authenticated",
    }
