"""Verified, dependent movie node. No independent dispatch."""
import secrets, tempfile, time, re
from http.server import HTTPServer, BaseHTTPRequestHandler
import engine as e
from pathlib import Path

from limits import sample
from browser_job import browser

def assemble(manifest,beat,guard):
    from mission import require_review
    require_review()
    sample("twilight",guard)
    token="/"+secrets.token_hex(16)+"/"
    result=[]
    class Page(BaseHTTPRequestHandler):
        timeout=3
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
        last=time.monotonic()
        with browser(tmp,url):
            while not result:
                beat()
                if time.monotonic()-last>.5:
                    sample("twilight",guard)
                    last=time.monotonic()
                server.handle_request()
    sample("twilight",guard)
    return result[0],dict(frame_count=120,fps=24,seconds=5)
