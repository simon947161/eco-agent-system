"""Freeze full-polygon memberships and exact Geofabric point queries; map coordinates in WGS84."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
from regional_geography import inside, rings

ROOT=Path(__file__).resolve().parent
REGIONS="https://hosting.wsapi.cloud.bom.gov.au/arcgis/rest/services/ahgf/Geofabric_V3x_All_Products/MapServer/13/query"
ORIGINAL={"Dinner Plain":(-37.023,147.241),"Wagga Wagga":(-35.1082,147.3598),
          "Tumut":(-35.3002,148.2251),"Batlow":(-35.5199,148.1472)}


def build(cache, observations=None):
    geo=json.loads((ROOT/"regional-geography.json").read_bytes())
    areas={}
    for key in ("park","lga"):
        raw=(cache/(key+".geojson")).read_bytes()
        if sha256(raw).hexdigest()!=geo["sources"][key]["sha256"]:
            raise ValueError("boundary fingerprint differs: "+key)
        areas[key]=rings(json.loads(raw)["features"][0]["geometry"])
    coords={s["name"]:(s["lat"],s["lon"]) for s in geo["sites"]}
    coords.update(ORIGINAL)
    if observations:
        for station in json.loads(observations.read_bytes())["stations"]:
            coords[station["id"]]=(station["lat"],station["lon"])
    def locate(item):
        name,(y,x)=item
        uri=REGIONS+"?"+urlencode(dict(geometry=f"{x},{y}",geometryType="esriGeometryPoint",inSR=4326,
                          spatialRel="esriSpatialRelIntersects",returnGeometry="false",f="json",outFields="hydroid,rivregname,division"))
        path=cache/("river-region-"+sha256(uri.encode()).hexdigest()[:16]+".json")
        if not path.exists():
            with urlopen(uri,timeout=30) as resp:
                raw=resp.read(50_001)
            if len(raw)>50_000 or "features" not in json.loads(raw):
                raise ValueError("region lookup failed for "+name)
            path.write_bytes(raw)
        raw=path.read_bytes()
        props=[v["attributes"] for v in json.loads(raw)["features"]]
        return name,dict(lat=y,lon=x,inPark=inside(x,y,areas["park"]),inLga=inside(x,y,areas["lga"]),
                         regions=props,query=uri,sha256=sha256(raw).hexdigest())
    with ThreadPoolExecutor(5) as pool:
        positions=dict(pool.map(locate,coords.items()))
    return dict(schema=1,crs="EPSG:4326",regionSource=REGIONS,positions=positions)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--observations",type=Path)
    a=parser.parse_args()
    result=build(a.cache,a.observations)
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(len(result["positions"]),"positions checked")
