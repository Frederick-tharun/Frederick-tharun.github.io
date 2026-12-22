"""Reconcile synthetic tool logs with the controlled schedule."""

import csv
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parent


def audit(edges):
    outputs = defaultdict(set)
    refs = defaultdict(set)
    issues = []
    for e in edges:
        refs[e["ref"]].add((e["a"], e["r"], e["b"]))
        outputs[e["a"], e["r"]].add(e["b"])
    for ref, n in Counter(e["ref"] for e in edges).items():
        if n > 1:
            issues.append(f"Repeated reference {ref}")
    for ref, claims in refs.items():
        if len(claims) > 1:
            issues.append(f"Conflicting reference {ref}")
    for e in edges:
        needed = {
            "feeds": "serves",
            "serves": "schedules",
            "schedules": "produces",
        }.get(e["r"])
        if needed and not outputs[e["b"], needed]:
            issues.append(f"{e['b']} lacks {needed}")
    for (a, r), bs in outputs.items():
        if r == "produces" and len(bs) > 1:
            issues.append(f"Conflicting products for {a}")
    return sorted(set(issues))


def instant(s):
    t = datetime.fromisoformat(s)
    if t.utcoffset() is None:
        raise ValueError("UTC offset required")
    return t


def snapshot(edges):
    with (ROOT / "data/events.csv").open() as f:
        rows = list(csv.DictReader(f))
    ids = Counter(r["id"] for r in rows)
    out = defaultdict(set)
    for e in edges:
        out[e["a"], e["r"]].add(e["b"])
    events = []
    issues = audit(edges)
    seen = set()
    for row in rows:
        key = row["id"]
        tool = " ".join(row["tool"].upper().split())
        lot = "Lot " + row["lot"].strip().upper()
        try:
            if ids[key] > 1:
                raise ValueError("ambiguous event ID")
            if not row["lot"].strip():
                raise ValueError("missing lot")
            start, end = map(instant, [row["start"], row["end"]])
            if start >= end:
                raise ValueError("invalid interval")
            if (tool, lot, start, end) in seen:
                raise ValueError("duplicate event")
            sensors = sorted(
                {
                    s
                    for (s, r), tools in list(out.items())
                    if r == "feeds"
                    for t in tools
                    if t.upper() == tool
                    and any(lot in out[line, "schedules"] for line in out[t, "serves"])
                }
            )
            if not sensors:
                raise ValueError("tool and lot disagree with schedule")
            seen.add((tool, lot, start, end))
            events.append(
                dict(
                    row,
                    tool=tool,
                    lot=lot,
                    sensors=sensors,
                    start=start.astimezone(timezone.utc).isoformat(),
                    end=end.astimezone(timezone.utc).isoformat(),
                )
            )
        except ValueError as exc:
            issues.append(f"{key} · {exc}")
    return dict(events=events, issues=issues)


def overlap(events, sensor, start, end):
    a, b = map(instant, [start, end])
    if a >= b:
        raise ValueError("Choose an increasing interval")
    return [
        e
        for e in events
        if sensor in e["sensors"] and instant(e["start"]) < b and instant(e["end"]) > a
    ]


def pdf_review(path, edges):
    """Review candidates from trusted text PDFs, never auto-merge."""
    from pypdf import PdfReader

    from graph import extract

    known = {e["ref"]: e for e in edges}
    for page_no, page in enumerate(PdfReader(path).pages, 1):
        for line in page.extract_text().splitlines() or [""]:
            try:
                e = extract(line)
                status = (
                    "new"
                    if e["ref"] not in known
                    else "match"
                    if e == known[e["ref"]]
                    else "conflict"
                )
            except ValueError:
                status = "unparsed"
            yield dict(page=page_no, line=line, status=status)


if __name__ == "__main__":
    import json
    import sys

    from graph import edges

    print(
        json.dumps(
            list(pdf_review(sys.argv[1], edges))
            if len(sys.argv) > 1
            else snapshot(edges),
            indent=2,
        )
    )
