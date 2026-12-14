"""Offline registration and scoring. No model, network or solver execution."""

import argparse, hashlib, itertools, json, secrets
from pathlib import Path

ARMS = ("model", "arithmos-1.1", "arithmos-2.0")


def require(test):
    if not test:
        raise ValueError("invalid or unpaired evaluation")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def register(folder, model, seconds, tokens):
    files = sorted(Path(folder).glob("*.txt"))
    require(files and model and seconds > 0 and tokens > 0)
    ids = [sha(p) for p in files]
    require(len(set(ids)) == len(ids))
    secrets.SystemRandom().shuffle(ids)
    orders = list(itertools.permutations(ARMS))
    return dict(
        protocol="arithmos-comparison-2",
        model=model,
        seconds=seconds,
        tokens=tokens,
        attempts=1,
        cases={k: list(orders[i % 6]) for i, k in enumerate(ids)},
    )


def score(reg, rows):
    require(
        reg["protocol"] == "arithmos-comparison-2"
        and reg["cases"]
        and reg["attempts"] == 1
    )
    require(all(sorted(order) == sorted(ARMS) for order in reg["cases"].values()))
    denominators = {}
    observed = set()
    totals = {
        a: dict(
            solved=0,
            progress=0,
            rigor=0,
            false_proofs=0,
            measured_tokens=0,
            unknown_usage=0,
            over=0,
        )
        for a in ARMS
    }
    for r in rows:
        a, k = r["arm"], r["case"]
        require(
            (k, a) not in observed
            and type(r["position"]) == int
            and 0 <= r["position"] < 3
            and reg["cases"][k][r["position"]] == a
        )
        observed.add((k, a))
        require(
            r["model"] == reg["model"]
            and r["budget_seconds"] == reg["seconds"]
            and r["budget_tokens"] == reg["tokens"]
        )
        require(type(r["elapsed"]) in (int, float) and 0 <= r["elapsed"] < float("inf"))
        require(
            r["verdict"] in ("valid", "invalid", "partial", "none")
            and type(r["claimed"]) is bool
            and r["review"]
            and type(r["rigor"]) == int
            and 0 <= r["rigor"] <= 3
        )
        require(
            type(r["discharged"]) == int
            and type(r["obligations"]) == int
            and 0 <= r["discharged"] <= r["obligations"]
            and r["obligations"] > 0
        )
        require(
            r["verdict"] != "valid"
            or (r["rigor"] == 3 and r["discharged"] == r["obligations"])
        )
        require(denominators.setdefault(k, r["obligations"]) == r["obligations"])
        usage = r["tokens"]
        t = totals[a]
        if usage is None:
            t["unknown_usage"] += 1
        else:
            require(type(usage) == int and usage >= 0)
            t["measured_tokens"] += usage
        t["false_proofs"] += int(r["claimed"] and r["verdict"] == "invalid")
        if r["elapsed"] > reg["seconds"] or (
            usage is not None and usage > reg["tokens"]
        ):
            t["over"] += 1
            continue
        t["solved"] += int(r["verdict"] == "valid")
        t["progress"] += r["discharged"] / r["obligations"]
        t["rigor"] += r["rigor"]
    n = len(reg["cases"])
    require(len(observed) == 3 * n)
    for t in totals.values():
        t["mean_progress"] = t.pop("progress") / n
        t["mean_rigor"] = t.pop("rigor") / n
        t["solved_per_1k_tokens"] = (
            None
            if t["unknown_usage"] or not t["measured_tokens"]
            else 1000 * t["solved"] / t["measured_tokens"]
        )
    return dict(
        cases=n,
        arms=totals,
        token_comparability=not any(t["unknown_usage"] for t in totals.values()),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["register", "score"])
    p.add_argument("input")
    p.add_argument("--model")
    p.add_argument("--seconds", type=int, default=300)
    p.add_argument("--tokens", type=int, default=16000)
    p.add_argument("--records")
    a = p.parse_args()
    if a.mode == "register":
        result = register(a.input, a.model, a.seconds, a.tokens)
    else:
        result = score(
            json.loads(Path(a.input).read_text()),
            json.loads(Path(a.records).read_text()),
        )
    print(json.dumps(result, indent=2))
