"""One reviewed observation window. No conversion of clip labels into events."""
import json
from hashlib import sha256
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "eco-signal-002"))
from classify import dog


def digest(value):
    canonical = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return sha256(canonical.encode()).hexdigest()


def check_fixture(window, annotations):
    # No real reviewer authority configured. Never trust an input-supplied approval.
    approval = json.loads((ROOT / "eco-signal-004/fixture-approval.json").read_text())
    if digest(approval) != "0536e4aa2f0ce4e1499c8ffeec913c7983dd9850a84b81b2f9c6946f7be2e309":
        raise ValueError("untrusted fixture approval")
    if (digest(window) != approval["source_sha256"]
            or digest(annotations) != approval["annotation_sha256"]
            or [r["id"] for r in annotations] != approval["event_ids"]
            or (dog.utc(window["until"])-dog.utc(window["from"])).total_seconds() != approval["effort_s"]):
        raise ValueError("no trusted approval for this source and annotation version")
    return approval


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
    approval = check_fixture(window, annotations)
    result = dog._aggregate({"source":"SYNTHETIC_ONLY", "from":window["from"],
                             "until":window["until"], "events":entries}, gap=5)
    for day in result["days"]:
        day["interval_fragments"] = day["events"]
        day["events"] = sum(str(a.date()) == day["day"] for a,_ in spans)
        day["events_per_hour"] = None
        day["no_accepted_bark"] = None
    result.update(window=window, ledger=annotations, status="SYNTHETIC_ONLY",
                  official=False, approval=approval, unique_events=len(spans))
    return result


if __name__ == "__main__":
    doc = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
    if set(doc) != {"window", "annotations"}:
        raise ValueError("external approval fields forbidden")
    print(json.dumps(verified(doc["window"], doc["annotations"]), default=str, indent=2))
