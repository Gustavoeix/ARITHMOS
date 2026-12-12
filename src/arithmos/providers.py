"""Explicit, fixed-host metadata retrieval. No remote text is executed."""

import hashlib
import html
import json
import re
import time
from html.parser import HTMLParser
from urllib.request import HTTPRedirectHandler, Request, build_opener

from pydantic import BaseModel, ConfigDict, Field


class Citation(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    name: str = Field(min_length=1, max_length=600)
    url: str = Field(pattern=r"^https://[^\s]+$", max_length=1000)
    version: str = Field(min_length=1, max_length=100)
    location: str = Field(max_length=500)
    statement: str = Field(min_length=1, max_length=4000)
    authors: str = Field(default="", max_length=1000)
    role: str = Field(default="unverified metadata", max_length=300)


class FixedHost(HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise ValueError("redirect rejected")


class Metadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = {}

    def handle_starttag(self, tag, attrs):
        if tag == "meta":
            m = dict(attrs)
            self.tags.setdefault(m.get("name"), []).append(m.get("content", ""))


def endpoint(provider, key):
    pattern, base = {
        "arxiv": (r"\d{4}\.\d{4,5}(v\d{1,3})?", "https://arxiv.org/abs/"),
        "crossref": (
            r"10\.\d{4,9}/[a-zA-Z0-9._();-]{1,150}",
            "https://api.crossref.org/works/",
        ),
        "erdos": (
            r"[1-9]\d{0,4}",
            "https://raw.githubusercontent.com/google-deepmind/formal-conjectures/main/FormalConjectures/ErdosProblems/",
        ),
    }[provider]
    if not re.fullmatch(pattern, key) or ".." in key:
        raise ValueError("invalid identifier")
    return base + key + (".lean" if provider == "erdos" else "")


def parse(provider, key, data):
    url = endpoint(provider, key)
    version = hashlib.sha256(data).hexdigest()
    text = data.decode()
    if provider == "arxiv":
        m = Metadata()
        m.feed(text)
        title = m.tags["citation_title"][0]
        authors = ", ".join(m.tags.get("citation_author", []))
        label = "arXiv abstract page"
        excerpt = title
    elif provider == "crossref":
        m = json.loads(text)["message"]
        if m["DOI"].lower() != key.lower():
            raise ValueError("DOI mismatch")
        title = html.unescape(m["title"][0])
        authors = ", ".join(a.get("family", "") for a in m.get("author", []))
        label = "Crossref DOI metadata"
        excerpt = title
    else:
        match = re.search(r"(?m)^theorem erdos_" + key + r"\s*:", text)
        if not match:
            raise ValueError("primary declaration unavailable")
        excerpt = text[match.start() :].split(":= by")[0][:800]
        title = "Erdős " + key
        authors = "Formal Conjectures contributors"
        label = "line " + str(text[: match.start()].count("\n") + 1)
        category = re.findall(r"category research (\w+)", text[: match.start()])
        if category:
            label += " / listed " + category[-1] + " / external proof not checked"
    return Citation(
        url=url,
        name=title,
        version=version,
        location=label,
        statement=excerpt,
        authors=authors[:1000],
    ).model_dump()


def fetch(db, provider, key):
    url = endpoint(provider, key)
    db.execute(
        "CREATE TABLE IF NOT EXISTS source_cache(url TEXT PRIMARY KEY, provider TEXT, at REAL, data TEXT)"
    )
    from .modules.episteme.archive import migrate_cache, remember

    migrate_cache(db)
    now = time.time()
    prev = db.execute("SELECT at,data FROM source_cache WHERE url=?", (url,)).fetchone()
    if prev and 0 <= now - prev[0] < 86400:
        return json.loads(prev[1])
    db.execute(
        "CREATE TABLE IF NOT EXISTS requests(provider TEXT PRIMARY KEY, at REAL)"
    )
    latest = db.execute(
        "SELECT max(at) FROM requests WHERE provider=?", (provider,)
    ).fetchone()[0]
    if latest and now - latest < 3:
        raise ValueError("provider cooldown 3 seconds")
    db.execute("INSERT OR REPLACE INTO requests VALUES (?,?)", (provider, now))
    try:
        with build_opener(FixedHost).open(
            Request(url, headers={"User-Agent": "ARITHMOS/1.1 research metadata"}),
            timeout=8,
        ) as response:
            data = response.read(1500001)
        if len(data) > 1500000:
            raise ValueError("oversize")
        record = parse(provider, key, data)
    except (OSError, ValueError, KeyError, IndexError, TypeError) as exc:
        return dict(
            url=url,
            unavailable=type(exc).__name__,
            status="STATUS_UNCERTAIN",
            attempt=now,
        )
    record.update(retrieved=now, expires=now + 86400)
    remember(db, record)
    db.execute(
        "INSERT OR REPLACE INTO source_cache VALUES (?,?,?,?)",
        (url, provider, now, json.dumps(record)),
    )
    return record
