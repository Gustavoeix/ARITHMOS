"""Offline index of inspected Lean 4 source. Source facts do not prove user prose."""

BASE = "https://github.com/leanprover/lean4/blob/dc2533473114/src/lean/Init/Data/Nat/Lemmas.lean"


def references():
    return [
        dict(
            name="Nat." + name,
            url=BASE + "#L" + str(line),
            statement=statement,
            domain="Nat",
            version="v4.12.0",
            role="background only",
        )
        for name, line, statement in [
            ("mul_mod", 563, "a * b % n = (a % n) * (b % n) % n"),
            ("add_mod", 577, "(a + b) % n = ((a % n) + (b % n)) % n"),
        ]
    ]


def literature(query="", extra=()):
    """Deduplicate by versioned source location. Preserve conflicting annotations."""
    records = (
        references()
        + [
            dict(
                name="A Survey on Fixed Divisors",
                authors="Devendra Prasad, Krishnan Rajkumar, A. Satyanarayana Reddy",
                url="https://arxiv.org/abs/1709.08026v7",
                version="v7",
                location="Theorem 2.1, p. 3, after Hensel (1896), reference 64",
                pdf_sha256="24efab1337505c810721c7b9aefb2292e8305dc2075b6039588f5b833f030b59",
                statement="For a nonzero integer polynomial of degree d the gcd over Z equals the gcd on d+1 consecutive inputs.",
                role="known method for Q(k)=P(step*k). The same gcd holds over N since 0,...,d are included.",
                retrieved="2026-12-12",
            )
        ]
        + list(extra)
    )
    hits = {}
    for record in records:
        key = (record["url"], record["version"], record.get("location", ""))
        group = hits.setdefault(key, [])
        if record not in group:
            group.append(record)
    groups = [
        g
        for g in hits.values()
        if all(word in str(g).casefold() for word in query.casefold().split())
    ]
    return dict(
        matches=groups,
        conflict=any(len({r["statement"] for r in g}) > 1 for g in groups),
        status="STATUS_UNCERTAIN",
        providers="offline cache only",
    )
