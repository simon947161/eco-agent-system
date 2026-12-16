"""Read a fixed PUBLIC Git object into an ignored cache; never fetch or install."""
from pathlib import Path
import hashlib
import subprocess

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
BASE = "9eb7577e145e76161f9f1cd8509348b19c2904cc"
PR209 = "76d87f8c4a89881e3d3bf7101ff0f1d2d7f0c4e9"
PR239 = "a8309749d3c70235239cf02f7c6c02008e4fa56c"
MODULE = "docs/research/web3-trust-001/demo/evidence.mjs"
MODULE_SHA256 = "5e86f6b6a5ed11a13da0681404555fa337051f0e27f16d4e8cd1a7334625ccc8"


def blob(ref, path):
    return subprocess.check_output(["git", "show", f"{ref}:{path}"], cwd=REPO)


def prepare():
    data = blob(PR209, MODULE)
    if hashlib.sha256(data).hexdigest() != MODULE_SHA256:
        raise ValueError("Pinned public PR209 source mismatch")
    cache = HERE / ".cache"
    cache.mkdir(exist_ok=True)
    (cache / "evidence.mjs").write_bytes(data)
    # Preserve the original licence with the temporary public-source copy.
    (cache / "LICENSE").write_bytes(blob(PR209, "LICENSE"))
    print("PR209 public module SHA-256 verified; ignored cache prepared; network calls=0")


if __name__ == "__main__":
    prepare()
