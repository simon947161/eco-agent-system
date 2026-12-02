"""Audit seasonal snow-course dates and replay the open Aqueduct rain-gauge archive."""

from datetime import date, datetime, timedelta, timezone
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path
import re
from urllib.error import URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

SNOW_URL = "https://www.snowyhydro.com.au/generation/live-data/snow-depths/"
SNOW_FEED = "https://www.snowyhydro.com.au/wp-content/themes/snowyhydro/inc/getData.php"
EXPERIMENTAL = "https://www.snowyhydro.com.au/wp-content/uploads/pdfs/watrel/00003SD.pdf"
AMRF = "https://www.amrf.org.au/amrf-sites/"
COURSES = ("Deep Creek", "Three Mile Dam", "Spencers Creek")
TERN_SOURCE = ("https://dap.tern.org.au/thredds/dodsC/ecosystem_process/ozflux/SnowGum/2026_v3/"
               "L3/default/SnowGum_20240101T0030_to_20260604T0830_L3.nc")
TERN_QUERY = ("time[40752:1:40799],latitude,longitude,Precip.Precip[40752:1:40799][0][0],"
              "Precip_QCFlag.Precip_QCFlag[40752:1:40799][0][0]")
TERN_URL = TERN_SOURCE + ".ascii?" + quote(TERN_QUERY, safe=",.:" )
TERN_SHA = "e2a3ab2b5a522395b2705d6131396f49838a07bf6fd3319c23670f2f24f5f699"
TERN_META = "https://portal.tern.org.au/metadata/90a5399e-493b-4867-ad89-2429348f7618"
TERN_CREDIT = "Hovenden, M., Nicotra, A., Rose Dawson, H. & Brown, Z. (2025), Aqueduct SnowGum Flux Data Collection, TERN, doi:10.25901/a32x-6q10. CC BY 4.0. ClimateOS daily sum of 48 source intervals."


def source_dates(payload, today):
    """Only native dates of entries with a finite nonnegative source value are retained."""
    last = {}
    recognised = False
    for year in (today.year - 1, today.year):
        section = payload.get(str(year))
        if not isinstance(section, dict) or "snowyhydro" not in section:
            continue
        for row in section["snowyhydro"]["level"]:
            day = date.fromisoformat(row["-date"])
            if day.year != year or day > today:
                continue
            snow = row.get("snow", [])
            for reading in snow if isinstance(snow, list) else [snow]:
                if not isinstance(reading, dict) or reading.get("-name") not in COURSES:
                    continue
                recognised = True
                try:
                    v = float(reading["#text"])
                except (KeyError, TypeError, ValueError):
                    continue
                if not math.isfinite(v) or v < 0:
                    continue
                name = reading["-name"]
                last[name] = max(day.isoformat(), last.get(name, ""))
    if not recognised:
        raise ValueError("no recognised snow-course entries")
    return last


def archived_rain():
    raw = gzip.decompress(Path(__file__).with_name("snow-tern-aqueduct-rain.ascii.gz").read_bytes())
    if sha256(raw).hexdigest() != TERN_SHA:
        raise ValueError("TERN sample checksum mismatch")
    arrays = raw.decode("ascii").split("---------------------------------------------", 1)[1].strip()
    sections = {key: content for key, content in re.findall(
        r"(?:^|\n)(\w+)(?:\[\d+\])+\n([\s\S]*?)(?=\n\s*\n|$)", arrays)}
    times = [float(v) for v in sections["time"].split(",")]
    origin = datetime(1800, 1, 1)
    first = datetime(2026, 4, 29, 0, 30)
    if len(times) != 48 or any(abs((origin + timedelta(days=t) - first).total_seconds() - i*1800) > .001
                               for i, t in enumerate(times)):
        raise ValueError("incomplete half-hour time axis in frozen TERN sample")
    def column(key):
        rows = [line.split(", ") for line in sections[key].splitlines()]
        if [index for index, _ in rows] != [f"[{i}][0]" for i in range(48)]:
            raise ValueError("incomplete TERN variable axis")
        return [float(v) for _, v in rows]
    values, flags = column("Precip"), column("Precip_QCFlag")
    if any(flag != 0 for flag in flags) or not all(0 <= v <= 200 for v in values):
        raise ValueError("TERN rain requires 48 unfilled, valid gauge readings")
    station = {
        "id": "TERN:AU-Sno", "name": "Aqueduct Snow Gum", "sector": "valley",
        "lat": float(sections["latitude"]), "lon": float(sections["longitude"]),
        "provider": "TERN OzFlux · AMRF", "url": TERN_META, "licence": "CC BY 4.0",
        "attribution": TERN_CREDIT, "archiveOnly": True,
        "series": [{"metric": "rain", "unit": "mm", "sourceUrl": TERN_URL,
                    "aggregation": "48 half-hour CS701 gauge amounts summed, local standard day",
                    "timestampMeaning": "end of 24h interval; UTC+10 on this archive date",
                    "qualityPolicy": "all 48 Precip_QCFlag=0 and native 0–200 mm; no filling",
                    "archiveOnly": True, "sourceSha256": TERN_SHA, "attribution": TERN_CREDIT,
                    "records": [{"time": "2026-04-30T00:00:00+10:00", "value": round(sum(values), 6),
                                 "periodStart": "2026-04-29T00:00:00+10:00", "observationDate": "2026-04-29",
                                 "quality": "48/48 original half-hour intervals, QC=0"}]}]}
    return station


def collect(now):
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("time-aware acquisition clock required")
    today = now.astimezone(ZoneInfo("Australia/Sydney")).date()
    url = SNOW_FEED + "?" + urlencode({"yearA": today.year, "yearB": today.year - 1})
    source = {"url": url, "provider": "Snowy Hydro Limited", "bytes": 0}
    last, issue = {}, None
    try:
        with urlopen(Request(url, headers={"User-Agent": "ClimateOS snow-course date check"}), timeout=20) as res:
            raw = res.read(750_001)
        source["bytes"] = len(raw)
        if len(raw) > 750_000:
            raise ValueError("snow-course response exceeds bounded size")
        last = source_dates(json.loads(raw), today)
        source["sha256"] = sha256(raw).hexdigest()
    except (OSError, URLError, KeyError, TypeError, UnicodeError, ValueError) as exc:
        issue = str(exc)[:240]
        source["error"] = issue
    gaps = [{"name": n, "metric": "snow_depth", "reason": "人工雪线，公开图表可查。雪深序列转载许可待确认。",
             "status": "source_unavailable" if issue else "link_only",
             "sourceUrl": SNOW_URL, "lastPublishedDate": last.get(n)}
            for n in COURSES]
    gaps += [
        {"name": "Spencers (Research) 00003", "metric": "snow_depth", "status": "link_only",
         "reason": "邻近流域实验传感器；官方图表缺少可核验的精确测点、逐条数值与可转载条款。", "sourceUrl": EXPERIMENTAL},
        {"name": "Geehi / Aqueduct / Cruiser / Wrights (AMRF)", "metric": "snow_depth", "status": "link_only",
         "reason": "AMON 具备雪深探头，公开目录指引向团队索取下载。逐站雪深文件、质量码及再发布许可待核。", "sourceUrl": AMRF},
    ]
    return {"stations": [archived_rain()], "gaps": gaps, "status": "source_unavailable" if issue else "ok",
            "checkedAt": now.astimezone(timezone.utc).isoformat(), "sources": [source],
            "cost": {"requests": 1, "bytes": source["bytes"]}}
