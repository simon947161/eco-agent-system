"""Bounded, read-only range reader for public science archives."""
import gzip
import hashlib
import http.client
import io
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "sample"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save_json(path, value):
    data = (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".gz":
        data = gzip.compress(data, mtime=0)
    if path.exists() and path.read_bytes() != data:
        raise FileExistsError(f"Use a fresh output directory: {path}")
    path.write_bytes(data)


class RangeFile(io.RawIOBase):
    """Pin all reads to one ETag. Refuse unbounded/ignored or incomplete ranges."""
    def __init__(self, url, budget=24_000_000, request_cap=600):
        parts = urlsplit(url)
        self.host, self.path = parts.netloc, parts.path
        self.url, self.budget, self.request_cap = url, budget, request_cap
        self.pos = self.requests = self.transferred = 0
        self.etag = self.modified = self.length = None
        self.conn = http.client.HTTPSConnection(self.host, timeout=40)
        self.header = self.part(0, 65536)
        self.retrieved = datetime.now(timezone.utc).isoformat()

    def part(self, start, size):
        if size <= 0:
            return b""
        if size + self.transferred > self.budget:
            raise ValueError(f"{self.url} range budget exceeded")
        end = start + size - 1
        for retry in range(3):
            try:
                headers = {"Range": f"bytes={start}-{end}"}
                if self.etag:
                    headers["If-Match"] = self.etag
                if self.requests >= self.request_cap:
                    raise ValueError(f"{self.url} request cap exceeded")
                self.requests += 1
                self.conn.request("GET", self.path, headers=headers)
                res = self.conn.getresponse()
                if res.status != 206:
                    raise ValueError(f"{self.url}: HTTP {res.status}")
                interval, total = res.getheader("Content-Range").split("/")
                if interval != f"bytes {start}-{end}":
                    raise ValueError("Incorrect Content-Range")
                self.length = int(total)
                self.etag = res.getheader("ETag")
                self.modified = res.getheader("Last-Modified")
                buf = res.read(size+1)
                if len(buf) != size:
                    raise OSError("Incomplete range")
                self.transferred += len(buf)
                return buf
            except (OSError, http.client.HTTPException):
                self.conn.close()
                if retry == 2:
                    raise
                time.sleep(1 + retry)

    def seek(self, offset, whence=0):
        self.pos = (0, self.pos, self.length)[whence] + offset
        return self.pos

    def tell(self):
        return self.pos

    def readinto(self, buf):
        size = min(len(buf), self.length-self.pos)
        if size <= 0:
            return 0
        stop = self.pos + size
        value = self.header[self.pos:stop] if stop <= len(self.header) else self.part(self.pos, size)
        buf[:size] = value
        self.pos = stop
        return size

    def close(self):
        self.conn.close()
        super().close()

    def receipt(self):
        return dict(url=self.url, etag=self.etag, last_modified=self.modified, retrieved_utc=self.retrieved,
                    native_bytes=self.length, requested_ranges=self.requests, transferred_bytes=self.transferred)
