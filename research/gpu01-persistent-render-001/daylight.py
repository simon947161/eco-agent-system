"""Build a private upgrade from the owner's two unmodified Daylight exports."""
import base64
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parent
LOCAL=ROOT/"local"
NAME="Living_Earth_Daylight_Upgrade_R2.html"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def validate(source):
    html=(source/"Living_Earth_Daylight_Preview.html").read_bytes()
    with ZipFile(source/"Living_Earth_Daylight_Design.zip") as z:
        if len(z.namelist())!=52 or len(set(z.namelist()))!=52 or sum(f.file_size for f in z.infolist())>30000000:
            raise ValueError("unexpected design archive")
        sums={line[66:]:line[:64] for line in z.read("SHA256SUMS").decode().splitlines()}
        if set(sums)!=set(z.namelist())-{"SHA256SUMS"}:
            raise ValueError("coverage")
        for name,value in sums.items():
            if sha(z.read(name))!=value:
                raise ValueError("asset mismatch")
        if sha(html)!=z.read("preview.sha256").decode().split()[0]:
            raise ValueError("preview mismatch")
        page=html.decode()
        data=page.split("window.leAssets=",1)[1].split(";</script>",1)[0]
        maps=json.loads(data)
        for name in ["atlas.png","relief.jpg","etopo1.jpg","map-credits.txt"]:
            if base64.b64decode(maps[name].split(",",1)[1],validate=True)!=z.read("public/"+name):
                raise ValueError("embedded map mismatch")
    return page,data


def scene():
    return (ROOT/"earth-v2.html").read_text(encoding="utf8")


def batch():
    assets=(LOCAL/"maps.json").read_bytes()
    if sha(assets)!=(LOCAL/"maps.sha256").read_text().strip():
        raise ValueError("local maps changed")
    return scene().replace("/*MAPS*/","window.leAssets="+assets.decode()+";").encode()


def build(source):
    page,data=validate(source)
    LOCAL.mkdir(exist_ok=True)
    (LOCAL/"maps.json").write_bytes(data.encode())
    (LOCAL/"maps.sha256").write_text(sha(data.encode()))
    content=base64.b64encode(scene().encode()).decode()
    # Preserve native React tree and offline sample state across cinema visits.
    hook="""<style>
    #orbitView{position:fixed;inset:0;width:100vw;height:100dvh;max-width:none;max-height:none;padding:0;border:none;background:#030c17;margin:0}
    #orbitView iframe{border:none;width:100%;height:100%;display:block}
    #orbitOpen{color:#9ce8d7;white-space:nowrap;font:600 13px system-ui;letter-spacing:.02em;border:1px solid #82ddce59;border-radius:30px;padding:6px 12px;display:inline-flex;align-items:center;gap:5px}
    @media(max-width:1200px){#orbitOpen span{display:none}#orbitOpen{padding:5px 8px}}
    </style><dialog id="orbitView"><iframe title="Living Earth · Orbit"></iframe></dialog>
    <script>(()=>{
    const panel=document.getElementById('orbitView'),frame=panel.firstChild
    const open=()=>{
      if(!panel.open)panel.showModal()
      frame.srcdoc=new TextDecoder().decode(Uint8Array.from(atob('CONTENT'),s=>s.charCodeAt(0)))
    }
    panel.onclose=()=>{frame.removeAttribute('srcdoc');document.getElementById('orbitOpen')?.focus()}
    function attach(){
      const slot=document.querySelector('.sb-tools,main header .actions')
      if(!slot||slot.querySelector('#orbitOpen'))return
      const b=document.createElement('button')
      b.id='orbitOpen';b.title='轨道视角 / Orbit';b.setAttribute('aria-label',b.title)
      b.innerHTML='◉ <span>Orbit</span>';b.onclick=open;slot.prepend(b)
    }
    new MutationObserver(attach).observe(document.getElementById('root'),{childList:true,subtree:true})
    attach();open()
    })()</script>""".replace("CONTENT",content)
    page=page.replace("<head>",'''<head><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data: blob:; frame-src 'self'; connect-src 'none'; object-src 'none'; base-uri 'none'">''',1)
    pos=page.rindex("</body>")
    (LOCAL/NAME).write_bytes((page[:pos]+hook+page[pos:]).encode())
    print("Verified archive entries: 51. Embedded preview and maps match.",NAME)


if __name__=="__main__":
    import sys
    build(Path(sys.argv[1]))
