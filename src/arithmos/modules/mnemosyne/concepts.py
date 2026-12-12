"""Small bilingual mathematical vocabulary for offline project discovery."""

import re
import unicodedata

VOCABULARY = {
    "prime": "prime primes primality primo primos primalidade",
    "squares": "squares quadrados",
    "goldbach": "goldbach",
    "linear": "diophantine diofantina diofantinas diofantino diofantinos",
    "identity": "identity identities identidade identidades",
    "binomial_moment": "binomial binomiais",
    "power_sum": "powers potencias",
    "map": "invariant invariants invariante invariantes",
    "divisibility": "divisibility divides divisible divisivel divisibilidade divide congruence congruencia modular",
}
ALIASES = {term: key for key, words in VOCABULARY.items() for term in words.split()}


def concepts(text):
    normalized = (
        unicodedata.normalize("NFKD", text.casefold())
        .encode("ascii", "ignore")
        .decode()
    )
    return {ALIASES[t] for t in re.findall("[a-z]+", normalized) if t in ALIASES}


def describe(p):
    s = p["statement"]
    labels = concepts(s["original"])
    if s.get("formula"):
        labels.add("divisibility")
    if s.get("task"):
        kind = s["task"]["kind"]
        labels.add("linear" if kind in ("linear_family", "progression") else kind)
    return labels


def search(ledger, query, limit=5):
    from .index import refresh, snapshot

    if not 1 <= limit <= 20:
        raise ValueError("memory limit must be 1..20")
    terms = sorted(concepts(query))
    if not terms:
        raise ValueError("no recognized math concept")
    with snapshot(ledger.db):
        refresh(ledger)
        marks = ",".join("?" for _ in terms)
        rows = ledger.db.execute(
            f"""SELECT project FROM memory_keys_v1
            WHERE feature IN ({marks}) GROUP BY project HAVING COUNT(*)=?
            ORDER BY project LIMIT ?""",
            [*["concept:" + t for t in terms], len(terms), limit],
        )
        matches = []
        for (key,) in rows.fetchall():
            p = ledger.load(key)
            if set(terms) <= describe(p):
                matches.append(dict(project=key, lock=p["lock"], status=p["status"]))
        return dict(concepts=terms, matches=matches, scope="topic hints only")
