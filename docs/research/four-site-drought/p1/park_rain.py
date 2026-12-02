"""Read official BoM gauge rain (source 0 only) from the open SILO station mirror."""
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from io import BytesIO
import math
import re
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

from remote import digest

BUCKET = "https://silo-open-data.s3.ap-southeast-2.amazonaws.com/"
MIRROR = "https://www.longpaddock.qld.gov.au/silo/about/mirror-data/"
CODES = "https://www.longpaddock.qld.gov.au/silo/about/about-data/"
LICENCE = "https://www.longpaddock.qld.gov.au/silo/about/access-data/"
CATALOGUE = "https://www.longpaddock.qld.gov.au/cgi-bin/silo/PatchedPointDataset.php?format=near&station=72141&radius=120"
PROJECT_REPORT = "https://www.snowyhydro.com.au/wp-content/uploads/2026/06/Environmental_Groundwater_Report_Novmber_2025-February_2026.pdf#page=7"
WINDOW = "BoM 当地钟表时间名义 09:00 结束的前一观测日；保留原标签，镜像未给出逐次准确观测时刻。"
# Catalogue coordinates identify the instrument, not a town centroid or a model grid cell.
SITES = {
    "72161": ("Cabramurra SMHEA AWS", -35.9371, 148.3779, 1482.4, "北部高原"),
    "72162": ("Khancoban AWS", -36.2304, 148.1405, 339.3, "西缘山麓"),
    "72043": ("Tumbarumba Post Office", -35.7780, 148.0122, 645.0, "西北山麓"),
    "71041": ("Thredbo Village", -36.5031, 148.3038, 1380.0, "山谷"),
    "71032": ("Thredbo AWS", -36.4917, 148.2859, 1957.0, "高山山脊"),
    "72150": ("Wagga Wagga AMO", -35.1583, 147.4575, 212.0, "原四地附近·平原"),
    "72141": ("Yarrangobilly Caves", -35.7250, 148.4916, 980.0, "北部山谷"),
    "71010": ("Kiandra Chalet", -35.8833, 148.5000, 1395.0, "北部高原"),
    "71031": ("Island Bend", -36.3333, 148.4833, 1275.0, "山谷"),
    "71034": ("Guthega Power Station", -36.3517, 148.4125, 1340.0, "山谷"),
    "71072": ("Perisher Valley Ski Centre", -36.4033, 148.4104, 1735.0, "高山谷地（旧站）"),
}


def read_url(url, limit, etag=None):
    headers = {"If-Match": etag} if etag else {}
    with urlopen(Request(url, headers=headers), timeout=25) as response:
        raw = response.read(limit + 1)
        if len(raw) > limit:
            raise ValueError("public mirror response exceeded byte cap")
        if etag and response.headers.get("ETag") != etag:
            raise ValueError("public mirror object revision changed")
        return raw


def archive_chain(files, first):
    # Each file is cumulative since its anchor, not a complete time series.
    if not files:
        raise ValueError("no recent SILO station archive published")
    latest = max(files)
    if latest < first:
        raise ValueError("latest SILO station archive predates review window")
    chain = [files[latest]]
    while chain[-1]["anchor"] >= first:
        anchor = chain[-1]["anchor"]
        if anchor >= chain[-1]["stamp"] or anchor not in files:
            raise ValueError("unresolved SILO cumulative-update chain")
        chain.append(files[anchor])
    return chain[::-1]


def archives(district, first, now):
    files, listings = {}, []
    # Only months that can contain the 10-day window or its newer delivery.
    months = sorted({first.strftime("%Y%m"), now.astimezone(timezone(timedelta(hours=10))).strftime("%Y%m")})
    for month in months:
        prefix = "Official/PPD_mirror/" + district + "_" + month
        u = BUCKET + "?" + urlencode({"list-type": 2, "prefix": prefix, "max-keys": 100})
        raw = read_url(u, 100_000)
        listings.append({"url":u,"bytes":len(raw),"sha256":digest(raw)})
        xml = ElementTree.fromstring(raw)
        if xml.findtext("{*}IsTruncated") != "false":
            raise ValueError("incomplete SILO archive listing")
        for e in xml.findall("{*}Contents"):
            key = e.findtext("{*}Key")
            match = re.fullmatch(r"Official/PPD_mirror/"+district+r"_(\d{8})_(\d{8})\.zip", key)
            if not match:
                continue
            published = e.findtext("{*}LastModified")
            if datetime.fromisoformat(published.replace("Z","+00:00")) > now:
                continue
            stamp, anchor = (datetime.strptime(s,"%Y%m%d").date() for s in match.groups())
            if stamp in files:
                raise ValueError("ambiguous mirror date")
            files[stamp] = {"url":BUCKET+key,"bytes":int(e.findtext("{*}Size")),"etag":e.findtext("{*}ETag"),
                            "published":published,"stamp":stamp,"anchor":anchor}
    return archive_chain(files,first),listings


def decode(member, station, expected_anchor, first, last):
    lines = member.decode("ascii").splitlines()
    if not lines or lines[0].strip() != station+"_"+expected_anchor.strftime("%Y%m%d"):
        raise ValueError("station/anchor mismatch in mirror member")
    rows = {}
    for line in lines[1:]:
        if len(line)<36 or line[:6].strip()!=station:
            raise ValueError("invalid fixed-width station record")
        day=date(int(line[6:10]),int(line[10:12]),int(line[12:14]))
        if first<=day<=last:
            if day in rows:
                raise ValueError("duplicate station date")
            value,code=float(line[28:34]),int(line[34:36])
            if code==0 and (not math.isfinite(value) or value<0):
                raise ValueError("invalid observed rainfall")
            rows[day] = {"time":str(day),"value":value if code==0 else None,
                         "quality":"BoM 实测 · 来源码 0" if code==0 else f"剔除非观测来源码 {code}",
                         "sourceCode":code,"rawRainField":line[28:36]}
    return rows


def district_records(district, numbers, first, last, now):
    rows = {no:{} for no in numbers}
    chain, listings = archives(district,first,now)
    receipts = []
    for archive in chain:
        if not 0 < archive["bytes"] <= 8_000_000:
            raise ValueError("station archive exceeds 8 MB bounded transfer")
        raw = read_url(archive["url"],archive["bytes"],archive["etag"])
        if len(raw)!=archive["bytes"]:
            raise ValueError("incomplete station archive")
        hashes = {}
        with ZipFile(BytesIO(raw)) as z:
            for no in numbers:
                if no not in z.namelist():
                    continue
                if z.getinfo(no).file_size>2_000_000:
                    raise ValueError("station member exceeds 2 MB")
                member = z.read(no)
                hashes[no] = digest(member)
                for day, row in decode(member,no,archive["anchor"],first,last).items():
                    rows[no][day] = dict(row,archive=archive["url"])
        receipts.append(dict(url=archive["url"],etag=archive["etag"],published=archive["published"],
                             bytes=len(raw),sha256=digest(raw),memberSha256=hashes))
    return rows,receipts,listings


def collect(now):
    if now.tzinfo is None:
        raise ValueError("aware timestamp required")
    last = now.astimezone(timezone(timedelta(hours=10))).date()-timedelta(days=1)
    first = last-timedelta(days=9)
    stations,gaps,sources,listings=[],[],[],[]
    for district in ("71","72"):
        numbers = [n for n in SITES if n.startswith(district)]
        try:
            rows,receipts,requests=district_records(district,numbers,first,last,now)
        except (OSError, ValueError, RuntimeError, KeyError, ElementTree.ParseError, BadZipFile) as exc:
            for no in numbers:
                gaps.append(dict(id="BOM-"+no.zfill(6),name=SITES[no][0],sector=SITES[no][4],
                                 metric="rain",reason="雨量镜像读取或核验失败："+str(exc)[:180],sourceUrl=MIRROR,url=MIRROR))
            continue
        sources.extend(receipts)
        listings.extend(requests)
        for no in numbers:
            name,lat,lon,elev,sector = SITES[no]
            records = [rows[no].get(first+timedelta(days=i),dict(time=str(first+timedelta(days=i)),
                       value=None,sourceCode=None,quality="镜像未提供当日站记录")) for i in range(10)]
            counts = dict(Counter(str(r["sourceCode"]) for r in records))
            source_url = receipts[-1]["url"]
            if not any(r["value"] is not None for r in records):
                gaps.append(dict(id="BOM-"+no.zfill(6),name=name,lat=lat,lon=lon,sector=sector,metric="rain",
                                 reason="本窗口无来源码 0 的官方雨量观测。",sourceCounts=counts,
                                 sourceUrl=source_url,url=source_url,metadataUrl=CATALOGUE))
                continue
            series = {"metric":"rain","unit":"mm","timeBasis":"BoM 站点当地观测日",
                      "window":WINDOW,"records":records,"sourceUrl":source_url,"sourceCounts":counts,
                      "method":"仪器点观测，经 SILO 站点镜像交付，仅收录来源码 0"}
            stations.append(dict(id="BOM-"+no.zfill(6),name=name,lat=lat,lon=lon,elevationM=elev,sector=sector,
                                 provider="BoM 雨量站（经 SILO 站点镜像）",url=CATALOGUE,
                                 metadataUrl=CATALOGUE,series=[series]))
    for name,sector in [("Tantangara construction AWS","北部高原"),("Lobs Hole construction AWS","北部山谷")]:
        gaps.append(dict(name=name,sector=sector,metric="rain",sourceUrl=PROJECT_REPORT,url=PROJECT_REPORT,
                         reason="官方报告确认 FGJV 现场雨量站；已公开月图，未核得可再发布的逐日仪器资料。"))
    return dict(stations=stations,gaps=gaps,sources=sources,catalogue=CATALOGUE,listings=listings,
                period=[str(first),str(last)],licence="CC BY 4.0",licenceUrl=LICENCE,
                flagsUrl=CODES,attribution="Queensland Government SILO, station rainfall supplied by BoM; selected source code 0",
                independence="站点实测可能参与 SILO 网格插值；同址两者的一致性并非独立验证。")
