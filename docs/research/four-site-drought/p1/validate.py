"""Offline release check. Print a machine-readable receipt; no changes to inputs."""
import importlib.metadata
import json
import platform
import subprocess
import sys
import tempfile
from datetime import datetime,timezone
from pathlib import Path
from xml.etree import ElementTree as ET
from remote import ROOT, digest


def run(args,cwd=ROOT):
    result=subprocess.run([sys.executable,*args],cwd=cwd,encoding="utf-8",capture_output=True,check=True)
    return (result.stdout+result.stderr).strip()


if __name__=="__main__":
    with tempfile.TemporaryDirectory() as tmp:
        out=Path(tmp); generated=out/"diagnostics.json"
        run(["replay.py","--output",str(generated)])
        assert json.loads(generated.read_bytes())==json.loads((ROOT/"results/diagnostics.json").read_bytes())
        run(["figures.py","--results",str(out)])
        artifacts={}
        for path in (ROOT/"results").glob("*.svg"):
            ET.parse(path)
            assert (out/path.name).read_bytes()==path.read_bytes()
            artifacts[path.name]=digest(path.read_bytes())
    tests={}
    for label,root,pattern in [("P1",ROOT,"test_pilot.py"),("P0",ROOT.parent,"test_diagnose.py")]:
        tests[label]=run(["-m","unittest","discover","-s",".","-p",pattern,"-v"],cwd=root)
    extra={"diagnostics.json":digest((ROOT/"results/diagnostics.json").read_bytes()),
           "daily-cost.json":digest((ROOT/"results/daily-cost.json").read_bytes())}
    print(json.dumps(dict(timestamp_utc=datetime.now(timezone.utc).isoformat(),python=platform.python_version(),
        versions={k:importlib.metadata.version(k) for k in ("numpy","h5py","rasterio","Pillow")},
        tests=tests,input_manifest_sha256=digest((ROOT/"inputs.sha256.json").read_bytes()),
        outputs={**artifacts,**extra},result="pass"),indent=2))
