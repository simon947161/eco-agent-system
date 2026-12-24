"""Loopback-only read-only research console. No network data or file writes."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
from kernel import evaluate, MODELS

HERE=Path(__file__).resolve().parent
BOUNDS=dict(seed=(0,999999),shock=(0,.9),rate=(0,.45),noise=(.01,.25),
            price=(.05,2),risk=(0,1),damage=(1,24),budget=(3.4,8))


def simulate(payload):
    c=payload['case']
    if set(c)!=set(BOUNDS)|{'truth'} or c['truth'] not in (*MODELS,'pulse'):
        raise ValueError('case')
    for k,(lo,hi) in BOUNDS.items():
        if type(c[k]) not in (int,float) or not lo<=c[k]<=hi:
            raise ValueError(k)
    bit=payload.get('override')
    if bit not in (None,0,1) or type(c['seed'])!=int:
        raise ValueError('signal or seed')
    return evaluate(c,True,bit)


class Handler(BaseHTTPRequestHandler):
    def reply(self,status,data,mime='application/json'):
        self.send_response(status)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        routes={'/':('index.html','text/html'),'/app.js':('app.js','text/javascript'),
                '/dev.json':('dev.json','application/json')}
        if self.path not in routes:
            return self.reply(404,b'{}')
        file,mime=routes[self.path]
        self.reply(200,(HERE/file).read_bytes(),mime)

    def do_POST(self):
        host='127.0.0.1:'+str(self.server.server_port)
        if (self.path!='/simulate' or self.headers.get('Host')!=host or
            self.headers.get('Origin','http://'+host)!='http://'+host or
            self.headers.get_content_type()!='application/json'):
            return self.reply(403,b'{}')
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=2048:
                raise ValueError('length')
            data=simulate(json.loads(self.rfile.read(n)))
            self.reply(200,json.dumps(data,allow_nan=False).encode())
        except (ValueError,KeyError,TypeError):
            self.reply(400,b'{"error":"invalid input"}')


def serve(port):
    with HTTPServer(('127.0.0.1',port),Handler) as server:
        print('APC v0.1  http://127.0.0.1:'+str(server.server_port),flush=True)
        server.serve_forever()
