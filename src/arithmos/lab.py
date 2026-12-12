"""A resumable laboratory. Only explicit local projects and generated polynomial tasks."""

import subprocess

from .context import prior
from .evolution import family, spawn
from .generalize import propose
from .ledger import advance
from .scheduler import pause, status
from .verify import verify


def laboratory(l, a, cap=10000):
    key = "@!lab-" + a.id
    if a.action == "create":
        if not 1 <= a.budget <= 10000 or not 0 <= a.generate <= 40 or len(a.id) > 48:
            raise ValueError("invalid lab size")
        generalize = getattr(a, "generalize", False)
        if generalize and any(
            a.id + "-law-" + tag in l.names() for tag in ("plus", "minus")
        ):
            raise ValueError("reserved law id in use")
        members = list(a.members or [])
        if (
            len(set(members)) != len(members)
            or len(members) > 40
            or not (members or a.generate)
        ):
            raise ValueError("invalid selection")
        if any(f"{a.id}-map-{i + 1}" in l.names() for i in range(a.generate)):
            raise ValueError("generated project name collision")
        for k in members:
            if k.startswith("@"):
                raise ValueError("projects only")
            p = l.load(k)
            if not p["triage"] or p["goal"] not in (
                "AUTO",
                "DISCOVER",
                "SOLVE",
                "REFUTE",
            ):
                raise ValueError("requires executable research goal")
        state = dict(
            queue=members,
            remaining=a.budget,
            state="READY",
            decisions=[],
            generated=0,
            maximum=a.generate,
            profile=a.profile,
            blocked=[],
            parent=None,
            generalize=generalize,
            proposed=False,
        )
        l.save(key, state, "create lab", True)
        return state
    state = l.load(key)
    if a.action == "status":
        return state | dict(worker=status(l.db, key))
    if state["state"] in ("STOPPED", "DONE", "EXHAUSTED"):
        raise ValueError("terminal laboratory")
    if a.action in ("pause", "stop"):
        pause(l.db, key)
        state["state"] = "PAUSED" if a.action == "pause" else "STOPPED"
    else:
        if a.action == "retry":
            if not state["blocked"]:
                raise ValueError("no blocked items")
            state["queue"].extend(state["blocked"])
            state["blocked"] = []
            state["state"] = "PAUSED"
            l.save(key, state, "retry blocked")
            return state
        if not state["queue"] and state["generated"] < state["maximum"]:
            i = state["generated"]
            k = f"{a.id}-map-{i + 1}"
            # Reverse the previous multiplier and vary the fixed point using the checked coefficients.
            parent = state["parent"]
            sign = -parent["sign"] if parent else -1
            shift = parent["next_shift"] if parent else 0
            t = family(3 + i, sign, shift)
            state["queue"].append(spawn(l, k, t, state["profile"], parent))
            state["generated"] += 1
        if not state["queue"]:
            raise ValueError("use lab retry to retry blocked projects")
        k = state["queue"].pop(0)
        job = l.load(k)
        used = 0
        evidence = prior(job)
        reason = None
        if evidence["expired"] or evidence["conflict"]:
            reason = "source review required"
        elif job["state"] == "STOPPED":
            reason = "project stopped"
        else:
            if job["state"] in ("READY", "PAUSED"):
                used = advance(job, min(cap, state["remaining"], 64))
                state["remaining"] -= used
            if job["state"] == "PAUSED":
                state["queue"].append(k)
            elif job["state"] == "DONE":
                try:
                    receipt = verify(job)
                    if not job["receipts"]:
                        job["receipts"].append(receipt)
                    if job["status"] == "AUXILIARY_IDENTITY":
                        cert = job["discovery"]
                        shift = 1 + sum(abs(term["c"]) for term in cert["terms"]) % 5
                        state["parent"] = dict(
                            project=k,
                            proof=receipt["proof_sha256"],
                            next_shift=shift,
                            sign=cert["sign"],
                        )
                except (ValueError, OSError, subprocess.SubprocessError) as exc:
                    reason = str(exc)[:512]
            l.save(k, job, "laboratory " + a.id)
        if reason:
            state["blocked"].append(k)
        state["decisions"].append(
            dict(
                project=k,
                pilot=used,
                result=job["status"],
                coverage=job["cursor"],
                blocked=reason,
                formal=bool(job["receipts"]) and reason is None,
                novelty="UNKNOWN",
            )
        )
        state["state"] = "PAUSED"
        if (
            state.get("generalize")
            and not state["proposed"]
            and not state["queue"]
            and state["generated"] == state["maximum"]
            and not state["blocked"]
        ):
            keys = list(
                dict.fromkeys(d["project"] for d in state["decisions"] if d["formal"])
            )
            state["laws"] = propose(l, a.id, state["profile"], keys)
            state["queue"].extend(state["laws"])
            state["proposed"] = True
        if not state["queue"] and state["generated"] == state["maximum"]:
            state["state"] = "BLOCKED" if state["blocked"] else "DONE"
        elif not state["remaining"]:
            state["state"] = "EXHAUSTED"
    l.save(key, state, "lab " + a.action)
    return state
