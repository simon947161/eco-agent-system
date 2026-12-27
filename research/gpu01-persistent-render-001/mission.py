"""Validate the sole fixed R2 handoff, never execute commands supplied by it."""
from pathlib import Path
import json
import hashlib
import limits

PLAN="b136d3f3d53d2c8e5205c2afaea84e58174343f4028f900221694e878ee8a7ae"
JOBS="2d0e37e29c12fd4eb013d2ff42cbc24d45de3fecff93d8b3759de04a80d574a0"
MISSION="M-f583df1abf86"


def check(ticket,grant,soak,engine_sha):
    expected=dict(run_id=limits.RUN,mission=MISSION,plan=PLAN,jobs=JOBS,policy="A1",
                  action="stage isolated Living Earth R2 local queue",mode="manual-local",interactive=False)
    if (ticket.get("topic")!="mission.local.reviewed" or ticket.get("payload")!=expected
            or set(ticket)!={"topic","timestamp_ms","payload"}
            or not limits.START <= ticket["timestamp_ms"]/1000 < limits.CUTOFF
            or grant.get("run_id")!=limits.RUN or grant.get("jobs_sha256")!=JOBS
            or soak.get("state")!="VALIDATED" or soak.get("elapsed_s",0)<3600
            or soak.get("run_id")!=limits.RUN or soak.get("iterations")!=120
            or soak.get("engine_sha")!=engine_sha):
        raise PermissionError("unapproved or incomplete handoff")


def require_review():
    try:
        limits.check_bounds()
        def load(name):
            return json.loads((limits.D/name).read_bytes())
        check(load("request.json"),load("grant.json"),load("soak.json"),
              hashlib.sha256((limits.ROOT/"engine.py").read_bytes()).hexdigest())
    except Exception as exc:
        raise InterruptedError("no validated R2 request") from exc


def receipt():
    import engine as e
    if e.main("verify"):
        raise ValueError("invalid sequence")
    state=e.read_state()
    frames=[state[f"frame{i:03d}"]["sha256"] for i in range(120)]
    if len(set(frames))!=120:
        raise ValueError("duplicate frame")
    r=dict(mission=MISSION,run_id=limits.RUN,frames=len(frames),state="VALIDATED",
           sha256=state["twilight"]["sha256"])
    e.save(e.D/"receipt.json",e.encode(r))
    print(r)


if __name__=="__main__":
    receipt()
