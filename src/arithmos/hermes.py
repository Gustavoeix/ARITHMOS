"""Portable protocol. Standard library only. Receivers retain their trusted parent."""

import hashlib, json, re, math
from copy import deepcopy

SCHEMA = "arithmos/hermes-2.0"
METHODS = (
    "direct",
    "contradiction",
    "induction",
    "descent",
    "invariant",
    "algebra",
    "analysis",
    "combinatorics",
    "construction",
    "refutation",
)


def encode(x):
    return json.dumps(
        x, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    )


def digest(x):
    return hashlib.sha256(encode(x).encode()).hexdigest()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def text(s, n=4000):
    require(isinstance(s, str) and 0 < len(s.strip()) <= n, "missing or oversized text")
    return s


def strings(xs):
    require(type(xs) == list and len(xs) <= 64, "expected short list")
    for item in xs:
        text(item)
    return xs


def seal(state):
    require(len(encode(state).encode()) <= 262144, "checkpoint size limit")
    return {"schema": SCHEMA, "state": state, "sha256": digest(state)}


def unpack(packet):
    require(
        set(packet) == {"schema", "state", "sha256"}
        and packet["schema"] == SCHEMA
        and digest(packet["state"]) == packet["sha256"],
        "invalid HERMES envelope",
    )
    s = deepcopy(packet["state"])
    require(s["lock"] == digest(s["problem"]), "statement changed")
    require(
        s["phase"] in ("THEORY", "REVIEW", "CANDIDATE", "AUDITED", "VERIFIED"),
        "invalid phase",
    )
    require(set(s["frontier"]).isdisjoint(s["facts"]), "conflicting obligations")
    for k, v in s["facts"].items():
        require(
            all(
                d in s["facts"] and s["facts"][d]["order"] < v["order"]
                for d in v["depends"]
            ),
            "missing or cyclic dependency",
        )
    return s


def start(problem, total=24, per_method=6):
    require(
        set(problem)
        <= {"original", "references", "assumptions", "task", "obstacle", "sufficient"},
        "unknown problem field",
    )
    text(problem["original"], 16000)
    for k in ("references", "assumptions"):
        strings(problem.get(k, []))
    require(
        type(total) == type(per_method) == int and 1 <= per_method <= total <= 10000,
        "invalid action budget",
    )
    return seal(
        dict(
            problem=problem,
            lock=digest(problem),
            phase="THEORY",
            facts={},
            discarded={},
            frontier={
                "target": dict(
                    obstacle=text(problem["obstacle"]),
                    sufficient=text(problem["sufficient"]),
                )
            },
            seen=[],
            stalls=0,
            blocked=[],
            spent={},
            total=total,
            per_method=per_method,
            measured_tokens=None,
            unobserved=0,
            candidate=None,
            revision=0,
        )
    )


def charge(s, method, key, tokens=None):
    require(
        method in METHODS and method not in s["blocked"], "change mathematical approach"
    )
    require(key not in s["seen"], "duplicate action")
    require(
        sum(s["spent"].values()) < s["total"]
        and s["spent"].get(method, 0) < s["per_method"],
        "action budget exhausted",
    )
    s["seen"].append(key)
    s["spent"][method] = s["spent"].get(method, 0) + 1
    if tokens is not None:
        require(type(tokens) == int and tokens >= 0, "invalid observed usage")
        s["measured_tokens"] = (s["measured_tokens"] or 0) + tokens
    else:
        s["unobserved"] += 1
    s["revision"] += 1


def advance(packet, event):
    s = unpack(packet)
    if s["phase"] == "CANDIDATE" and event.get("action") == "challenge":
        require(
            set(event) == {"action", "parent", "argument"}
            and event["parent"] == packet["sha256"],
            "invalid review",
        )
        defect = text(event["argument"])
        rejected = digest(s["candidate"])
        s["discarded"][rejected] = dict(reason=defect[:500], method="review")
        s["frontier"]["target"]["review"] = defect
        s.update(
            phase="THEORY",
            candidate=None,
            parent=packet["sha256"],
            revision=s["revision"] + 1,
        )
        return seal(s)
    require(s["phase"] in ("THEORY", "REVIEW"), "theory closed")
    require(
        set(event)
        <= {
            "action",
            "method",
            "argument",
            "depends",
            "focus",
            "name",
            "sufficient",
            "observed_tokens",
            "parent",
            "change",
        }
        and event["parent"] == packet["sha256"],
        "wrong parent or event fields",
    )
    action = event["action"]
    method = event["method"]
    argument = text(event["argument"], 32000)
    focus = event.get("focus", "target")
    require(focus in s["frontier"], "not a live obligation")
    deps = strings(event.get("depends", []))
    require(all(k in s["facts"] for k in deps), "unestablished dependency")
    if s["phase"] == "REVIEW":
        require(
            action == "pivot" and method not in s["blocked"],
            "strategic review required",
        )
        text(event["change"])
    else:
        require(action != "pivot", "no review pending")
    key = digest([focus, " ".join(argument.lower().split())])
    charge(s, method, key, event.get("observed_tokens"))
    if action == "pivot":
        s["frontier"][focus]["obstacle"] = argument
        s["frontier"][focus]["new_route"] = event["change"]
        s.update(phase="THEORY", stalls=0, required_method=method)
    else:
        require(method == s.pop("required_method", method), "follow reviewed approach")
        if action == "reduce":
            name = text(event["name"], 48)
            require(
                re.fullmatch("[a-z][a-z0-9_]*", name)
                and name not in s["facts"]
                and name not in s["frontier"],
                "invalid obligation",
            )
            s["frontier"][name] = dict(
                obstacle=argument, sufficient=text(event["sufficient"]), parent=focus
            )
        elif action == "establish":
            require(
                focus != "target"
                and not any(v.get("parent") == focus for v in s["frontier"].values()),
                "unresolved child or target",
            )
            children = {
                k for k, v in s["facts"].items() if v["goal"]["parent"] == focus
            }
            require(children.issubset(deps), "missing child")
            s["facts"][focus] = dict(
                goal=s["frontier"].pop(focus),
                argument=argument,
                depends=deps,
                order=s["revision"],
                status="PROVISIONAL",
            )
        elif action in ("proof", "counterexample"):
            require(
                focus == "target"
                and set(s["frontier"]) == {"target"}
                and all(
                    k in deps
                    for k, v in s["facts"].items()
                    if v["goal"]["parent"] == "target"
                ),
                "incomplete frontier",
            )
            s.update(
                phase="CANDIDATE",
                candidate=dict(kind=action, argument=argument, depends=deps),
            )
        elif action == "failed":
            s["discarded"][key] = dict(method=method, reason=argument[:500])
        elif action == "necessary":
            s["discarded"][key] = dict(
                method=method, reason="Necessary only: " + argument[:460]
            )
        else:
            raise ValueError("unknown action")
        s["stalls"] = (
            0 if action in ("establish", "proof", "counterexample") else s["stalls"] + 1
        )
        if s["stalls"] >= 2:
            s.update(phase="REVIEW")
            s["blocked"].append(method)
    s["parent"] = packet["sha256"]
    return seal(s)


def accept(parent, events):
    """Reconstruct only permitted deltas. No imported audit, proof code or privileges."""
    require(type(events) == list and 1 <= len(events) <= 64, "invalid delta")
    for event in events:
        parent = advance(parent, event)
    return parent


def context(packet, query="", limit=3500):
    s = unpack(packet)
    words = set(re.findall(r"\w+", query.lower()))

    def score(k):
        return len(
            words.intersection(re.findall(r"\w+", encode(s["facts"][k]).lower()))
        ), s["facts"][k]["order"]

    out = dict(
        lock=s["lock"],
        phase=s["phase"],
        original=s["problem"]["original"],
        assumptions=s["problem"].get("assumptions", []),
        frontier=s["frontier"],
        blocked=s["blocked"],
        last_rejections=[
            s["discarded"][k] for k in reversed(s["seen"][-2:]) if k in s["discarded"]
        ],
        facts={},
        remaining=s["total"] - sum(s["spent"].values()),
        measured_tokens=s["measured_tokens"],
        unobserved_actions=s["unobserved"],
    )
    if len(encode(out)) > limit:
        out.pop("last_rejections")
    require(len(encode(out)) <= limit, "increase limit for mandatory context")

    def closure(k):
        if k in out["facts"]:
            return
        for dep in s["facts"][k]["depends"]:
            closure(dep)
        out["facts"][k] = s["facts"][k]

    for k in sorted(s["facts"], key=score, reverse=True):
        old = out["facts"].copy()
        closure(k)
        if len(encode(out)) > limit:
            out["facts"] = old
    return dict(context=out, estimate_chars_div_4=math.ceil(len(encode(out)) / 4))


if __name__ == "__main__":
    import sys

    def read(path):
        with open(path, encoding="utf8") as f:
            return json.load(f)

    print(encode(accept(read(sys.argv[1]), read(sys.argv[2]))))
