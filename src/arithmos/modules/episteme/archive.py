"""Append-only metadata observations. Older single-entry caches migrate on use."""

import json
import time
from arithmos.providers import endpoint


def remember(db, record):
    db.execute(
        "INSERT OR IGNORE INTO source_observations(url,at,version,data) VALUES(?,?,?,?)",
        (
            record["url"],
            record["retrieved"],
            record["version"],
            json.dumps(record, sort_keys=True),
        ),
    )


def migrate_cache(db):
    db.execute("""CREATE TABLE IF NOT EXISTS source_observations(
        url TEXT NOT NULL, at REAL NOT NULL, version TEXT NOT NULL,
        data TEXT NOT NULL, PRIMARY KEY(url,at,version))""")
    if db.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='source_cache'"
    ).fetchone():
        for (data,) in db.execute("""SELECT data FROM source_cache c WHERE NOT EXISTS
             (SELECT 1 FROM source_observations o WHERE o.url=c.url AND o.at=c.at)"""):
            remember(db, json.loads(data))


def history(db, provider, key):
    url = endpoint(provider, key)
    migrate_cache(db)
    records = [
        json.loads(r[0])
        for r in db.execute(
            "SELECT data FROM source_observations WHERE url=? ORDER BY at DESC,version",
            (url,),
        )
    ]
    now = time.time()
    changes = []
    for newer, older in zip(records, records[1:]):
        fields = [
            k
            for k in ("name", "authors", "statement", "location")
            if newer[k] != older[k]
        ]
        if fields:
            changes.append(
                dict(previous=older["version"], current=newer["version"], fields=fields)
            )
    return dict(
        url=url,
        observations=records,
        changes=changes,
        review_required=bool(changes),
        freshness="missing"
        if not records
        else "fresh"
        if records[0]["retrieved"] <= now < records[0]["expires"]
        else "stale",
    )
