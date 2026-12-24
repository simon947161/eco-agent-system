"""Independent field-based walker for this single admitted MATLAB file."""
from hashlib import sha256, md5
from pathlib import Path
from statistics import mean
from struct import unpack_from, unpack
import sys
import zlib


def elements(buf):
    while buf:
        t, n = unpack_from("<II", buf)
        if t >> 16:
            yield t & 65535, buf[4:4+(t >> 16)]
            buf = buf[8:]
        else:
            yield t, buf[8:8+n]
            buf = buf[8+((n+7)//8)*8:]


def read(buf):
    flags, dims, name, *data = elements(buf)
    if flags[1][0] == 2:
        width = int.from_bytes(data[0][1], "little")
        keys = data[1][1]
        return {keys[i:i+width].rstrip(b"\0").decode(): read(v)
                for i, (_, v) in zip(range(0, len(keys), width), data[2:], strict=True)}
    t, raw = data[0]
    return unpack("<ii", dims[1]), (unpack("<16d", raw) if t == 9 and len(raw)==128 else raw)


raw = Path(sys.argv[1]).read_bytes()
print(len(raw), sha256(raw).hexdigest(), md5(raw).hexdigest())
if sha256(raw).hexdigest() != "e33d82ef6a2046f8019a21ad670450e7e7bc8d14db915d2b9630c492317e8ba9":
    raise ValueError("unapproved file")
compressed, = elements(raw[128:])
root, = elements(zlib.decompress(compressed[1]))
panels = read(root[1])
for a, b in ("FG", "HI", "JK"):
    dims, matrix = panels["panel_"+a]["confusion_matrix"]
    values = panels["panel_"+b]
    assert dims == (4, 4) and all(abs(sum(matrix[i::4])-100)<1e-8 for i in range(4))
    assert all(shape == (400, 1) and len(v)==400 for shape, v in values.values())
    x, y = (values[k][1] for k in ("data", "shuffle"))
    print(a+b, list(values), sum(x), sum(y), "delta", (sum(x)-sum(y))/400,
          "diagonal minus data", round(mean(matrix[::5])-mean(x), 8))
