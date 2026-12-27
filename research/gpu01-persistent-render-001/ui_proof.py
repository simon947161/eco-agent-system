"""Regression harness for our local apps. Real Chromium layout, synthetic inputs."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import json
import secrets
import subprocess as sp
import tempfile
import threading
import r3state as r
import upgrade_r3


def check(name,files,js,width,height,out):
    token="/"+secrets.token_hex(16)+"/"
    record=[]
    ready=threading.Event()
    driver=('''<!doctype html><meta charset="utf-8"><style>*{margin:0;border:0}body{overflow:hidden}</style>
    <img hidden src="./hold"><iframe id="app" width="%d" height="%d" src="./page"></iframe><script>
    const main=document.getElementById('app'),wait=ms=>new Promise(ok=>setTimeout(ok,ms))
    const checks=[]
    const assert=(test,key)=>{if(!test)throw Error(key);checks.push(key)}
    const until=async (p,name)=>{for(let i=0;i<100;i++){if(p())return;await wait(50)}throw Error('timeout '+name)}
    const result=data=>fetch('./result',{method:'POST',body:JSON.stringify({checks,...data})})
    main.onload=async()=>{
     try{
      const win=main.contentWindow,d=win.document,q=s=>d.querySelector(s)
      const click=async sel=>{let el=q(sel);if(!el)throw Error('missing '+sel);el.click();await wait(240)}
      await wait(450)
      assert(win.innerWidth===%d,'CSS viewport')
      %s
      await wait(400)
      await result({ok:true})
     }catch(e){await result({error:e.message})}
    }
    </script>'''%(width,height,width,js)).encode()

    class Test(BaseHTTPRequestHandler):
        timeout=5
        def log_message(self,*a):
            pass
        def do_GET(self):
            if not self.path.startswith(token):
                return self.send_error(404)
            k=self.path[len(token):]
            if k=='hold':
                ready.wait(30)
                self.send_response(204)
                self.end_headers()
                return
            data=files.get(k) if k else driver
            if data is None:
                return self.send_error(404)
            self.send_response(200)
            self.send_header("Content-Type","text/javascript" if k.endswith(".js") else "text/html; charset=utf-8")
            self.send_header("Content-Length",str(len(data)))
            self.send_header("Referrer-Policy","no-referrer")
            self.end_headers()
            self.wfile.write(data)
        def do_POST(self):
            if self.path!=token+"result" or not 0<int(self.headers["Content-Length"])<8192:
                return self.send_error(403)
            record.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            ready.set()
            self.send_response(204)
            self.end_headers()
    with ThreadingHTTPServer(("127.0.0.1",0),Test) as http,tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        thread=threading.Thread(target=http.serve_forever,daemon=True)
        thread.start()
        try:
            path=out/(name+".png")
            cmd=[r"C:\Program Files\Google\Chrome\Application\chrome.exe","--headless","--enable-gpu",
                 "--user-data-dir="+tmp,"--no-first-run","--hide-scrollbars","--disable-background-networking",
                 "--force-device-scale-factor=1",f"--window-size={width},{height+110 if width<500 else height}",
                 "--screenshot="+str(path),f"http://127.0.0.1:{http.server_port}{token}"]
            sp.run(cmd,capture_output=True,creationflags=sp.CREATE_NO_WINDOW,timeout=55,check=True)
        finally:
            http.shutdown()
    print(name,record,flush=True)
    r.demand(record and record[0].get("ok") and path.stat().st_size>10000,name)
    return dict(view=[width,height],checks=record[0]["checks"],screenshot=r.SHA(path.read_bytes()))


def earth(case,width,height):
    html=upgrade_r3.assets()[0].encode() if case=="baseline" else (r.LOCAL/upgrade_r3.NAME).read_bytes()
    js="const mode="+json.dumps(case)+";\n"+(r.ROOT/"qa_orbit.js").read_text(encoding="utf8")
    return check(case+str(width),{"page":html},js,width,height,r.LOCAL)


if __name__=="__main__":
    summary={}
    for size in [(1440,960),(390,844)]:
        for case in ("baseline","daylight","quiz","orbit","roundtrip"):
            summary[case+str(size[0])]=earth(case,*size)
    r.base.save(r.LOCAL/"ui-checks.json",r.ENC(summary))
