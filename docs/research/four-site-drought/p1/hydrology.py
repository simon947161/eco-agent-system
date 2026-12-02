"""Official Geofabric intersections, downstream links and Water Data Online station series."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
import json
import gzip
from xml.etree import ElementTree as ET

from acquire_silo import SITES
from remote import digest, save_json

GEO="https://hosting.wsapi.cloud.bom.gov.au/arcgis/rest/services/ahgf/Geofabric_V3x_All_Products/MapServer"
SOS="https://www.bom.gov.au/waterdata/services"
NS="http://bom.gov.au/waterdata/services/"
GAUGES={"Dinner Plain":"224213","Batlow":"410059","Tumut":"410006","Wagga Wagga":"410001"}
ALT={"Batlow":"410106","Tumut":"410073"}


def read_url(url,limit=4_000_000):
    with urlopen(url,timeout=60) as response:
        data=response.read(limit+1)
    if len(data)>limit:
        raise ValueError(f"response exceeds {limit} bytes")
    return data, {"url":url,"retrieved_utc":datetime.now(timezone.utc).isoformat(),"sha256":digest(data),"bytes":len(data)}


def query(layer, **params):
    url=f"{GEO}/{layer}/query?"+urlencode(params)
    raw, rec=read_url(url)
    data=json.loads(raw)
    if "error" in data or data.get("exceededTransferLimit"):
        raise ValueError(f"incomplete Geofabric response {url} {data.get('error')}")
    return data,rec


def spatial(x,y):
    return dict(geometry=f"{x},{y}",geometryType="esriGeometryPoint",inSR=4326,spatialRel="esriSpatialRelIntersects")


def site_geometry(item):
    name,(lat,lon)=item
    geometry=spatial(lon,lat)
    result={"point":[lon,lat],"receipts":[]}
    for key,layer,out,precision in [
            ("region",13,"hydroid,rivregname,division",0.003),
            ("local",31,"hydroid,name,descrption,connodeid,netnodeid,nextdownid,albersarea",0.00005)]:
        d,rec=query(layer,**geometry,f="geojson",outFields=out,outSR=4326,maxAllowableOffset=precision,geometryPrecision=6)
        if len(d["features"])!=1:
            raise ValueError(f"Ambiguous point-in-polygon {name} {key}")
        result[key]=d["features"][0]; result["receipts"].append(rec)
    d,rec=query(49,**geometry,f="json",outFields="stationno,stnname,confidence,albersareakm2",returnGeometry="false")
    result["containing_station_catchments"]=[f["attributes"] for f in d["features"]]
    result["receipts"].append(rec)
    return name,result


def gauge_geometry(number):
    d,rec=query(2,f="geojson",where=f"stationno='{number}'",outFields="stationno,stnname,hydroid",outSR=4326)
    if len(d["features"])!=1:
        raise ValueError(f"missing or duplicate station {number}")
    feat=d["features"][0]; x,y=feat["geometry"]["coordinates"][:2]
    d,rec2=query(31,**spatial(x,y),f="json",outFields="hydroid,name,nextdownid",returnGeometry="false")
    return number,dict(feature=feat,cells=[f["attributes"] for f in d["features"]],receipts=[rec,rec2])


def downstream(sites,gauges):
    envelope=dict(geometry="147.1,-35.85,148.55,-34.75",geometryType="esriGeometryEnvelope",inSR=4326,
                  spatialRel="esriSpatialRelIntersects")
    result,rec=query(31,**envelope,f="json",returnIdsOnly="true")
    ids=sorted(result["objectIds"])
    links={}; receipts=[rec]
    for i in range(0,len(ids),200):
        d,r=query(31,objectIds=",".join(map(str,ids[i:i+200])),f="json",outFields="hydroid,nextdownid,name",returnGeometry="false")
        receipts.append(r)
        for f in d["features"]:
            attr=f["attributes"]; links[attr["hydroid"]]=[attr["nextdownid"],attr["name"]]
    traces={}
    for name in SITES:
        here=sites[name]["local"]["properties"]["hydroid"]
        path=[]
        while here in links and here not in path:
            path.append(here); here=links[here][0]
        traces[name]={"path":path,"terminal_id":here,"stop":"outside bounded NSW lookup or absent link",
                      "gauge_cells_on_path":[n for n,g in gauges.items() if any(c["hydroid"] in path for c in g["cells"])]}
    return {"nsw_routes":traces,"query_receipts":receipts,"queried_cells":len(links)}


def water_request(number,proc,variable):
    params=dict(service="SOS",version="2.0",request="GetObservation",
                featureOfInterest=NS+"stations/"+number,observedProperty=NS+"parameters/"+variable,
                procedure=NS+"tstypes/"+proc,temporalFilter="om:phenomenonTime,2026-08-26/2026-12-01")
    return SOS+"?"+urlencode(params)


def hydro(out):
    with ThreadPoolExecutor(max_workers=4) as pool:
        sites=dict(pool.map(site_geometry,SITES.items()))
        gauges=dict(pool.map(gauge_geometry,sorted(set(GAUGES.values()) | set(ALT.values()))))
    save_json(out/"drainage.json.gz",dict(sites=sites,gauges=gauges,network=downstream(sites,gauges)))
    requests={}
    # BoM WDO public series. Native WaterML is retained, including qualifiers, units and offsets.
    for n in gauges:
        url=water_request(n,"Pat4_C_B_1_DailyMean","Water Course Discharge")
        raw,rec=read_url(url)
        root=ET.fromstring(raw)
        rec["points"]=len(root.findall(".//{*}MeasurementTVP"))
        rec["error_texts"]=[e.text for e in root.findall(".//{*}ExceptionText")]
        target=out/("gauge-"+n+".xml.gz")
        if target.exists():
            raise FileExistsError(target)
        target.write_bytes(gzip.compress(raw,mtime=0))
        requests[n]=rec
    save_json(out/"water-sources.json",requests)
    print({k:v["points"] for k,v in requests.items()})


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True)
    out=p.parse_args().out;out.mkdir(parents=True,exist_ok=True)
    hydro(out)
