"""Exclusive artifact creation and coverage validation."""

import os
import tempfile
from pathlib import Path


def store(path, data):
    dest = Path(path)
    with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as f:
        try:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            f.close()
            os.unlink(f.name)
            raise
    try:
        os.link(f.name, dest)
    finally:
        os.unlink(f.name)


def coverage(runs):
    ranges = []
    stop = 0
    gaps = []
    for r in sorted(runs, key=lambda x: x["start"]):
        a, b = r["start"], r["end"]
        if type(a) != int or type(b) != int or a < stop or a >= b:
            raise ValueError("overlapping or invalid range")
        if a > stop:
            gaps.append([stop, a])
        if ranges and ranges[-1][1] == a:
            ranges[-1][1] = b
        else:
            ranges.append([a, b])
        stop = b
    return dict(
        intervals=ranges,
        skipped=gaps,
        covered=sum(b - a for a, b in ranges),
        next_index=stop,
        convention="zero-based half-open",
    )
