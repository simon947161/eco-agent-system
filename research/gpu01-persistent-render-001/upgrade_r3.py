"""Only patch the exact reviewed user preview in a new local copy."""
from pathlib import Path
from base64 import b64encode
import daylight
import r3state as r

NAME="Living_Earth_Daylight_Upgrade_R3.html"
PREVIEW="19198c622064e366800b87800cf6cdb1a23a990a10d0fef5753fa5000918de58"
MAPS="a9d09dbb811cbeeade6de8e5f81aa47fbd2f026885edd609dd48c3ca459ee096"


def assets():
    html,data=daylight.validate(Path.home()/"Downloads")
    r.demand(r.SHA(html.encode())==PREVIEW and r.SHA(data.encode())==MAPS,"source pin")
    return html,data


def scene():
    return (r.ROOT/"earth-v3.html").read_text(encoding="utf8")


def batch():
    _,data=assets()
    return scene().replace("/*MAPS*/","window.leAssets="+data+";").replace(
        "/*BATCH*/",(r.ROOT/"flight.js").read_text(encoding="utf8")).encode()


def build():
    page,_=assets()
    # Five fail-closed hooks. Retain the mounted original and the original solar model.
    for target,rep in [
        ("snapshotLight:F.light}","snapshotLight:F.light,r3Grid:c}"),
        ("oo={opt:m,...d,en:a","oo={r3Time:Na,r3Grid:y,r3Play:E,opt:m,...d,en:a"),
        ("u.move=e,u.pin=o,u.scrub=t,u.opts=a,u.plume=n.plume;",
         "u.move=e,u.pin=o,u.scrub=t,u.opts=a,u.plume=n.plume;window.orbitContext={opts:a,move:e};window.orbitSun=Mt;"),
        ('J.key==="Escape"&&!y&&o()', 'J.key==="Escape"&&!document.getElementById("orbitView")?.open&&!y&&o()'),
        ("<head>",'''<head><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data: blob:; frame-src 'self'; connect-src 'none'; object-src 'none'; base-uri 'none'">''')]:
        r.demand(page.count(target)==1,"preview hook")
        page=page.replace(target,rep)
    hook=(r.ROOT/"orbit-r3.html").read_text(encoding="utf8").replace("ORBIT_SOURCE",b64encode(scene().encode()).decode())
    pos=page.rindex("</body>")
    data=(page[:pos]+hook+page[pos:]).encode()
    p=r.LOCAL/NAME
    r.demand(not p.exists() or r.SHA(p.read_bytes())==r.SHA(data),"R3 exists")
    if not p.exists():
        r.base.save(p,data)
    return r.SHA(data)
