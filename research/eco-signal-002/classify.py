"""Fixed clip smoke test and local, unconfirmed review windows."""
import hashlib
import json
from math import sqrt
from pathlib import Path
from struct import unpack
import sys
import wave
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "eco-signal-001"))
import dog


def classify(path):
    with wave.open(str(path)) as f:
        if (f.getnchannels(), f.getsampwidth(), f.getframerate(), f.getnframes()) != (1, 2, 44100, 220500):
            raise ValueError("expected 5 s mono PCM16 44100 Hz")
        energy = [sum(x*x for x in unpack("<4410h", f.readframes(4410))) for _ in range(50)]
    peak, total = max(energy), sum(energy)
    ratio = sqrt(peak*50/total) if total else 0
    return ratio, ratio >= 2.5


def review(key, positive, reviews):
    if any(edit.get("label", "unknown") not in ("candidate", "unknown", "other")
           for edit in reviews):
        raise ValueError("clip review cannot certify event boundaries")
    # Independent relative clock per file. Never concatenate clips.
    start, end = "1970-01-01T00:00:00Z", "1970-01-01T00:00:05Z"
    return {"source": "ESC10 clip-relative epoch, not recording UTC", "scope": "clip",
            "from": start, "until": end, "events": [
                dict(id=key, start=start, end=end, confidence=None,
                     label="candidate" if positive else "unknown")], "reviews": reviews}


def metrics(pairs):
    tp, fp, fn, tn = [pairs.count(x) for x in [(1,1), (0,1), (1,0), (0,0)]]
    return dict(TP=tp, FP=fp, FN=fn, TN=tn,
                precision=tp/(tp+fp) if tp+fp else None,
                recall=tp/(tp+fn) if tp+fn else None,
                macro_F1=(tp/(2*tp+fp+fn)+tn/(2*tn+fp+fn)
                          if tp+fn and tn+fp else None))


def run(folder, edits):
    rows = []
    for line in Path(__file__).with_name("manifest.tsv").read_text().splitlines():
        name, size, digest = line.split()
        key = Path(name).name
        path = folder/key
        data = path.read_bytes()
        if len(data) != int(size) or hashlib.sha1(b"blob "+size.encode()+b"\0"+data).hexdigest() != digest:
            raise ValueError("manifest mismatch")
        ratio, pred = classify(path)
        doc = review(key, pred, edits.get(key, []))
        rows.append(dict(file=key, sha256=hashlib.sha256(data).hexdigest(), ratio=round(ratio,5),
                         reference=int(key.endswith("-0.wav")), prediction=int(pred),
                         input=doc, review=dog.report(doc)))
    if set(edits)-{r["file"] for r in rows}:
        raise ValueError("unknown clip")
    return dict(seconds=len(rows)*5, baseline=metrics([(r["reference"],0) for r in rows]),
                rule=metrics([(r["reference"],r["prediction"]) for r in rows]), clips=rows)


if __name__ == "__main__":
    edits = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8-sig")) if len(sys.argv)>2 else {}
    print(json.dumps(run(Path(sys.argv[1]), edits), default=str, indent=2))
