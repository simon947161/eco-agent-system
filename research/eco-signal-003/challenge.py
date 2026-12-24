"""Offline, pinned ESC-50 challenge. No audio output."""
import csv
import hashlib
import json
from math import sqrt, dist
from pathlib import Path
from statistics import mean, pstdev
from struct import unpack
import sys
import wave
import boundaries
from classify import metrics


def features(path):
    with wave.open(str(path)) as f:
        if f.getparams()[:4] != (1, 2, 44100, 220500):
            raise ValueError("unexpected PCM")
        frames = [unpack("<4410h", f.readframes(4410)) for _ in range(50)]
    energy = [sum(x*x for x in frame) for frame in frames]
    peak = max(energy)
    if not peak:
        return (0.,0.,0.,0.)
    frame = frames[energy.index(peak)]
    changes = sum((a < 0) != (b < 0) for a,b in zip(frame,frame[1:]))
    diff = sum((a-b)**2 for a,b in zip(frame,frame[1:]))
    return (sqrt(50*peak/sum(energy)), sum(e*16 >= peak for e in energy)/50,
            changes/4409, sqrt(diff*4410/(peak*4409)))


def fit(train):
    mu = list(map(mean,zip(*train.values())))
    sd = [pstdev(x) or 1 for x in zip(*train.values())]

    def scale(x):
        return [(a-b)/c for a,b,c in zip(x,mu,sd)]
    centers = []
    for label in [0,1]:
        samples = [scale(x) for (key,y),x in train.items() if y==label]
        centers.append(list(map(mean,zip(*samples))))

    def score(x):
        z = scale(x)
        return dist(z,centers[0])**2 - dist(z,centers[1])**2
    return score, dict(mu=mu,sd=sd,centers=centers)


def run(folder):
    manifest = Path(__file__).with_name("manifest.tsv").read_bytes().replace(b"\r\n",b"\n")
    if hashlib.sha256(manifest).hexdigest() != "fee72c5afb91baec5fb88240163c100360934b0b5167824993588570bc328c76":
        raise ValueError("manifest changed")
    rows = list(csv.DictReader(manifest.decode().splitlines(), delimiter="\t"))
    for field in ("src","credit","blob"):
        if len({r[field] for r in rows}) != len(rows):
            raise ValueError("group overlap")

    def load(split):
        result = {}
        for r in rows:
            if r["split"] != split:
                continue
            path = folder/r["file"]
            raw = path.read_bytes()
            if hashlib.sha1(b"blob 441044\0"+raw).hexdigest()!=r["blob"]:
                raise ValueError("unexpected audio")
            r["sha256"] = hashlib.sha256(raw).hexdigest()
            x = features(path)
            r["features"] = x
            result[r["src"],int(r["category"]=="dog")] = x
        return result

    score, model = fit(load("train"))
    cal = load("cal")
    grid = {t:metrics([(y,int(score(x)>=t)) for (_,y),x in cal.items()])["macro_F1"]
            for t in range(-6,7)}
    threshold = max(grid,key=lambda t:(grid[t],-abs(t),t))
    test = load("test")
    predictions = {}
    for (key,y),x in test.items():
        predictions[key] = dict(y=y, negative=0, rms=int(x[0]>=2.5),
                                centroid=int(score(x)>=threshold),score=score(x))
    results = {m:metrics([(p["y"],p[m]) for p in predictions.values()])
               for m in ("negative","rms","centroid")}
    return dict(model=model,calibration=grid,threshold=threshold,
                results=results,predictions=predictions,rows=rows)


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])),indent=2))
