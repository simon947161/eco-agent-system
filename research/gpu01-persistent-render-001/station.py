"""One transient loopback resource, owned by a Windows job. No background service."""
from http.server import BaseHTTPRequestHandler,HTTPServer
from contextlib import contextmanager
import secrets
import tempfile
import time
from browser_job import browser
import r3state as r


@contextmanager
def endpoint(get,post,query=""):
    token="/"+secrets.token_hex(24)+"/"
    fatal=[]

    class Handler(BaseHTTPRequestHandler):
        timeout=6

        def log_message(self,*args):
            pass

        def answer(self,write):
            if (self.headers.get("Host")!=host or not self.path.startswith(token)
                or write and self.headers.get("Origin")!=origin):
                return self.send_error(403)
            key=self.path[len(token):].split("?",1)[0]
            try:
                if write:
                    n=int(self.headers.get("Content-Length","-1"))
                    r.demand(0<=n<25000000,"size")
                    raw=self.rfile.read(n)
                    r.demand(len(raw)==n,"truncated request")
                    if key=="fault":
                        raise ValueError("client rejected "+raw[:100].decode(errors="replace"))
                    body,mime=r.ENC(post(key,raw)),"application/json"
                else:
                    response=get(key)
                    if response is None:
                        return self.send_error(404)
                    body,mime=response
            except Exception as ex:
                fatal.append(ex)
                return self.send_error(400)
            self.send_response(200)
            self.send_header("Content-Type",mime)
            self.send_header("Content-Length",str(len(body)))
            self.send_header("Referrer-Policy","no-referrer")
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            self.answer(False)

        def do_POST(self):
            self.answer(True)

    with HTTPServer(("127.0.0.1",0),Handler) as server,tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        server.timeout=.18
        host=f"127.0.0.1:{server.server_port}"
        origin="http://"+host
        def tick():
            server.handle_request()
            if fatal:
                raise fatal[0]
        with browser(tmp,origin+token+query):
            yield tick


def serve(get,post,done,beat,query="",timeout=90):
    since=time.monotonic()
    with endpoint(get,post,query) as tick:
        while not done():
            r.demand(time.monotonic()-since<timeout,"session timeout")
            beat()
            tick()
