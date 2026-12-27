"""Persistent Engine's R3 graph consumer, scoped to one reviewed flight."""
import json
import re
import time
import sys
from pathlib import Path
from render import decode
import r3state as r
from r3state import demand,SHA,ENC,LOCAL,transaction,log
import upgrade_r3
from station import serve

FILM=LOCAL/"Living_Earth_Tumut_Harbin_R3.mp4"
mono=time.monotonic


class Worker:
    def __init__(self):
        self.last=0
        self.activity=mono()
        self.label="preflight"
        self.frames={}
        self.start_gpu=None
        self.last_gpu=None
        self.gpu_count=0
        self.pulses=0
        self.worst=0

    def beat(self):
        r.bounded()
        demand(mono()-self.activity<65,"render client stalled")
        waiting=False
        while True:
            if mono()-self.last>4:
                r.limits.sample(self.label,r.guard)
                self.last=mono()
            state=r.status()
            demand(state['control']!="cancel","cancelled")
            if state["control"]!="pause":
                return
            if not waiting:
                with transaction() as c:
                    log(c,"WORKER_PAUSED",self.label)
                waiting=True
            r.bounded()
            time.sleep(.25)
            self.activity=mono()

    def start(self,key):
        self.label=key
        self.beat()
        r.begin(key)

    def frame(self,i):
        name=f"f{i:04}"
        self.start(name)
        return dict(kind="frame",i=i,start=r.PLACES[self.plan["start"]],end=r.PLACES[self.plan["end"]])

    def render(self,first,end,sweep=False):
        page=upgrade_r3.batch()
        done=False
        i=first
        ready=False

        def get(key):
            if not key:
                return page,"text/html; charset=utf-8"

        def post(key,raw):
            nonlocal i,done,ready
            self.activity=mono()
            self.beat()
            if not ready:
                demand(key=="ready","handshake")
                info=json.loads(raw)
                demand("NVIDIA" in info["device"] and "SwiftShader" not in info["device"] and info["pixel"],"hardware")
                ready=True
                if sweep:
                    self.label="sweep"
                    return dict(kind="sweep")
                if first==0:
                    r.finish("benchmark",SHA(raw))
                return self.frame(i)
            if sweep:
                demand(key=="pulse","sweep")
                data=json.loads(raw)
                vals=data["ids"]
                demand(data["count"]==self.gpu_count+len(vals) and len(set(vals))>=2 and
                       all(type(v) is int and 0<=v<2**32 for v in vals),"readback")
                now=mono()
                if self.start_gpu is None:
                    self.start_gpu=self.last_gpu=now
                gap=now-self.last_gpu
                demand(gap<15,"sweep gap")
                self.worst=max(self.worst,gap)
                self.gpu_count=data["count"]
                self.pulses+=1
                self.last_gpu=now
                with transaction() as c:
                    r.active(c)
                    log(c,"GPU_READBACK",json.dumps([self.gpu_count,SHA(raw)]))
                done=now-self.start_gpu>=r.GPU_DURATION
                if self.pulses%150==0:
                    print("GPU readbacks",self.gpu_count,round(now-self.start_gpu,1),flush=True)
                return dict(kind="stop" if done else "sweep")
            demand(i<end and key=="f"+str(i),"unexpected frame")
            name=f"f{i:04}"
            decode(raw,1080)
            path=LOCAL/(name+".png")
            r.base.save(path,raw)
            self.frames[name]=SHA(path.read_bytes())
            demand(self.frames[name]==SHA(raw),"read after write")
            r.finish(name,self.frames[name])
            i+=1
            if i%60==0:
                print("frame",i,flush=True)
            if i==end:
                done=True
                if end<240:
                    # Leave one actual outstanding request when the job closes.
                    return self.frame(i)
                return dict(kind="stop")
            return self.frame(i)

        self.activity=mono()
        serve(get,post,lambda:done,self.beat,"?h=1080&job=flight",r.GPU_DURATION+120 if sweep else 500)

    def media(self,replay):
        result=[]
        page=Path("replay.html" if replay else "encode-r3.html").read_bytes()
        def get(key):
            self.activity=mono()
            if key=="":
                return page,"text/html"
            if replay and key=="clip":
                return FILM.read_bytes(),"video/mp4"
            if not replay and re.fullmatch(r"f\d{4}\.png",key):
                raw=(LOCAL/key).read_bytes()
                demand(SHA(raw)==self.frames[key[:-4]],"input changed")
                return raw,"image/png"

        def post(key,raw):
            demand(key=="" and not result,"unexpected media")
            if replay:
                data=json.loads(raw)
                demand(data["sha"]==SHA(FILM.read_bytes()) and data["frames"]==240 and
                       data["seconds"]==10 and data["width"]==1920 and data["height"]==1080
                       and data["unique"]>150,"playback mismatch")
                result.append(data)
            else:
                demand(raw[4:8]==b"ftyp" and len(raw)>100000,"encode "+str(raw[:45]))
                r.base.save(FILM,raw)
                demand(SHA(FILM.read_bytes())==SHA(raw),"file")
                result.append(SHA(raw))
            return True

        self.activity=mono()
        serve(get,post,lambda:result,self.beat,timeout=160)
        return result[0]

    def flight(self,permit):
        self.plan=r.claim(permit)
        self.start("preflight")
        r.finish("preflight",SHA(ENC(r.ticket_body(self.plan))))
        self.start("scene")
        scene=upgrade_r3.build()
        r.finish("scene",scene)
        self.start("benchmark")
        start=mono()
        self.render(0,30)
        with transaction() as c:
            log(c,"RENDER_JOB_CLOSED","30 validated")
        time.sleep(1)
        for name,digest in self.frames.items():
            demand(SHA((LOCAL/(name+".png")).read_bytes())==digest,"recovery")
        r.retry("f0030")
        self.render(30,240)
        elapsed=mono()-start
        self.assemble(scene,elapsed)

    def resume(self,permit):
        with transaction() as db:
            r.active(db)
            m=db.execute("SELECT * FROM mission").fetchone()
            self.plan=json.loads(m["plan"])
            demand(self.plan==r.APPROVED and m["id"]==r.model(self.plan) and m["status"]=="INTERRUPTED"
                   and m["control"]=="" and permit==json.loads(m["event"]) and
                   permit["topic"]=="mission.r3.authorized" and permit["payload"]==r.ticket_body(self.plan),"stale grant")
            rows=db.execute("SELECT * FROM node ORDER BY rowid").fetchall()
            demand([tuple(x[:3]) for x in rows]==r.compile_plan(self.plan),"graph")
            done=[x for x in rows if x["status"]=="VALIDATED"]
            demand(done==rows[:len(done)] and 3<len(done)<=245,"not a validated prefix")
            active=rows[len(done)]
            demand(active["status"]=="RUNNING" and active["attempts"]==1,"not retryable")
            scene=upgrade_r3.build()
            demand(rows[1]["digest"]==scene,"source")
            self.frames={x["id"]:x["digest"] for x in done if x["id"].startswith("f")}
            start=db.execute("SELECT stamp FROM log WHERE status='CLAIMED'").fetchone()[0]
            halt=db.execute("SELECT stamp FROM log WHERE status='HALTED' ORDER BY seq DESC LIMIT 1").fetchone()[0]
        for name,digest in self.frames.items():
            data=(LOCAL/(name+".png")).read_bytes()
            demand(SHA(data)==digest,"frame changed")
            decode(data,1080)
        with transaction() as db:
            r.active(db)
            change=db.execute("UPDATE mission SET status='RUNNING',revision=revision+1 WHERE status='INTERRUPTED' AND control=''")
            demand(change.rowcount==1,"already recovered")
            log(db,"VERIFIED_PREFIX",str(len(self.frames)))
        print("Recovered validated prefix",len(self.frames),flush=True)
        r.retry(active["id"])
        self.activity=since=mono()
        if len(self.frames)<240:
            self.render(len(self.frames),240)
        elapsed=halt-start+mono()-since
        self.assemble(scene,elapsed,done)

    def assemble(self,scene,elapsed,done=()):
        known={x["id"]:x["digest"] for x in done}
        if "encode" in known:
            sha=SHA(FILM.read_bytes())
            demand(sha==known["encode"],"video changed")
        else:
            self.start("encode")
            sha=self.media(False)
            r.finish("encode",sha)
        self.start("decode")
        replay=self.media(True)
        r.finish("decode",SHA(ENC(replay)))
        self.start("receipt")
        s=r.status()
        demand(s["frames"]==240 and s["control"]=="","final state")
        receipt=dict(run=r.RUN,mission=s["mission"],revision=s["revision"]+1,
                     state="VALIDATED",sha256=sha,scene=scene,frames=240,seconds=10,fps=24,
                     size=[1920,1080],cost=0,playback=replay,render_seconds=elapsed)
        r.base.save(LOCAL/"receipt.json",ENC(receipt))
        r.finish("receipt",SHA(ENC(receipt)))
        with transaction() as c:
            r.active(c)
            demand(c.execute("SELECT count(*) FROM node WHERE status='VALIDATED'").fetchone()[0]==246,"graph")
            change=c.execute("""UPDATE mission SET receipt=?,status='VALIDATED',revision=revision+1
                       WHERE status='RUNNING' AND revision=? AND control=''""",(ENC(receipt).decode(),s["revision"]))
            demand(change.rowcount==1,"stale receipt")
            log(c,"VALIDATED",sha)
        print("validated",sha,round(elapsed,3),replay,flush=True)

    def sweep(self):
        self.render(0,0,True)
        result=dict(seconds=self.last_gpu-self.start_gpu,draws=self.gpu_count,batches=self.pulses,max_gap=self.worst)
        r.base.save(LOCAL/"gpu.json",ENC(result))
        print("GPU SWEEP",result,flush=True)


if __name__=="__main__":
    # Only the supervisor's live pipe supplies the exact event from the policy process.
    r.guard()
    worker=Worker()
    packet=json.loads(sys.stdin.readline())
    if sys.argv[1:]==["--recover"]:
        worker.resume(packet)
    else:
        worker.flight(packet)
    worker.sweep()
