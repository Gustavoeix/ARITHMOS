"""Explicit literature intake and evidence-based triage. No automatic novelty claims."""

import re, time, sqlite3, json
from datetime import date
from collections import Counter
from html.parser import HTMLParser
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, build_opener
from .hermes import digest, require, text, strings

SOURCES = {
    "arxiv": {"arxiv.org", "export.arxiv.org"},
    "jis": {"cs.uwaterloo.ca", "www.cs.uwaterloo.ca"},
    "oeis": {"oeis.org"},
    "erdos": {"www.erdosproblems.com", "erdosproblems.com"},
    "crossref": {"api.crossref.org"},
}
SIGNALS = {
    "recurrence",
    "identity",
    "universal",
    "finite",
    "parametric",
    "theorem",
    "sparse-literature",
}


class Extract(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = False

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip = True

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip = False

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data.strip())


def search_urls(query):
    query = text(query, 160)
    return [
        {
            "source": "arxiv",
            "url": "https://export.arxiv.org/api/query?"
            + urlencode(dict(search_query="all:" + query, max_results=5)),
        },
        {
            "source": "crossref",
            "url": "https://api.crossref.org/works?"
            + urlencode({"query.bibliographic": query, "rows": 5}),
        },
        {
            "source": "oeis",
            "url": "https://oeis.org/search?" + urlencode(dict(q=query, fmt="json")),
        },
    ]


def retrieve(db, source, url):
    from .providers import FixedHost

    parsed = urlsplit(url)
    require(
        parsed.scheme == "https"
        and parsed.netloc in SOURCES[source]
        and len(url) <= 1024,
        "unsupported remote origin",
    )
    now = time.time()
    prev = db.execute(
        "select body from scans where url=? and at>?", (url, now - 86400)
    ).fetchone()
    if prev:
        return prev[0]
    require(
        not db.execute(
            "select 1 from scans where source=? and at>?", (source, now - 3)
        ).fetchone(),
        "source cooldown",
    )
    with build_opener(FixedHost).open(
        Request(url, headers={"User-Agent": "ARITHMOS/2.0 literature metadata"}),
        timeout=8,
    ) as stream:
        data = stream.read(1000001)
    require(
        len(data) <= 1000000 and not data.startswith(b"%PDF"),
        "supply an excerpt for PDF or large sources",
    )
    body = data.decode("utf-8")
    db.execute("insert or replace into scans values(?,?,?,?)", (url, source, now, body))
    db.commit()
    return body


def scan(requests, cache="heuresis.sqlite"):
    require(isinstance(requests, list) and 0 < len(requests) <= 10, "1..10 entries")
    out = []
    db = sqlite3.connect(cache)
    try:
        db.execute(
            "create table if not exists scans(url text primary key, source text, at real, body text)"
        )
        seen = set()
        for item in requests:
            for entry in search_urls(item["query"]) if "query" in item else [item]:
                source, url = entry["source"], text(entry["url"], 1024)
                require(url.startswith("https://"), "expected https reference")
                if url in seen:
                    continue
                seen.add(url)
                try:
                    supplied = "excerpt" in entry
                    body = (
                        text(entry["excerpt"], 100000)
                        if supplied
                        else retrieve(db, source, url)
                    )
                    parser = Extract()
                    parser.feed(body)
                    content = " ".join(" ".join(parser.parts).split())
                    hits = list(
                        re.finditer(
                            r"\b(conjectur\w*|open problem|unsolved|question \d+|disprov\w*|erratum|counterexample|correction)\b",
                            content,
                            re.I,
                        )
                    )
                    excerpts = [
                        content[max(0, h.start() - 80) : h.end() + 320]
                        for h in hits[:6]
                    ]
                    out.append(
                        dict(
                            source=source,
                            url=url,
                            origin="supplied" if supplied else "retrieved",
                            snapshot=digest(body),
                            status="UNCERTAIN",
                            leads=excerpts,
                        )
                    )
                except (ValueError, OSError, KeyError) as exc:
                    out.append(
                        dict(
                            source=source,
                            url=url,
                            status="UNAVAILABLE",
                            reason=str(exc)[:150],
                        )
                    )
    finally:
        db.close()
    return out


def rank(items, limit=3, today=None):
    today = today or date.today()
    require(
        type(items) == list and len(items) <= 500 and 1 <= limit <= 20, "invalid batch"
    )
    families = Counter()
    candidates = {}
    for item in items:
        original = text(item["original"], 12000)
        key = digest(" ".join(original.split()))
        paper = text(item["paper"], 1000)
        plan = item.get("plan", {})
        signals = set(strings(item.get("signals", [])))
        require(signals <= SIGNALS, "unrecognized signals")
        useful = all(
            isinstance(plan.get(k), str) and len(plan[k].strip()) >= 8
            for k in ("method", "obstacle", "test")
        )
        checks = {}
        for ev in item.get("evidence", []):
            kind = ev["kind"]
            require(
                kind
                in ("primary", "solutions", "equivalence", "corrections", "related"),
                "unknown review category",
            )
            require(text(ev["url"], 1000).startswith("https://"), "source needed")
            text(ev["finding"])
            age = (today - date.fromisoformat(ev["date"])).days
            require(
                age >= 0
                and ev["verdict"] in ("open", "clear", "conflict", "solved", "unknown"),
                "invalid evidence",
            )
            checks.setdefault(kind, []).append((ev["verdict"], age, ev["url"]))
        conflict = any(
            v in ("conflict", "solved") for rows in checks.values() for v, _, _ in rows
        )
        needed = [
            k
            for k in ("primary", "solutions", "equivalence", "corrections", "related")
            if not any(
                v == ("open" if k == "primary" else "clear") and d <= 90
                for v, d, _ in checks.get(k, [])
            )
        ]
        if len({u for rows in checks.values() for _, d, u in rows if d <= 90}) < 2:
            needed.append("independent reference")
        if any(v == "unknown" for rows in checks.values() for v, _, _ in rows):
            needed.append("unresolved evidence")
        status = "EXCLUDED" if conflict else "UNCERTAIN" if needed else "REPORTED_OPEN"
        if key in candidates:
            old = candidates[key]
            old["status"] = (
                "EXCLUDED" if "EXCLUDED" in (old["status"], status) else "UNCERTAIN"
            )
            old["missing"].append("reconcile duplicate sources")
            continue
        candidates[key] = dict(
            id=key,
            original=original,
            paper=paper,
            status=status,
            missing=needed,
            signals=sorted(signals),
            plan=plan,
            concrete=useful,
            source_records=item.get("evidence", []),
        )
    for c in candidates.values():
        if c["concrete"] and c["status"] != "EXCLUDED":
            families[c["paper"]] += 1
    for c in candidates.values():
        c["siblings"] = max(0, families[c["paper"]] - 1)
        c["priority_points"] = (
            min(4, len(c["signals"])) + 4 * int(c["concrete"]) + min(2, c["siblings"])
        )
    ordered = sorted(
        candidates.values(),
        key=lambda c: (
            c["status"] == "EXCLUDED",
            not c["concrete"],
            -c["priority_points"],
            c["id"],
        ),
    )
    shortlist = [c for c in ordered if c["concrete"] and c["status"] != "EXCLUDED"][
        :limit
    ]
    return dict(
        as_of=today.isoformat(),
        candidates=ordered,
        verify=[c["id"] for c in shortlist if c["missing"]],
        deepen=[c["id"] for c in shortlist if not c["missing"]],
        scope="heuristic ranking from supplied reviews, not probabilities or independent confirmation",
    )
