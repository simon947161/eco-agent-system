"""Static checks for the private offline deliverable. No script execution."""
import base64
import re
import sys
from pathlib import Path
import daylight


def check(ok,why):
    if not ok:
        raise ValueError(why)


def verify(source):
    raw,assets=daylight.validate(source)
    page=(daylight.LOCAL/daylight.NAME).read_text(encoding="utf8")
    scripts=lambda s: re.findall(r"<script>(.*?)</script>",s,re.S)
    before,after=scripts(raw),scripts(page)
    check(len(before)==2 and len(after)==3 and before==after[:2],"original app changed")
    check((daylight.LOCAL/"maps.json").read_bytes()==assets.encode(),"maps")
    embedded=re.search(r"atob\('([a-zA-Z0-9+/=]+)'\)",after[-1])
    check(embedded and base64.b64decode(embedded[1],validate=True)==daylight.scene().encode(),"scene")
    check("connect-src 'none'" in page and "orbitOpen" in after[2],"controls")
    check("window.leAssets" in daylight.scene() and "parent.leAssets" in daylight.scene(),"map bridge")
    print("verified: archive, preview, original scripts, maps, embedded scene and offline policy")


if __name__=="__main__":
    verify(Path(sys.argv[1]))
