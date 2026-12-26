"""Recompute the public manifest, optionally compare it to local-only media."""
import argparse
import hashlib
import json
from pathlib import Path


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition,reason):
    if not condition:
        raise ValueError(reason)


def main(local):
    proof=json.loads(Path("evidence.json").read_bytes())
    files=proof["artifacts"]
    expected={"scene.json","bench720.png","bench1080.png","twilight.mp4"}
    expected.update(f"frame{i:03d}.png" for i in range(120))
    require(set(files)==expected and len(set(files.values()))==124,"outputs")
    for value in files.values():
        require(len(value)==64 and len(bytes.fromhex(value))==32,"digest")
    sources=proof["sources"]
    require(set(sources)=={"engine.py","limits.py","jobs.json","browser_job.py","earth-v2.html",
                           "render.py","movie.py","encode.html"},"source inventory")
    for name,value in sources.items():
        require(sha(Path(name))==value,name)
    soak=proof["soak"]
    require(soak["engine_sha"]==sources["engine.py"] and soak["state"]=="VALIDATED"
            and soak["elapsed_s"]>=3600 and soak["iterations"]==120,"soak record")
    if local:
        for name,value in files.items():
            require(sha(Path("local")/name)==value,name)
        require(sha(Path("local/Living_Earth_Daylight_Upgrade_R2.html"))==proof["upgrade"],"upgrade")
    print("source bytes OK / artifact records OK / local bytes", "OK" if local else "not checked")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--local",action="store_true")
    main(parser.parse_args().local)
