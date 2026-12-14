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
        s["phase"]
        in ("THEORY", "REVIEW", "CANDIDATE", "AUDITED", "VERIFIED", "ASSISTED_REVIEW"),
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


def norm(s):
    return " ".join(s.casefold().split())


def assess(s, focus, method, kind, structural=False):
    """A second failure only corroborates a stall at the same live obstacle."""
    state = digest([focus, s["frontier"].get(focus), sorted(s["facts"])])

    prior = s.get("progress", {})
    stagnant = kind in ("necessary", "failed", "unsubstantiated")
    repeated = (
        stagnant
        and prior.get("stagnant")
        and prior.get("front") == state
        and prior.get("method") == method
    )
    s["progress"] = dict(
        kind=kind, focus=focus, front=state, method=method, stagnant=stagnant
    )
    s["stalls"] = 2 if repeated else int(stagnant)
    if structural or repeated:
        s["phase"] = "REVIEW"
        if structural:
            s.setdefault("retired", {}).setdefault(focus, []).append(method)
        s["blocked"] = [method]
        s["review_focus"] = focus


def advance(packet, event):
    s = unpack(packet)
    if (
        s["phase"] in ("CANDIDATE", "ASSISTED_REVIEW")
        and event.get("action") == "challenge"
    ):
        require(
            set(event) == {"action", "parent", "argument"}
            and event["parent"] == packet["sha256"],
            "invalid review",
        )
        s.pop("review", None)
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
            "reverse",
            "measure",
            "family",
            "remaining",
            "reason",
        }
        and event["parent"] == packet["sha256"],
        "wrong parent or event fields",
    )
    action = event["action"]
    method = event["method"]
    argument = text(event["argument"], 32000)
    focus = event.get("focus", "target")
    require(focus in s["frontier"], "not a live obligation")
    require(
        method not in s.get("retired", {}).get(focus, []),
        "structurally excluded method at this obligation",
    )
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
    key = digest([focus, norm(argument)])
    kind = action
    goal = s["frontier"][focus]
    charge(s, method, key, event.get("observed_tokens"))
    if action == "pivot":
        require(
            focus == s.pop("review_focus", focus)
            and norm(event["change"]) != norm(goal["obstacle"]),
            "review the stalled obligation",
        )
        goal["diagnosis"] = argument
        s["frontier"][focus]["new_route"] = event["change"]
        s.update(phase="THEORY", stalls=0, required_method=method, blocked=[])
        assess(s, focus, method, "pivot")
    else:
        require(method == s.pop("required_method", method), "follow reviewed approach")
        if action in ("reduce", "equivalence", "simplify"):
            link = text(event["sufficient"])
            require(
                norm(argument)
                not in {norm(v["obstacle"]) for v in s["frontier"].values()}
                and norm(argument) != norm(link),
                "circular or duplicate reduction",
            )
            detail = {}
            if action == "equivalence":
                reverse = text(event["reverse"])
                require(norm(reverse) != norm(link), "both directions required")
                detail["reverse"] = reverse
            if action == "simplify":
                metric = event["measure"]
                require(
                    set(metric) == {"name", "before", "after"}
                    and type(metric["before"]) == type(metric["after"]) == int
                    and 0 <= metric["after"] < metric["before"],
                    "no decreasing measure",
                )
                text(metric["name"])
                if "measure" in goal:
                    require(
                        metric["name"] == goal["measure"]["name"]
                        and metric["before"] == goal["measure"]["after"],
                        "discontinuous measure",
                    )
                detail["measure"] = metric
            if action == "reduce":
                kind = "sufficient" if event.get("reason") else "unsubstantiated"
                if kind == "sufficient":
                    detail["gain"] = text(event["reason"])
                    require(
                        norm(detail["gain"]) not in (norm(argument), norm(link)),
                        "missing structural gain",
                    )
            detail["relation"] = kind
            name = text(event["name"], 48)
            require(
                re.fullmatch("[a-z][a-z0-9_]*", name)
                and name not in s["facts"]
                and name not in s["frontier"],
                "invalid obligation",
            )
            s["frontier"][name] = dict(
                obstacle=argument, sufficient=link, parent=focus, **detail
            )
        elif action in ("eliminate", "exclude"):
            family = text(event["family"], 300)
            sig = digest([focus, norm(family)])
            exclusions = s.setdefault("exclusions", {})
            require(sig not in exclusions, "family already eliminated")
            exclusions[sig] = dict(
                focus=focus,
                family=family,
                reason=argument,
                method=method,
                scope="reported",
            )
            if action == "eliminate":
                remaining = text(event["remaining"])
                require(
                    norm(remaining)
                    not in (
                        norm(family),
                        norm(goal["obstacle"]),
                        norm(goal.get("remaining", "")),
                    ),
                    "no narrowing",
                )
                goal["remaining"] = remaining
            else:
                goal["obstruction"] = argument
                goal["excluded_family"] = family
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
        assess(s, focus, method, kind, action == "exclude")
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
        progress=s.get("progress", {}).get("kind"),
        required_method=s.get("required_method"),
        retired=s.get("retired", {}),
        last_rejections=[
            s["discarded"][k] for k in reversed(s["seen"][-2:]) if k in s["discarded"]
        ],
        facts={},
        remaining=s["total"] - sum(s["spent"].values()),
        measured_tokens=s["measured_tokens"],
        unobserved_actions=s["unobserved"],
    )
    for optional in ("retired", "required_method", "last_rejections", "progress"):
        if not out[optional]:
            del out[optional]
    if len(encode(out)) > limit:
        out.pop("last_rejections", None)
    require(len(encode(out)) <= limit, "increase limit for mandatory context")

    if s.get("candidate"):
        candidate = s["candidate"]
        out["candidate"] = candidate
        if len(encode(out)) > limit:
            out["candidate"] = {
                "sha256": digest(candidate),
                "retrieve": "state.candidate before reviewing",
            }
            require(len(encode(out)) <= limit, "increase limit for candidate locator")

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


def assisted(packet, anchor, review):
    """Record an attributed conventional review. This never authorizes compilation."""
    s = unpack(packet)
    require(
        s["phase"] == "CANDIDATE"
        and encode(anchor) == encode(s["problem"])
        and set(s["frontier"]) == {"target"},
        "candidate and original required",
    )
    candidate = s["candidate"]
    require(
        candidate["kind"] in ("proof", "counterexample"),
        "conventional solution required",
    )
    text(candidate["argument"], 32000)
    deps = set(strings(candidate.get("depends", [])))
    require(
        deps <= set(s["facts"])
        and all(
            k in deps for k, v in s["facts"].items() if v["goal"]["parent"] == "target"
        ),
        "incomplete candidate dependencies",
    )
    require(
        set(review)
        == {
            "parent",
            "reviewer",
            "fidelity",
            "attack",
            "resolution",
            "dependencies",
            "gaps",
            "translation",
        }
        and review["parent"] == packet["sha256"],
        "wrong review binding",
    )
    for k in ("reviewer", "fidelity", "attack", "resolution", "translation"):
        text(review[k])
    require(
        norm(review["attack"]) != norm(review["resolution"]), "unanswered objection"
    )
    if strings(review["gaps"]):
        return advance(
            packet,
            dict(
                action="challenge",
                parent=packet["sha256"],
                argument=text("\n".join(review["gaps"])),
            ),
        )
    refs = review["dependencies"]
    needed = set(s["facts"]) | {
        f"assumption:{i}" for i, _ in enumerate(anchor.get("assumptions", []))
    }
    needed |= {f"reference:{i}" for i, _ in enumerate(anchor.get("references", []))}
    require(type(refs) == dict and set(refs) == needed, "account for every dependency")
    for note in refs.values():
        text(note)
    s.update(phase="ASSISTED_REVIEW", review=review)
    return seal(s)


def handoff(packet, anchor, review):
    s = unpack(packet)
    require(
        s["phase"] == "ASSISTED_REVIEW"
        and encode(s["problem"]) == encode(anchor)
        and encode(s["review"]) == encode(review),
        "original and external review required",
    )
    candidate = {**s, "phase": "CANDIDATE"}
    del candidate["review"]
    require(
        encode(assisted(seal(candidate), anchor, review)) == encode(packet),
        "reviewed proof changed",
    )
    return dict(
        schema="arithmos/formalization-brief-1",
        status="MANUAL_FORMALIZATION_PENDING",
        lock=s["lock"],
        problem=anchor,
        dependencies=s["facts"],
        candidate=s["candidate"],
        review=review,
        automatic_verification=False,
    )


if __name__ == "__main__":
    import sys

    def read(path):
        with open(path, encoding="utf8") as f:
            return json.load(f)

    if sys.argv[1] == "start":
        result = start(read(sys.argv[2]))
    elif sys.argv[1] == "context":
        result = context(read(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else "")
    elif sys.argv[1] in ("review", "handoff"):
        result = (assisted if sys.argv[1] == "review" else handoff)(
            *(read(path) for path in sys.argv[2:])
        )
    else:
        result = accept(read(sys.argv[1]), read(sys.argv[2]))
    print(encode(result))
