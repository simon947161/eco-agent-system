"""Optional noncommercial replay. Only the nine allowlisted HTTP ranges."""
import csv
import hashlib
from pathlib import Path
import struct
import sys
import urllib.request
import zlib

URL = "https://zenodo.org/records/2535878/files/NIGENS.zip"
RANGES = [(341247937,350144446),(350292311,386764606),(528456477,542312226),
          (574748751,579079400),(619127393,629107961),(635139723,638538890),
          (639343234,643512984),(1970262497,1971753603),(1973334929,1977227174)]


def selection():
    raw = Path(__file__).with_name("selection.tsv").read_bytes().replace(b"\r\n",b"\n")
    if hashlib.sha256(raw).hexdigest() != "7adee34af8c4f81b1a7bcd690cd832233493ec3d3756c8a2e720bfb125d2823a":
        raise ValueError("selection changed")
    return list(csv.reader(raw.decode().splitlines(), delimiter="\t"))


def fetch(folder):
    rows = selection()
    folder.mkdir(exist_ok=True)
    for a,b in RANGES:
        members = [row for row in rows if a <= int(row[4]) <= b]
        if all((folder/Path(r[0]).name).exists() for r in members):
            continue
        req = urllib.request.Request(URL, headers={"Range":f"bytes={a}-{b}"})
        with urllib.request.urlopen(req,timeout=60) as res:
            if res.status != 206 or res.headers.get("Content-Range") != f"bytes {a}-{b}/2174918847":
                raise ValueError("range not available")
            buf = res.read(b-a+1)
        cursor = 0
        for name,_,_,_,pos,n,size,crc,method in members:
            if int(pos)-a != cursor or buf[cursor:cursor+4] != b"PK\x03\x04":
                raise ValueError("unexpected archive layout")
            u,v = struct.unpack_from("<HH",buf,cursor+26)
            cursor += 30
            if buf[cursor:cursor+u].decode() != name:
                raise ValueError("member name")
            cursor += u+v
            raw = buf[cursor:cursor+int(n)]
            cursor += int(n)
            data = zlib.decompress(raw,-15) if method=="8" else raw
            if len(data)!=int(size) or zlib.crc32(data)!=int(crc):
                raise ValueError("size/CRC mismatch")
            path = folder/Path(name).name
            if not path.exists():
                with path.open("xb") as f:
                    f.write(data)
        if cursor != len(buf):
            raise ValueError("unexpected member")
        print(206,a,b,len(members),flush=True)


if __name__ == "__main__":
    fetch(Path(sys.argv[1]))
