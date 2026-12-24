"""Offline, noncausal recording gate followed by event localization."""
from array import array
from collections import defaultdict
import hashlib
import json
from math import dist, log, sqrt
from pathlib import Path
import random
from statistics import mean
import sys
import wave
import zlib
from acquire import selection

OLD = Path(__file__).resolve().parent.parent / "eco-signal-003"
sys.path.insert(0,str(OLD))
from timing import match
from challenge import fit, metrics


def zcr(x):
    return sum((a<0)!=(b<0) for a,b in zip(x,x[1:]))/max(1,len(x)-1)


def powers(x, width):
    return [sum(v*v for v in x[i:i+width])/min(width,len(x)-i)
            for i in range(0,len(x),width)]


def features(x, width, power, legacy):
    peak = max(power)
    if peak == 0:
        return [0.]*(4 if legacy else 7)
    i = power.index(peak)*width
    frame = x[i:i+width]
    ratio = sqrt(peak/mean(power))
    active = sum(v*16>=peak for v in power)/len(power)

    def delta(k):
        return sum((a-b)**2 for a,b in zip(frame,frame[k:]))/max(1,len(frame)-k)/peak

    if legacy:
        return [ratio,active,zcr(frame),sqrt(delta(1))]
    return [log(ratio),active,zcr(frame)]+[log(delta(k)+1e-12) for k in (1,4,16,64)]


def locate(x, power, width, rate):
    peak = max(power)
    spans = []
    for i,v in enumerate(power):
        if not peak or 100*v < peak:
            continue
        if spans and i-spans[-1][1]<=4:
            spans[-1][1] = i+1
        else:
            spans.append([i,i+1])
    out = []
    for a,b in spans:
        i = max(range(a,b),key=power.__getitem__)*width
        end = min(len(x),b*width)
        if end-a*width >= 4*width and .01<=zcr(x[i:i+width])<=.25:
            out.append((a*width/rate,end/rate))
    return out


def decode(path):
    with wave.open(str(path)) as f:
        channels,depth,rate,n = f.getparams()[:4]
        if channels not in (1,2) or depth not in (2,3,4) or rate%50:
            raise ValueError((path.name,channels,depth,rate))
        buf = f.readframes(n)
    if depth == 3:
        x = array("i",(int.from_bytes(buf[i:i+3],"little",signed=True)
                       for i in range(0,len(buf),depth*channels)))
    else:
        x = array("h" if depth==2 else "i",buf)[::channels]
        if sys.byteorder!="little":
            x.byteswap()
    if len(x)!=n or not n:
        raise ValueError("truncated")
    return x,rate


def load(folder, split, rows):
    out = []
    for name,kind,part,group,*_ in rows:
        if part!=split or not name.endswith(".wav"):
            continue
        path = folder/Path(name).name
        digests = []
        for p in (path,folder/(path.name+".txt")):
            rec = next(r for r in rows if Path(r[0]).name==p.name)
            data = p.read_bytes()
            if len(data)!=int(rec[6]) or zlib.crc32(data)!=int(rec[7]):
                raise ValueError("manifest mismatch")
            digests.append(hashlib.sha256(data).hexdigest())
        x,rate = decode(path)
        seconds = len(x)/rate
        width = rate//50
        power = powers(x,width)
        pred = locate(x,power,width,rate)
        old = features(x,width*5,powers(x,width*5),True)
        new = features(x,width,power,False)
        ref = [tuple(map(float,line.split())) for line in data.decode().splitlines()
               if line.strip()] if kind=="dog" else []
        if bool(ref)!=(kind=="dog") or not all(0<=a<b<=seconds+.001 for a,b in ref):
            raise ValueError(("check independent labels",path.name,seconds))
        if any(a[1]>b[0] for a,b in zip(ref,ref[1:])):
            raise ValueError(("overlapping labels",path.name))
        hits = match(ref,pred)
        out.append(dict(file=path.name,kind=kind,group=group,sha256=digests,seconds=seconds,
                        rate=rate,ref=len(ref),proposed=len(pred),tp=len(hits),
                        iou=sum(h[0] for h in hits),onset=sum(h[1] for h in hits),
                        offset=sum(h[2] for h in hits),ref_s=sum(b-a for a,b in ref),
                        proposed_s=sum(b-a for a,b in pred),old=old,new=new))
    return out


def divide(a,b):
    return a/b if b else None


def summary(rows,method):
    # Unknown gates keep their full reference exposure and count as no emission.
    kept = [r for r in rows if r["gates"][method]==1]
    seconds = sum(r["seconds"] for r in rows)
    tp = sum(r["tp"] for r in kept)
    n = sum(r["ref"] for r in rows)
    p = sum(r["proposed"] for r in kept)
    pairs = [(int(bool(r["ref"])),int(r["gates"][method]==1)) for r in rows]
    emitted = [(int(bool(r["ref"])),int(r["gates"][method]==1 and r["proposed"]>0)) for r in rows]
    unknown = [r for r in rows if r["gates"][method] is None]
    return dict(files=len(rows),seconds=seconds,abstentions=len(unknown),
                coverage=1-len(unknown)/len(rows),exposure_coverage=1-sum(r["seconds"] for r in unknown)/seconds,
                gate=metrics(pairs),file_with_event=metrics(emitted),
                tp=tp,fp=p-tp,fn=n-tp,precision=divide(tp,p),recall=divide(tp,n),
                event_f1=divide(2*tp,n+p),fp_hour=(p-tp)*3600/seconds,
                mean_iou=divide(sum(r["iou"] for r in kept),tp),
                onset_mae=divide(sum(r["onset"] for r in kept),tp),
                offset_mae=divide(sum(r["offset"] for r in kept),tp),
                duration_bias_s=sum(r["proposed_s"] for r in kept)-sum(r["ref_s"] for r in rows))


def bootstrap(rows,method):
    groups = defaultdict(list)
    for r in rows:
        groups[r["group"]].append(r)
    blocks = list(groups.values())
    rng = random.Random(274)
    rates = []
    for _ in range(2000):
        sample = [r for g in rng.choices(blocks,k=len(blocks)) for r in g]
        false = sum(r["proposed"]-r["tp"] for r in sample if r["gates"][method]==1)
        rates.append(false*3600/sum(r["seconds"] for r in sample))
    rates.sort()
    return [rates[49],rates[1949]]


def run(folder):
    rows = selection()
    groups = {}
    for name,_,split,g,*_ in rows:
        if groups.setdefault(g,split)!=split:
            raise ValueError("group overlap")
    train = load(folder,"train",rows)
    score,model = fit({(r["file"],int(bool(r["ref"]))):r["new"] for r in train})
    cal = load(folder,"cal",rows)
    grid = {}
    for t in range(-6,7):
        for r in cal:
            r["gates"] = {"new":int(score(r["new"])>=t)}
        q = summary(cal,"new")
        grid[t] = (q["event_f1"],q["gate"]["macro_F1"])
    threshold = max(grid,key=lambda t:(grid[t],-abs(t),t))
    previous = json.loads((OLD/"results.json").read_text())["model"]
    test = load(folder,"test",rows)
    for r in cal+test:
        z = [(a-b)/s for a,b,s in zip(r["old"],previous["mu"],previous["sd"])]
        d0,d1 = [dist(z,v) for v in previous["centers"]]
        value = score(r["new"])
        r["score"] = value
        r["gates"] = dict(all=1,rms=int(r["old"][0]>=2.5),prior=int(d0>=d1),
                          new=int(value>=threshold),
                          selective=None if abs(value-threshold)<=.5 else int(value>=threshold))
    if len(set(r["sha256"][0] for r in train+cal+test)) != len(train+cal+test):
        raise ValueError("duplicate source")
    results = {}
    for label,subset in [("test",test),("negative",[r for r in test if not r["ref"]])]:
        results[label] = {m: dict(summary(subset,m),rate_interval=bootstrap(subset,m))
                          for m in test[0]["gates"]}
    return dict(model=model,calibration=grid,threshold=threshold,results=results,
                train=train,cal=cal,test=test)


if __name__=="__main__":
    print(json.dumps(run(Path(sys.argv[1])),indent=2))
