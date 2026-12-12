"""Versioned execution policies. No synthetic success probabilities."""

from .mathcore import Formula

REGISTRY = {
    "AUTO": ("prefer audited theorem matches then exact computation", "local"),
    "SYNTHESIZE": ("derive a stronger fixed divisor or a closed form", "symbolic"),
    "FRONTIER": ("pilot before extending a difficult search", "local"),
    "EXPERIMENTAL": ("measure by enumeration", "local"),
    "ADVERSARIAL": ("seek the first failing case", "local"),
    "EXHAUSTIVE": (
        "cover the period or full finite domain, stopping on decisive evidence",
        "local",
    ),
}


def decision(p):
    mode = p.get("strategy", "AUTO")
    rationale, backend = REGISTRY[mode]
    f = p["statement"]["formula"]
    force = mode in ("EXPERIMENTAL", "ADVERSARIAL", "EXHAUSTIVE")
    options = []
    if f:
        a = Formula.model_validate(f)
        options.append(dict(route="residues", cases=a.period()))
        if not force and p["goal"] != "REFUTE":
            if p["triage"]["closed"]:
                options.append(dict(route="library", cases=0))
            if mode == "SYNTHESIZE" or p["goal"] == "DISCOVER":
                options.append(dict(route="Newton", cases=len(a.coeff)))
        if (
            mode == "SYNTHESIZE"
            and p["goal"] != "REFUTE"
            and len(a.coeff) <= a.period()
        ):
            options = [o for o in options if o["route"] != "library"]
    elif p["triage"]:
        options.append(
            dict(
                route=p["triage"]["method"],
                cases=p["triage"]["tractability"]["cases_to_close"],
            )
        )
    else:
        options.append(dict(route="manual", cases=None))
    options.sort(
        key=lambda o: (o["cases"] if o["cases"] is not None else 10001, o["route"])
    )
    return dict(
        version=1,
        preset=mode,
        rationale=rationale,
        backend=backend,
        ranking=options,
        chosen=options[0]["route"],
        force=force,
    )


def traces(l):
    data = {}
    for k in l.names():
        if k.startswith("@"):
            continue
        p = l.load(k)
        strategy = p.get("strategy", "AUTO")
        row = data.setdefault(
            strategy,
            dict(
                projects=0,
                cases=0,
                elapsed_ns=0,
                decisive=0,
                lean_projects=0,
                unresolved=0,
            ),
        )
        row["projects"] += 1
        row["cases"] += p["cursor"]
        row["elapsed_ns"] += sum(r["elapsed_ns"] for r in p["runs"])
        row["decisive"] += int(p["status"] != "UNRESOLVED")
        row["lean_projects"] += bool(p["receipts"])
        row["unresolved"] += int(p["status"] == "UNRESOLVED")
    return dict(
        version=1,
        registry=REGISTRY,
        measurements=data,
        adoption="manual review only",
        limitations="solver time only; mixed tasks cannot establish superiority",
    )
