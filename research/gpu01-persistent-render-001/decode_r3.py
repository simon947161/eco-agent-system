"""Read-only MP4 inspection and unpaced per-sample decode of the fixed R3 movie."""
import json
from pathlib import Path
from struct import unpack
import time
import r3state as r
from r3worker import FILM
from station import serve


def boxes(data):
    pos=0
    d={}
    while pos<len(data):
        size,kind=unpack(">I4s",data[pos:pos+8])
        r.demand(8<=size<=len(data)-pos and kind not in d,"container")
        d[kind]=data[pos+8:pos+size]
        pos+=size
    return d


def ints(data):
    return unpack(">"+"I"*(len(data)//4),data)


def profile(raw):
    top=boxes(raw)
    r.demand(list(top)==[b"ftyp",b"mdat",b"moov"],"unexpected container layout")
    track=boxes(boxes(top[b"moov"])[b"trak"])
    media=boxes(track[b"mdia"])
    r.demand(ints(media[b"mdhd"][12:20])==(24,240),"timing")
    table=boxes(boxes(media[b"minf"])[b"stbl"])
    r.demand(ints(table[b"stts"])==(0,1,240,1) and ints(table[b"stsc"])==(0,1,1,240,1),"timing table")
    offset=len(top[b"ftyp"])+16
    r.demand(ints(table[b"stco"])==(0,1,offset),"offset")
    head=boxes(table[b"stsd"][8:])[b"avc1"]
    r.demand(unpack(">HH",head[24:28])==(1920,1080),"dimensions")
    config=boxes(head[78:])[b"avcC"]
    version,count,*keys=ints(table[b"stss"])
    r.demand(version==0 and count==len(keys) and keys[0]==1 and max(keys)<=240,"sync table")
    flags,fixed,total,*sizes=ints(table[b"stsz"])
    r.demand(flags==fixed==0 and total==len(sizes)==240 and min(sizes)>0 and sum(sizes)==len(top[b"mdat"]),"samples")
    return dict(config=list(config),sizes=sizes,keys=keys,offset=offset,sha=r.SHA(raw))


def inspect():
    raw=FILM.read_bytes()
    profile_data=profile(raw)
    rec=json.loads((r.LOCAL/"receipt.json").read_bytes())
    r.demand(profile_data["sha"]==rec["sha256"],"receipt")
    page=(r.ROOT/"sample-check.html").read_bytes().replace(b"/*CONFIG*/",r.ENC(profile_data))
    result=[]
    def get(key):
        if not key:
            return page,"text/html"
        if key=="film":
            return raw,"video/mp4"
    def post(key,b):
        item=json.loads(b)
        r.demand(key=="verify" and item["sha"]==rec["sha256"] and item["decoded"]==240 and
                 item["dimensions"]==240 and item["timestamps"]==240 and item["distinct"]>=235,"decode")
        result.append(item)
        return True
    serve(get,post,lambda:result,lambda:None,timeout=60)
    print(json.dumps(result[0]))
    return result[0]


if __name__=="__main__":
    inspect()
