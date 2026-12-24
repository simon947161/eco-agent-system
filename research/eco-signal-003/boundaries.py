"""One reviewed observation window. No conversion of clip labels into events."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "eco-signal-002"))
from classify import dog


def verified(window, annotations):
    if window["status"] in ("unknown", "missing"):
        if annotations:
            raise ValueError("no valid observation")
        return {"status": window["status"], "days": None}
    if window["status"] != "observed" or "reviews" in window or "events" in window:
        raise ValueError("separate boundary ledger required")
    start, end = dog.utc(window["from"]), dog.utc(window["until"])
    entries, spans = [], []
    for row in annotations:
        if set(row) != {"id","record","onset","offset","evidence","verified"}:
            raise ValueError("boundary contract")
        if (row["record"] != window["record"] or row["verified"] is not True
                or not isinstance(row["evidence"], str) or not row["evidence"].strip()
                or row["evidence"] == window["record"]):
            raise ValueError("independent evidence required")
        a, b = dog.utc(row["onset"]), dog.utc(row["offset"])
        if not start <= a < b <= end or (a,b) == (start,end):
            raise ValueError("outside or whole window")
        if any(a < y and b > x for x,y in spans):
            raise ValueError("overlap requires adjudication")
        spans.append((a,b))
        entries.append(dict(id=row["id"], start=row["onset"], end=row["offset"], label="bark"))
    result = dog._aggregate({"source":"reviewed intervals", "from":window["from"],
                             "until":window["until"], "events":entries}, gap=5)
    result.update(window=window, ledger=annotations, status="reviewed intervals only")
    return result


if __name__ == "__main__":
    doc = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
    print(json.dumps(verified(doc["window"], doc["annotations"]), default=str, indent=2))
