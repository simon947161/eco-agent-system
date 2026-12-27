"""Export only allowlisted proof data. Local inventory, profiles, receipts and media stay private."""
from contextlib import closing
from datetime import datetime,timezone
import json
import sqlite3
from pathlib import Path
from audit_r3 import sources
import r3state as r
from r3state import demand,SHA,LOCAL
import upgrade_r3 as u
from r3worker import FILM
from decode_r3 import profile
from render import decode

FILES="engine.py browser_job.py render.py limits.py daylight.py r3state.py station.py r3worker.py soak_r3.py upgrade_r3.py orbit-r3.html flight.js earth-v3.html encode-r3.html replay.html decode_r3.py sample-check.html ui_proof.py qa_orbit.js test_r3.py audit_r3.py export_r3.py".split()


def read(name):
    return json.loads((LOCAL/name).read_bytes())


def utc(stamp):
    return datetime.fromtimestamp(stamp,timezone.utc).isoformat()


def collect():
    seal=read("R3_SEALED.json")
    demand(seal["run"]==r.RUN and seal["status"]=="SEALED","seal")
    u.assets()
    rec=read("receipt.json")
    stability=read("stability.json")
    sweep=read("gpu.json")
    replay=read("sample-proof.json")
    bench=read("benchmark-r3.json")
    with closing(sqlite3.connect(r.DB.as_uri()+"?mode=ro",uri=True)) as db:
        db.row_factory=sqlite3.Row
        demand(db.execute("PRAGMA integrity_check").fetchone()[0]=="ok","database")
        run=db.execute("SELECT * FROM session").fetchone()
        demand(run["run"]==r.RUN and run["state"]=="SEALED","session")
        m=db.execute("SELECT * FROM mission").fetchone()
        demand(json.loads(m["receipt"])==rec and m["status"]=="VALIDATED" and m["id"]==rec["mission"]
               and json.loads(m["event"])["payload"]==r.ticket_body(r.APPROVED),"mission")
        rows=db.execute("SELECT * FROM node ORDER BY rowid").fetchall()
        demand([tuple(x[:3]) for x in rows]==r.compile_plan(r.APPROVED),"graph")
        items={x["id"]:dict(status=x["status"],attempts=x["attempts"],digest=x["digest"]) for x in rows}
        events=db.execute("SELECT * FROM log ORDER BY seq").fetchall()
        probes=db.execute("SELECT * FROM probe WHERE n>=? ORDER BY n",(stability["offset"],)).fetchall()
    for i in range(240):
        key=f"f{i:04}"
        raw=(LOCAL/(key+".png")).read_bytes()
        demand(SHA(raw)==items[key]["digest"],key)
        decode(raw,1080)
    demand(SHA((LOCAL/u.NAME).read_bytes())==rec["scene"],"upgrade")
    demand(profile(FILM.read_bytes())["sha"]==rec["sha256"],"video")
    demand(SHA((LOCAL/"receipt.json").read_bytes())==items["receipt"]["digest"],"receipt")
    demand(len(probes)==stability["checks"] and stability["state"]=="VALIDATED","probes")
    for i,x in enumerate(probes):
        demand(x["n"]==i+stability["offset"] and x["rss"]>0 and x["db_bytes"]>0,"probe sequence")
        key="encode" if x["key"]=="clip" else x["key"]
        demand(x["digest"]==items[key]["digest"],"probe digest")
    event_list=[e["status"] for e in events]
    for value in ("REVIEW","KITTY_ACCEPTED","CLAIMED","WORKER_PAUSED","BRAIN_BYTES_CONFIRMED","SEALED"):
        demand(event_list.count(value)==1,value)
    demand(event_list.count("GPU_READBACK")==sweep["batches"],"sweep")
    body=[[utc(e["stamp"]),e["status"],e["detail"]] for e in events if e["status"]!="GPU_READBACK"]
    demand(next(s[2] for s in body if s[1]=="BRAIN_BYTES_CONFIRMED")==rec["sha256"],"ack")
    ui=read("ui-checks.json")
    for case,item in ui.items():
        demand(item["screenshot"]==SHA((LOCAL/(case+".png")).read_bytes()),"image")
    return dict(run=r.RUN,status="SEALED",utc=seal["utc"],ack=seal["ack"],receipt=rec,nodes=items,
        source_lf_sha256=sources(r.ROOT,FILES),events=body,stability=stability,gpu=sweep,unpaced=replay,
        prior_interrupted=read("interrupted_238.json"),readback_count=event_list.count("GPU_READBACK"),
        clips_rechecked=sum(x["key"]=="clip" for x in probes),distinct_png_rechecked=len({x["key"] for x in probes}-{"clip"}),
        probe_records_sha256=SHA(r.ENC([list(x) for x in probes])),
        telemetry_samples=len((LOCAL/"resources.csv").read_text().splitlines()),
        headless_ms={k:bench[k] for k in ("n","p50","p95")},ui=ui)


if __name__=="__main__":
    data=collect()
    with (r.ROOT/"R3_SEALED.json").open("xb") as f:
        f.write(r.ENC(data))
