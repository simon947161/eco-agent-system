"""One persistent SQLite ledger, real 10 s intervals. Never substitutes a test clock."""
import ctypes as c
import json
import time

import r3state as r
from render import decode
from r3worker import FILM


def rss():
    a=(c.c_size_t*12)()
    if not c.windll.psapi.GetProcessMemoryInfo(c.c_void_p(-1),a,c.sizeof(a)):
        raise OSError("working set")
    return a[2]


class Monitor:
    def __init__(self):
        self.start=self.last=self.target=time.monotonic()
        self.worst=0
        with r.transaction() as db:
            self.first=db.execute("SELECT count(*) FROM probe").fetchone()[0]
        self.n=self.first
        self.done=False
        self.path=r.LOCAL/"stability.json"
        self.data=dict(run=r.RUN,started=r.UTC(),offset=self.first,state="RUNNING")

    def tick(self):
        r.bounded()
        if time.monotonic()<self.target:
            return
        r.limits.sample("heartbeat",r.guard)
        with r.transaction() as db:
            r.active(db)
            n=db.execute("SELECT count(*) FROM probe").fetchone()[0]
            r.demand(n==self.n,"lost checkpoint")
            if n%6==0:
                r.demand(db.execute("PRAGMA integrity_check").fetchone()[0]=="ok","db")
            frames=db.execute("SELECT id,digest FROM node WHERE status='VALIDATED' AND id LIKE 'f%' ORDER BY id").fetchall()
            film=db.execute("SELECT digest FROM node WHERE id='encode' AND status='VALIDATED'").fetchone()
        if film and n%10==0:
            name,digest="clip",film[0]
            r.demand(r.SHA(FILM.read_bytes())==digest,"clip changed")
        elif frames:
            name,digest=frames[(n*17+n//240)%len(frames)]
            raw=(r.LOCAL/(name+".png")).read_bytes()
            decode(raw,1080)
            r.demand(r.SHA(raw)==digest,"frame changed")
        else:
            name,digest="ledger",r.SHA(r.ENC(r.status()))
        now=time.monotonic()
        self.worst=max(self.worst,now-self.last)
        r.demand(self.worst<30,"heartbeat gap")
        with r.transaction() as db:
            r.active(db)
            db.execute("INSERT INTO probe VALUES(?,?,?,?,?,?)",(n,time.time(),name,digest,r.DB.stat().st_size,rss()))
        self.n+=1
        self.last=now
        self.done=now-self.start>=r.DURATION and self.n-self.first>=1441
        self.data.update(checks=self.n-self.first,seconds=now-self.start,utc=r.UTC(),max_gap=self.worst,
                         state="VALIDATED" if self.done else "RUNNING")
        r.base.save(self.path,r.ENC(self.data))
        if (n-self.first)%180==0 or self.done:
            print("LEDGER",self.n,round(self.data["seconds"],2),name,"gap max",round(self.worst,3),flush=True)
        self.target=self.start+(self.n-self.first)*10
