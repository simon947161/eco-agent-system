"""Noncausal pulse candidates. Never pass to confirmed-time reporting."""
from hashlib import sha256
from pathlib import Path
from statistics import mean
from struct import iter_unpack
import json
import sys
import wave


def predict(path):
    with wave.open(str(path)) as f:
        if f.getparams()[:3] != (2,2,44100):
            raise ValueError("format")
        n = f.getnframes()
        left = [x for x,_ in iter_unpack("<hh",f.readframes(n))]
    frames = [left[i:i+882] for i in range(0,n,882)]
    power = [sum(x*x for x in frame)/len(frame) for frame in frames]
    peak = max(power)
    spans = []
    for i,v in enumerate(power):
        if not peak or 100*v < peak:
            continue
        if spans and i-spans[-1][1] <= 4:
            spans[-1][1] = i+1
        else:
            spans.append([i,i+1])
    out = []
    for a,b in spans:
        block = frames[max(range(a,b),key=power.__getitem__)]
        z = sum((x<0)!=(y<0) for x,y in zip(block,block[1:]))/max(1,len(block)-1)
        end = min(n,882*b)
        if end-882*a >= 3528 and .01 <= z <= .25:
            out.append((a/50,end/44100))
    return n/44100,out


def match(ref, pred):
    edges = []
    for i,(a,b) in enumerate(ref):
        for j,(x,y) in enumerate(pred):
            iou = (min(b,y)-max(a,x))/(max(b,y)-min(a,x))
            if iou >= .5:
                edges.append((-iou,i,j))
    used, seen, matches = set(),set(),[]
    for neg,i,j in sorted(edges):
        if i not in used and j not in seen:
            used.add(i)
            seen.add(j)
            matches.append((-neg, abs(ref[i][0]-pred[j][0]),abs(ref[i][1]-pred[j][1])))
    return matches


def evaluate(folder):
    lines = Path(__file__).with_name("event-manifest.txt").read_text().splitlines()
    for line in lines:
        group,digest,name = line.split()
        if sha256((folder/name).read_bytes()).hexdigest()!=digest:
            raise ValueError(name)
    seconds = reference = predicted = 0
    hits = []
    counts = []
    for line in lines:
        group,_,name = line.split()
        if not name.endswith(".wav"):
            continue
        length, pred = predict(folder/name)
        ref = [tuple(map(float,row.split())) for row in
               (folder/(name+".txt")).read_text().splitlines()] if group=="dog" else []
        if not all(0 <= a < b <= length+.001 for a,b in ref):
            raise ValueError((name,length))
        if any(r[1]>s[0] for r,s in zip(ref,ref[1:])):
            raise ValueError("overlap")
        found = match(ref,pred)
        counts.append(dict(file=name,seconds=length,reference=len(ref),proposed=len(pred),tp=len(found)))
        seconds += length
        hits.extend(found)
        reference += sum(b-a for a,b in ref)
        predicted += sum(b-a for a,b in pred)
    tp = len(hits)
    nr = sum(r["reference"] for r in counts)
    np = sum(r["proposed"] for r in counts)
    return dict(files=counts,seconds=seconds,reference_events=nr,proposed=np,tp=tp,
                fp=np-tp,fn=nr-tp,precision=tp/np if np else None,recall=tp/nr if nr else None,
                f1=2*tp/(nr+np) if nr+np else None,false_per_valid_hour=(np-tp)*3600/seconds,
                mean_iou=mean(x[0] for x in hits) if hits else None,
                onset_mae_s=mean(x[1] for x in hits) if hits else None,
                offset_mae_s=mean(x[2] for x in hits) if hits else None,
                reference_seconds=reference,proposed_seconds=predicted,bias_s=predicted-reference)


if __name__ == "__main__":
    print(json.dumps(evaluate(Path(sys.argv[1])),indent=2))
