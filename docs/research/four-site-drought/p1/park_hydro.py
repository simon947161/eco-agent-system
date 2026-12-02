"""Daily BoM Water Data Online station measurements, with owner and interval checks."""
import base64
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, time, timedelta, timezone
import gzip
import hashlib
from http.client import HTTPException
import json
import math
from urllib.parse import urlencode
from urllib.request import urlopen
from xml.etree import ElementTree as ET

API = "https://www.bom.gov.au/waterdata/services"
NS = "http://bom.gov.au/waterdata/services/"
HREF = "{http://www.w3.org/1999/xlink}href"
NIL = "{http://www.w3.org/2001/XMLSchema-instance}nil"
AEST = timezone(timedelta(hours=10))
DAY = timedelta(days=1)
OWNER = "© State of NSW (Department of Planning and Environment – Water)"
LICENCE = "https://www.bom.gov.au/waterdata/wiski-web-public/copyright.htm"
FIELDS = "station_no,station_name,station_longname,station_latitude,station_longitude,site_no"

# Human-readable labels retain the official names in the registry receipt.
# Each reference uses the WDO station-number AND a checked unique w00077 site.
STATIONS = {
    "572031": ("Long Plain · Peppercorn Fire Trail", -35.57505665, 148.58256468, "北端", ("rain",)),
    "572028": ("Upper Goobarragandra · Broken Cart Road", -35.47520803, 148.59569343, "北端", ("rain",)),
    "410088": ("Goodradigbee River · Brindabella", -35.4192, 148.7327, "北端", ("flow",)),
    "41000261": ("Goobarragandra River · Mac’s Crossing", -35.41826315, 148.43570689, "北端", ("rain","flow")),
    "401014": ("Tooma River · Pinegrove", -36.04153056, 148.05349444, "西缘", ("rain","flow")),
    "401012": ("Murray River · Biggara", -36.3192, 148.0519, "西缘", ("rain","flow")),
    "222016": ("Pinch River · The Barry Way", -36.792, 148.4045, "山谷", ("flow",)),
    "222023": ("Snowy River · Willis", -36.8882, 148.4209, "山谷", ("rain","flow")),
}
TYPES = {
    "rain": ("Rainfall", "Pat2_C_B_1_DailyTot09", "mm", "mm", "ConstPrec"),
    "flow": ("Water Course Discharge", "Pat4_C_B_1_DailyMean", "cumec", "m³/s", "ConstSucc"),
}
QUALITY = {"10":"A · best available","90":"B · compromised","110":"C · estimate",
           "130":"no rainfall","140":"E · quality unknown","210":"F · missing or incorrect"}
EXCLUSIONS = [
    "Nungar Creek 41000204 的公开日均流量目录止于 1997-02-11；Jacobs Ladder 222015 止于 2003-03-31。",
    "Yarrangobilly 410010 本次 SOS 日流量目录为空。Geehi Airstrip CS033 属 Snowy Hydro，其 WDO 许可另定。",
    "Geehi Reservoir 401560 与 Jounama 410094 各有同号多供方；本接入不混用同号序列。"
]


def registry_url(numbers):
    return API+"?"+urlencode(dict(service="kisters",type="queryServices",request="getStationList",
        datasource=0,format="json",station_no=",".join(numbers),returnfields=FIELDS))


def water_url(number,metric,start,end):
    variable,proc,*_ = TYPES[metric]
    return API+"?"+urlencode(dict(service="SOS",version="2.0",request="GetObservation",
        featureOfInterest=NS+"stations/"+number,observedProperty=NS+"parameters/"+variable,
        procedure=NS+"tstypes/"+proc,temporalFilter=f"om:phenomenonTime,{start}/{end}"))


def read(url,limit=96_000):
    with urlopen(url,timeout=25) as response:
        raw=response.read(limit+1)
    if len(raw)>limit:
        raise ValueError("source exceeded per-request byte budget")
    return raw


def proof(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                gzipBase64=base64.b64encode(gzip.compress(raw,mtime=0)).decode())


def station_rows(raw):
    fields,*records=json.loads(raw)
    if fields!=FIELDS.split(","):
        raise ValueError("unexpected KISTERS register fields")
    return [dict(zip(fields,row,strict=True)) for row in records]


def verify_owner(number,rows):
    matches=[row for row in rows if row["station_no"]==number]
    if len(matches)!=1 or matches[0]["site_no"]!="w00077-"+number:
        raise ValueError(f"{number}: absent, ambiguous, or changed data owner")
    row=matches[0]
    _,lat,lon,_,_=STATIONS[number]
    if max(abs(float(row["station_latitude"])-lat),abs(float(row["station_longitude"])-lon))>.00001:
        raise ValueError(f"{number}: WDO station coordinates changed")
    return row["station_longname"]


def decode(raw,number,metric,now):
    variable,proc,native,_,interp=TYPES[metric]
    root=ET.fromstring(raw)
    observations=root.findall(".//{*}OM_Observation")
    if not observations and root.tag.endswith("GetObservationResponse"):
        return []
    if len(observations)!=1:
        raise ValueError("expected exactly one SOS observation; "+str(root.findtext(".//{*}ExceptionText",""))[:120])
    obs=observations[0]
    for tag,expected in (("procedure",NS+"tstypes/"+proc),("observedProperty",NS+"parameters/"+variable),
                         ("featureOfInterest",NS+"stations/"+number)):
        node=obs.find("{*}"+tag)
        if node is None or node.get(HREF)!=expected:
            raise ValueError("unexpected WaterML "+tag)
    default=obs.find(".//{*}DefaultTVPMeasurementMetadata")
    if default is None or default.find("{*}uom").get("code")!=native or not default.find("{*}interpolationType").get(HREF,"").endswith("/"+interp):
        raise ValueError("unexpected WaterML unit or interval")
    fallback=default.find("{*}qualifier")
    result=[]
    for tvp in obs.findall(".//{*}MeasurementTVP"):
        stamp=datetime.fromisoformat(tvp.findtext("{*}time"))
        if stamp.utcoffset()!=timedelta(hours=10) or stamp.time()!=time(9 if metric=="rain" else 0):
            raise ValueError("unexpected daily timestamp")
        if result and stamp<=datetime.fromisoformat(result[-1]["time"]):
            raise ValueError("duplicate or unordered daily timestamp")
        begin,end=(stamp-DAY,stamp) if metric=="rain" else (stamp,stamp+DAY)
        if end>now:
            continue
        point_unit=tvp.find(".//{*}uom")
        point_interval=tvp.find(".//{*}interpolationType")
        if (point_unit is not None and point_unit.get("code")!=native) or (point_interval is not None and not point_interval.get(HREF,"").endswith("/"+interp)):
            raise ValueError("per-point unit/interval changed")
        q=tvp.find(".//{*}qualifier")
        if q is None:
            q=fallback
        quality=q.get(HREF,"").rsplit("/",1)[-1] if q is not None else None
        node=tvp.find("{*}value")
        if node is None:
            raise ValueError("absent value element")
        value=None if node.get(NIL)=="true" else float(node.text)
        if value is not None and (not math.isfinite(value) or value<0 or quality=="130" and (value!=0 or metric!="rain")):
            raise ValueError("invalid gauge value")
        if quality=="210":
            value=None
        result.append(dict(time=stamp.isoformat(),start=begin.isoformat(),end=end.isoformat(),
                           value=value,quality=quality,qualityMeaning=QUALITY.get(quality,"unspecified")))
    return result


def collect(now):
    if now.utcoffset() is None:
        raise ValueError("as-of timestamp needs a timezone")
    today=now.astimezone(AEST).date()
    start=today-10*DAY
    catalogue_url=registry_url(STATIONS)
    stations=[]; gaps=[]; catalogue={}
    rows=[]
    try:
        raw=read(catalogue_url)
        catalogue=proof(raw)
        rows=station_rows(raw)
    except (OSError,HTTPException,ValueError) as exc:
        gaps.append("WDO station registry: "+str(exc)[:240])
    jobs=[]
    for number,(name,lat,lon,sector,metrics) in STATIONS.items():
        item=dict(id=number,name=name,lat=lat,lon=lon,sector=sector,provider="BoM WDO · NSW DPE–Water",url=registry_url([number]),
                  attribution=OWNER,licence=LICENCE,series=[])
        stations.append(item)
        try:
            item["officialName"]=verify_owner(number,rows)
            jobs.extend((item,metric) for metric in metrics)
        except ValueError as exc:
            gaps.append(str(exc))
    def fetch(job):
        item,metric=job
        source=water_url(item["id"],metric,start,today+DAY)
        series=dict(metric=metric,unit=TYPES[metric][3],nativeUnit=TYPES[metric][2],sourceUrl=source,records=[],
                    interval="24 h ending at 09:00 +10:00" if metric=="rain" else "24 h starting at 00:00 +10:00")
        try:
            raw=read(source)
            series["raw"]=proof(raw)
            series["records"]=decode(raw,item["id"],metric,now)
            if any(not start<=date.fromisoformat(r["time"][:10])<=today for r in series["records"]):
                raise ValueError("out-of-window WaterML response")
            series["status"]="ok" if any(r["value"] is not None for r in series["records"]) else "no_valid_records"
        except (OSError,HTTPException,ValueError,TypeError,AttributeError,ET.ParseError) as exc:
            series.update(records=[],status="unavailable",error=str(exc)[:240])
        return item,series
    with ThreadPoolExecutor(max_workers=3) as pool:
        for item,series in pool.map(fetch,jobs):
            item["series"].append(series)
            if series["status"]!="ok":
                gaps.append(item["id"]+" "+series["metric"]+" "+series.get("error",series["status"]))
    return dict(stations=stations,gaps=gaps,exclusions=EXCLUSIONS,checkedAt=now.isoformat(),
                dateWindow=dict(start=str(start),end=str(today)),registryUrl=catalogue_url,registry=catalogue)


def unpack(entry):
    raw=gzip.decompress(base64.b64decode(entry["gzipBase64"],validate=True))
    if len(raw)!=entry["bytes"] or hashlib.sha256(raw).hexdigest()!=entry["sha256"]:
        raise ValueError("WDO receipt mismatch")
    return raw


def verify(batch):
    """Recompute registry and all successful series from the archived public bytes."""
    if [s["id"] for s in batch["stations"]]!=list(STATIONS):
        raise ValueError("incomplete WDO station register")
    rows=station_rows(unpack(batch["registry"])) if batch["registry"] else []
    for item in batch["stations"]:
        n=item["id"]
        _,lat,lon,_,metrics=STATIONS[n]
        if [item["lat"],item["lon"]]!=[lat,lon]:
            raise ValueError("WDO gauge position mismatch")
        if item["series"]:
            if verify_owner(n,rows)!=item["officialName"] or [q["metric"] for q in item["series"]]!=list(metrics):
                raise ValueError("WDO station series identity mismatch")
        for q in item["series"]:
            if q["status"] in ("ok","no_valid_records"):
                recovered=decode(unpack(q["raw"]),n,q["metric"],datetime.fromisoformat(batch["checkedAt"]))
                if recovered!=q["records"] or q["unit"]!=TYPES[q["metric"]][3]:
                    raise ValueError("WDO replay differs")
                if any(r["value"] is not None for r in recovered)!=(q["status"]=="ok"):
                    raise ValueError("WDO series status mismatch")
            elif q["status"]!="unavailable" or q["records"]:
                raise ValueError("failed source supplied values")
