"""Offline review of one declared continuous observation window."""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys


def utc(value):
    t = datetime.fromisoformat(value)
    if t.tzinfo is None:
        raise ValueError("offset required")
    return t.astimezone(timezone.utc)


def report(doc, gap=5):
    clip = doc.get("scope") == "clip" or doc["source"].startswith("ESC10 clip-relative")
    if clip or doc["source"] != "SYNTHETIC":
        if any(r.get("label") == "bark" for r in doc["events"] + doc.get("reviews", [])):
            raise ValueError("real timing requires the separate boundaries.py ledger")
        clip = True
    return _aggregate(doc, gap, clip)


def _aggregate(doc, gap, clip=False):
    lo, hi = utc(doc["from"]), utc(doc["until"])
    if not lo < hi <= lo + timedelta(days=31) or not 0 <= gap <= 86400:
        raise ValueError("window/gap")
    rows = {}
    spans = {}
    log = []
    for row in doc["events"]:
        key = row["id"]
        if not isinstance(key, str) or not key or rows.get(key, row) != row:
            raise ValueError("invalid or conflicting id")
        a, b = utc(row["start"]), utc(row["end"])
        if not lo <= a < b <= hi:
            raise ValueError("outside window")
        score = row.get("confidence")
        if score is not None and not 0 <= score <= 1:
            raise ValueError("confidence")
        rows[key] = dict(row)
        spans[key] = a, b
    for edit in doc.get("reviews", []):
        row = rows[edit["id"]]
        changes = {k: edit[k] for k in ("label", "context", "note") if k in edit}
        log.append(dict(id=edit["id"], before={k: row.get(k) for k in changes}, after=changes))
        row.update(changes)
    accepted = []
    for key, row in rows.items():
        row.setdefault("context", "unknown")
        row.setdefault("confidence", None)
        if row["label"] == "bark":
            accepted.append(spans[key])
        elif row["label"] not in ("other", "unknown", "candidate"):
            raise ValueError("label")
    days = []
    while lo < hi:
        stop = min(hi, lo.replace(hour=0, minute=0, second=0, microsecond=0)+timedelta(days=1))
        bouts, quiet = [], []
        cursor = lo
        seconds = count = 0
        for a, b in sorted(accepted):
            a, b = max(a, lo), min(b, stop)
            if b <= a:
                continue
            count += 1
            if a > cursor:
                quiet.append([cursor, a])
            seconds += max(0, (b-max(a, cursor)).total_seconds())
            if bouts and (a-cursor).total_seconds() <= gap:
                bouts[-1][1] = max(cursor, b)
            else:
                bouts.append([a, b])
            cursor = max(cursor, b)
        if cursor < stop:
            quiet.append([cursor, stop])
        days.append(dict(day=str(lo.date()), minutes=seconds/60, events=count,
                         events_per_hour=count*3600/(stop-lo).total_seconds(),
                         bout_count=len(bouts), bouts=bouts, no_accepted_bark=quiet))
        if clip:
            days[-1].update(minutes=None, events_per_hour=None, no_accepted_bark=None,
                            bouts=None, bout_count=None, timing="UNVERIFIED")
        lo = stop
    return dict(source=doc["source"], gap_seconds=gap, window=[doc["from"], doc["until"]],
                days=days, events=list(rows.values()), corrections=log,
                abstained=sum(r["label"] in ("candidate", "unknown") for r in rows.values()))


if __name__ == "__main__":
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
    print(json.dumps(report(data, float(sys.argv[2]) if len(sys.argv)>2 else 5),
                     default=datetime.isoformat, indent=2))
