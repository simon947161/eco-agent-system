"""Explicit local assembly only, after sequence verification."""
import secrets, subprocess, tempfile, time, re
from http.server import HTTPServer, BaseHTTPRequestHandler
import engine as e
from pathlib import Path
import json, msvcrt
import subprocess as sp

def assemble():
    if e.main("verify"):
        raise ValueError("sequence invalid")
    lease=(e.D/"lease").open("r+b")
    msvcrt.locking(lease.fileno(),msvcrt.LK_NBLCK,1)
    manifest=json.loads(e.STATE.read_bytes())
    token="/"+secrets.token_hex(16)+"/"
    result=[]
    class Page(BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def do_GET(self):
            if self.path==token:
                data=Path("encode.html").read_bytes()
            elif self.path.startswith(token) and re.fullmatch(r"frame[0-9]{3}\.png",self.path[len(token):]):
                name=self.path[len(token):]
                data=(e.D/name).read_bytes()
                if e.digest(data)!=manifest[name[:-4]]["sha256"]:
                    return self.send_error(400)
            else:
                return self.send_error(404)
            self.send_response(200)
            self.send_header("Content-Type","text/html" if self.path==token else "image/png")
            self.end_headers()
            self.wfile.write(data)
        def do_POST(self):
            size=int(self.headers.get("Content-Length",0))
            if self.path!=token or not 0<size<25000000:
                return self.send_error(400)
            self.connection.settimeout(5)
            result.append(self.rfile.read(size))
            self.send_response(204)
            self.end_headers()
    with HTTPServer(("127.0.0.1",0),Page) as server,tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        server.timeout=.25
        url=f"http://127.0.0.1:{server.server_port}{token}"
        start=last=time.monotonic()
        e.guard()
        with sp.Popen([r"C:\Program Files\Google\Chrome\Application\chrome.exe","--headless","--enable-gpu","--disable-background-networking","--no-first-run","--user-data-dir="+tmp,url],creationflags=sp.CREATE_NO_WINDOW,stderr=sp.DEVNULL) as proc:
            try:
                while not result:
                    if time.monotonic()-start>50:
                        raise TimeoutError()
                    if time.monotonic()-last>.5:
                        e.guard(float(sp.check_output(["nvidia-smi","--query-gpu=temperature.gpu","--format=csv,noheader,nounits"],timeout=3)))
                        last=time.monotonic()
                    e.guard()
                    server.handle_request()
            finally:
                if proc.poll() is None:
                    proc.terminate()
    data=result[0]
    if data[4:8]!=b"ftyp":
        raise ValueError(data[:150])
    e.save(e.D/"twilight.mp4",data)
    print("120 frames / 24 fps / 5s",len(data),e.digest(data))

if __name__=="__main__":
    assemble()
