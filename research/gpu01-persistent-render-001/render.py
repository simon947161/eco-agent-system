import base64, json, secrets, struct, zlib, tempfile
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, HTTPServer

def decode(b,h):
    if b[:8]!=b"\x89PNG\r\n\x1a\n":
        raise ValueError("png")
    pos=8
    data=bytearray()
    if b[12:16]!=b"IHDR" or len(b)>12000000:
        raise ValueError("header")
    while pos<len(b):
        n=int.from_bytes(b[pos:pos+4],"big")
        if pos+12+n>len(b):
            raise ValueError("truncated")
        tag=b[pos+4:pos+8]
        chunk=b[pos+8:pos+8+n]
        if zlib.crc32(tag+chunk)!=int.from_bytes(b[pos+8+n:pos+12+n],"big"):
            raise ValueError("crc")
        pos+=12+n
        if tag==b"IHDR" and struct.unpack(">IIBBBBB",chunk)!=(h*16//9,h,8,6,0,0,0):
            raise ValueError("size")
        if tag==b"IDAT":
            data.extend(chunk)
    stride=1+4*(h*16//9)
    decoder=zlib.decompressobj()
    raw=decoder.decompress(data,h*stride+1)
    if not decoder.eof or decoder.unused_data or pos!=len(b):
        raise ValueError("compressed payload")
    if tag!=b"IEND" or len(raw)!=h*stride or max(raw[::stride])>4 or len(set(raw))<32:
        raise ValueError("pixels")

def render(j,beat,guard):
    from mission import require_review
    require_review()
    from daylight import batch, LOCAL
    if sha256((LOCAL/"maps.json").read_bytes()).hexdigest()!="a9d09dbb811cbeeade6de8e5f81aa47fbd2f026885edd609dd48c3ca459ee096":
        raise InterruptedError("unexpected map assets")
    page=batch()
    token="/"+secrets.token_hex(16)
    result=[]
    class Page(BaseHTTPRequestHandler):
        timeout=3
        def log_message(self,*args): pass
        def do_GET(self):
            if self.path.split("?")[0]!=token:
                return self.send_error(404)
            self.send_response(200)
            self.send_header("Content-Type","text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(page)
        def do_POST(self):
            n=int(self.headers.get("Content-Length",0))
            if self.path!=token or not 0<n<14000000:
                return self.send_error(400)
            self.connection.settimeout(3)
            result.extend(json.loads(self.rfile.read(n)))
            self.send_response(204)
            self.end_headers()
    from limits import sample
    from browser_job import browser
    sample(j["id"],guard)
    with HTTPServer(("127.0.0.1",0),Page) as server, tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        server.timeout=.25
        i=j["id"]
        frame=int(i[-3:])+1 if i.startswith("frame") else 0
        url=f"http://127.0.0.1:{server.server_port}{token}?job={i}&h={j['height']}&frame={frame}"
        with browser(tmp,url):
            while not result:
                beat()
                sample(i,guard)
                server.handle_request()
    sample(i,guard)
    meta,png=result
    if meta["error"] or meta.get("errors") or "RTX 5060" not in meta["device"] or (i.startswith("bench") and meta["samples"]!=60):
        raise ValueError(str(meta))
    return base64.b64decode(png.split(",")[1],validate=True),meta
