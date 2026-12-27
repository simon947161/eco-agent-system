"""R3 single-run ledger. R2 seals and media are deliberately outside this namespace."""
from contextlib import contextmanager, closing
from datetime import datetime
import json
import os
from pathlib import Path
import shutil
import sqlite3
import time

import engine as base
import limits

RUN = "GPU01-283-24-R3-20261226T2330Z"
START = datetime.fromisoformat("2026-12-26T23:30:00Z").timestamp()
END = START + 22*3600 - 900
ROOT = Path(__file__).resolve().parent
LOCAL = ROOT/"local"
DB = LOCAL/"station.sqlite"
SEAL = LOCAL/"R3_SEALED.json"
STOP = LOCAL/"STOP"
ENC = base.encode
SHA = base.digest
UTC = base.utc
DURATION = 14400
GPU_DURATION = 1800


def demand(ok, reason):
    if not ok:
        raise ValueError(reason)


def bounded():
    if STOP.exists() or SEAL.exists() or (ROOT/"R3_SEALED.json").exists():
        raise InterruptedError("stopped or sealed")
    if not START <= time.time() < END:
        raise InterruptedError("outside grant")


def guard(temp=0):
    bounded()
    disk=shutil.disk_usage(ROOT)
    if not 0 <= temp < 75 or disk.free < disk.total*.2+3*2**30:
        raise InterruptedError("insufficient resources")


@contextmanager
def transaction(db=DB):
    with closing(sqlite3.connect(db,timeout=8,isolation_level=None)) as c:
        c.row_factory=sqlite3.Row
        c.execute("PRAGMA synchronous=FULL")
        c.execute("BEGIN IMMEDIATE")
        try:
            yield c
            c.commit()
        except BaseException:
            c.rollback()
            raise


def init(db=DB):
    with transaction(db) as c:
        c.execute("CREATE TABLE session(run TEXT PRIMARY KEY, started REAL, state TEXT, owner INTEGER)")
        c.execute("INSERT INTO session VALUES(?,?,?,?)",(RUN,time.time(),"ACTIVE",os.getpid()))
        c.execute("""CREATE TABLE mission(id TEXT PRIMARY KEY, run TEXT UNIQUE, plan TEXT,
                  status TEXT, event TEXT, receipt TEXT, control TEXT, revision INTEGER)""")
        c.execute("CREATE TABLE node(id TEXT PRIMARY KEY, parents TEXT, signature TEXT, status TEXT, digest TEXT, attempts INTEGER, updated REAL)")
        c.execute("CREATE TABLE log(seq INTEGER PRIMARY KEY, stamp REAL, status TEXT, detail TEXT)")
        c.execute("CREATE TABLE probe(n INTEGER PRIMARY KEY, stamp REAL, key TEXT, digest TEXT, db_bytes INTEGER, rss INTEGER)")


def active(c):
    demand(c.execute("SELECT state FROM session WHERE run=?",(RUN,)).fetchone()[0]=="ACTIVE","sealed ledger")


def log(c,status,detail=""):
    c.execute("INSERT INTO log(stamp,status,detail) VALUES(?,?,?)",(time.time(),status,detail))


def model(p):
    demand(isinstance(p,dict) and set(p)=={"run","start","end","fps","seconds","width","height","gpu","private","host","cost","scene","workflow"},"fields")
    demand(p["run"]==RUN and p["host"]=="local" and p["workflow"]=="earth" and p["scene"]=="Daylight-R3","scope")
    demand(p["private"] is False and p["gpu"] is True and type(p["cost"]) is int and p["cost"]==0,"privacy/cost/device")
    for key in ("fps","seconds","width","height"):
        demand(type(p[key]) is int,"integer")
    demand(p["fps"]==24 and (p["width"],p["height"]) in [(1280,720),(1920,1080)] and 1<=p["seconds"]<=20,"profile")
    demand(p["start"] in PLACES and p["end"] in PLACES and p["start"]!=p["end"],"route")
    return "M3-"+SHA(ENC(p))[:20]


PLACES={"Australia":(148.22,-35.30),"Harbin":(126.64,45.76),"Sanya":(109.51,18.25)}
APPROVED=dict(run=RUN,start="Australia",end="Harbin",fps=24,seconds=10,width=1920,height=1080,
              gpu=True,private=False,host="local",cost=0,scene="Daylight-R3",workflow="earth")


def compile_plan(p):
    mid=model(p)
    frames=[f"f{i:04}" for i in range(p["fps"]*p["seconds"])]
    rows=[("preflight",[]),("scene",["preflight"]),("benchmark",["scene"])]
    rows.extend((name,["benchmark"]) for name in frames)
    rows.extend([("encode",frames),("decode",["encode"]),("receipt",["decode"])])
    return [(name,json.dumps(deps),SHA(ENC([mid,name,deps]))) for name,deps in rows]


def submit(p,db=DB):
    mid=model(p)
    with transaction(db) as c:
        active(c)
        c.execute("INSERT INTO mission VALUES(?,?,?,?,?,?,?,?)",(mid,RUN,ENC(p).decode(),"REVIEW",None,None,"",0))
        log(c,"REVIEW",mid)
    return mid


def ticket_body(p):
    return dict(run=RUN,mission=model(p),plan=SHA(ENC(p)),graph=SHA(ENC(compile_plan(p))),
                expires=END,action="local.daylight.render.once",cost=0)


def grant(p,event,db=DB):
    demand(p==APPROVED and event["topic"]=="mission.r3.authorized" and event["payload"]==ticket_body(p),"unapproved")
    with transaction(db) as c:
        active(c)
        row=c.execute("SELECT * FROM mission").fetchone()
        demand(row and row["id"]==model(p) and row["status"]=="REVIEW" and json.loads(row["plan"])==p,"stale")
        c.execute("UPDATE mission SET status='QUEUED',event=?,revision=revision+1",(ENC(event).decode(),))
        c.executemany("INSERT INTO node VALUES(?,?,?,'QUEUED',NULL,0,0)",compile_plan(p))
        log(c,"KITTY_ACCEPTED",model(p))


def claim(permit,db=DB):
    with transaction(db) as c:
        active(c)
        row=c.execute("SELECT * FROM mission").fetchone()
        demand(row and row["status"]=="QUEUED","already consumed")
        p=json.loads(row["plan"])
        demand(permit.get("topic")=="mission.r3.authorized" and ENC(permit)==row["event"].encode(),"missing authorization event")
        demand(p==APPROVED and row["id"]==model(p) and json.loads(row["event"])["payload"]==ticket_body(p),"ticket")
        demand([tuple(x) for x in c.execute("SELECT id,parents,signature FROM node ORDER BY rowid")]==compile_plan(p),"graph")
        c.execute("UPDATE mission SET status='RUNNING',revision=revision+1")
        log(c,"CLAIMED",model(p))
        return p


def begin(name,db=DB):
    with transaction(db) as c:
        active(c)
        r=c.execute("SELECT * FROM node WHERE id=?",(name,)).fetchone()
        demand(c.execute("SELECT status FROM mission").fetchone()[0]=="RUNNING","not running")
        demand(r and r["status"] in ("QUEUED","RETRY") and r["attempts"]<2,"node state")
        for parent in json.loads(r["parents"]):
            demand(c.execute("SELECT status FROM node WHERE id=?",(parent,)).fetchone()[0]=="VALIDATED","dependency")
        c.execute("UPDATE node SET status='RUNNING',attempts=attempts+1,updated=? WHERE id=?",(time.time(),name))


def finish(name,digest,db=DB):
    demand(len(digest)==64 and len(bytes.fromhex(digest))==32,"hash")
    with transaction(db) as c:
        active(c)
        if name.startswith("f"):
            demand(not c.execute("SELECT 1 FROM node WHERE id LIKE 'f%' AND digest=?",(digest,)).fetchone(),"duplicate frame")
        change=c.execute("UPDATE node SET status='VALIDATED',digest=?,updated=? WHERE id=? AND status='RUNNING'",(digest,time.time(),name))
        demand(change.rowcount==1,"invalid transition")


def retry(name,db=DB):
    with transaction(db) as c:
        active(c)
        r=c.execute("UPDATE node SET status='RETRY' WHERE id=? AND status='RUNNING' AND attempts<2",(name,))
        demand(r.rowcount==1,"attempt limit")
        log(c,"RETRY",name)


def status(db=DB):
    with transaction(db) as c:
        r=c.execute("SELECT * FROM mission").fetchone()
        if not r:
            return dict(run=RUN,status="IDLE")
        done=c.execute("SELECT COUNT(*) FROM node WHERE id LIKE 'f%' AND status='VALIDATED'").fetchone()[0]
        return dict(run=RUN,mission=r["id"],status=r["status"],revision=r["revision"],control=r["control"],
                    frames=done,receipt=json.loads(r["receipt"]) if r["receipt"] else None)


def control(mid,command,db=DB):
    with transaction(db) as c:
        active(c)
        r=c.execute("SELECT * FROM mission WHERE id=?",(mid,)).fetchone()
        demand(r is not None,"mission")
        if command=="deny" and r["status"]=="REVIEW":
            c.execute("UPDATE mission SET status='DENIED',revision=revision+1")
        else:
            demand(r["status"]=="RUNNING" and command in {"pause","resume","cancel"} and r["control"]!="cancel","control")
            demand(command!="resume" or r["control"]=="pause","not paused")
            c.execute("UPDATE mission SET control=?,revision=revision+1",("" if command=="resume" else command,))
        log(c,"CONTROL",command)


def seal(reason,db=DB):
    with transaction(db) as c:
        active(c)
        c.execute("UPDATE session SET state='SEALED'")
        log(c,"SEALED",reason)
