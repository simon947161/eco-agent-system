"""Build a local, script-free review page after sealing, with only relative paths."""
from html import escape
from string import Template
from pathlib import Path
import json
import r3state as r
from audit_r3 import evidence

LABELS={
 "REVIEW":"网页提交计划","KITTY_ACCEPTED":"Kitty 策略放行","CLAIMED":"引擎领取",
 "WORKER_PAUSED":"工作进程已暂停","RENDER_JOB_CLOSED":"主动中断渲染进程",
 "HALTED":"本机传输意外中断","OWNER_REACQUIRED":"同一数据库重新获得独占锁",
 "VERIFIED_PREFIX":"重新通过 238 帧校验","VALIDATED":"视频与回执生成",
 "BRAIN_BYTES_CONFIRMED":"面板自动核对影片字节","SEALED":"本轮封存"
}


def build():
    proof=evidence()
    stamps=[]
    for stamp,action,detail in proof["events"]:
        if action in LABELS:
            stamps.append("<li><time>"+escape(stamp[11:19])+"</time>"+LABELS[action]+"</li>")
    brain="../../../../simon-r3/research/simon-tool-intelligence-001/local/"
    for item in ("Simon_Brain_Orbit_R3.html","brain.png","compact.png","negative.png"):
        r.demand((r.LOCAL/brain/item).is_file(),"paired archive missing")
    data=Template((r.ROOT/"review-r3.html").read_text(encoding="utf8")).substitute(
        run=r.RUN,mission=proof["receipt"]["mission"],digest=proof["ack"]["sha256"],
        events="".join(stamps),gpu=proof["gpu"]["draws"],seconds=round(proof["gpu"]["seconds"],1),
        duration=round(proof["stability"]["seconds"],1),checks=proof["stability"]["checks"],
        gap=round(proof["stability"]["max_gap"],2),brain=brain)
    r.base.save(r.LOCAL/"R3_Review.html",data.encode())


if __name__=="__main__":
    build()
