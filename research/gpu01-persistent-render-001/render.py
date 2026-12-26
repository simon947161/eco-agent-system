import base64, json, secrets, struct, subprocess, time, zlib, tempfile
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer

def decode(b,h):
    if b[:8]!=b"\x89PNG\r\n\x1a\n":
        raise ValueError("png")
    pos=8
    data=bytearray()
    while pos<len(b):
        n=int.from_bytes(b[pos:pos+4],"big")
        tag=b[pos+4:pos+8]
        chunk=b[pos+8:pos+8+n]
        if zlib.crc32(tag+chunk)!=int.from_bytes(b[pos+8+n:pos+12+n],"big"):
            raise ValueError("crc")
        pos+=12+n
        if tag==b"IHDR" and struct.unpack(">IIBBBBB",chunk)!=(h*16//9,h,8,6,0,0,0):
            raise ValueError("size")
        if tag==b"IDAT":
            data.extend(chunk)
    raw=zlib.decompress(data)
    stride=1+4*(h*16//9)
    if tag!=b"IEND" or len(raw)!=h*stride or max(raw[::stride])>4 or len(set(raw))<32:
        raise ValueError("pixels")

def render(j,beat,guard):
    token="/"+secrets.token_hex(16)
    result=[]
    class Page(BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def do_GET(self):
            if self.path.split("?")[0]!=token:
                return self.send_error(404)
            self.send_response(200)
            self.send_header("Content-Type","text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(Path(__file__).with_name("earth.html").read_bytes())
        def do_POST(self):
            n=int(self.headers.get("Content-Length",0))
            if self.path!=token or not 0<n<14000000:
                return self.send_error(400)
            self.connection.settimeout(3)
            result.extend(json.loads(self.rfile.read(n)))
            self.send_response(204)
            self.end_headers()
    def sample():
        try:
            row=subprocess.check_output(["nvidia-smi","--query-gpu=temperature.gpu,power.draw,memory.used,utilization.gpu","--format=csv,noheader,nounits"],timeout=3)
            t,w,m,u=map(float,row.split(b","))
            guard(t)
            if m>7000 or w<0 or not 0<=u<=100:
                raise InterruptedError()
            with open("local/resources.csv","a") as f:
                print(time.time(),j["id"],t,w,m,u,sep=",",file=f)
        except Exception as e:
            raise InterruptedError("telemetry") from e
    sample()
    with HTTPServer(("127.0.0.1",0),Page) as server, tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        server.timeout=.25
        i=j["id"]
        frame=int(i[-3:])+1 if i.startswith("frame") else 0
        url=f"http://127.0.0.1:{server.server_port}{token}?job={i}&h={j['height']}&frame={frame}"
        proc=subprocess.Popen([r"C:\Program Files\Google\Chrome\Application\chrome.exe","--headless","--enable-gpu","--disable-background-networking","--no-first-run","--user-data-dir="+tmp,url],creationflags=subprocess.CREATE_NO_WINDOW,stderr=subprocess.DEVNULL)
        try:
            while not result:
                beat()
                sample()
                server.handle_request()
        finally:
            if proc.poll() is None:
                proc.terminate()
            proc.wait(timeout=4)
    meta,png=result
    if meta["error"] or "RTX 5060" not in meta["device"] or (i.startswith("bench") and meta["samples"]!=60):
        raise ValueError(str(meta))
    return base64.b64decode(png.split(",")[1],validate=True),meta
