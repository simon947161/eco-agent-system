"""Read only the pinned Oren et al. Fig_3 MATLAB v5 layout. No MATLAB execution."""
import hashlib
import math
from pathlib import Path
from statistics import mean
import struct
import sys
import zlib

DIGEST = "e33d82ef6a2046f8019a21ad670450e7e7bc8d14db915d2b9630c492317e8ba9"


def reproduce(path):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Wrong Fig_3.mat")
    print("VERIFIED input", len(raw), DIGEST)
    # One compressed scalar struct. Panel order F,H,J,G,I,K,D,E.
    buf = zlib.decompress(raw[136:])
    for i, pair in enumerate(("FG", "HI", "JK")):
        start = 952 + 992*i
        tags = [buf[j:j+8].rstrip(b"\0") for j in (start+64, start+72)]
        samples = {}
        for j, tag in enumerate(tags):  # order reversed in panel I
            base = start + 128 + 456*j
            if struct.unpack_from("<II", buf, base) != (2, 400):
                raise ValueError("expected 400 uint8s")
            samples[tag] = mean(buf[base+8:base+408])
        data, control = samples[b"data"], samples[b"shuffle"]
        matrix = struct.unpack_from("<16d", buf, 280 + 272*i)
        if not all(math.isclose(sum(matrix[r::4]), 100) for r in range(4)):
            raise ValueError("matrix rows")
        diag = mean(matrix[::5])
        print(f"{pair} diagonal={diag:.4f} data={data:.4f} shuffle={control:.4f} "
              f"delta={data-control:+.4f} diagonal-data={diag-data:+.4f}")


if __name__ == "__main__":
    reproduce(sys.argv[1])
