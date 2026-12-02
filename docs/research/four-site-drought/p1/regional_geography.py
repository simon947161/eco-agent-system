"""Build the point register and display outlines from official public NSW/GA layers."""
import argparse
import hashlib
import json
import math
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

TOWNS = "Cooma|Bombala|Berridale|Jindabyne|Bredbo|Cathcart|Delegate|Bibbenluke|Michelago|Nimmitabel|Numeralla|East Jindabyne|Dalgety|Adaminaby|Kalkite|Old Adaminaby|Anglers Reach".split("|")
VILLAGES = "Thredbo|Perisher Valley|Smiggin Holes|Guthega|Charlotte Pass".split("|")
PARK = "Kiandra|Yarrangobilly Caves|Mount Kosciuszko|The Pilot|Mount Jagungal".split("|")
NAMES = TOWNS + VILLAGES + PARK
GA = "https://services.ga.gov.au/gis/rest/services/Composite_Gazetteer_of_Australia/MapServer/0"
LAYERS = {
    "names": (GA, dict(where="UPPER(name) IN (" + ",".join("'"+n.upper()+"'" for n in NAMES + ["Charlottes Pass","Thredbo Village","Smiggins Holes"]) + ")", geometry="147.8,-37.23,149.9,-35.25", inSR=4326, geometryType="esriGeometryEnvelope", spatialRel="esriSpatialRelIntersects", outFields="id,name,feature,category,authority,supply_date,auth_id")),
    "park": ("https://mapprod3.environment.nsw.gov.au/arcgis/rest/services/EDP/Estate/MapServer/0", dict(where="RES_NO='N0018'", outFields="OBJECTID,NAME,RES_NO")),
    "lga": ("https://maps.six.nsw.gov.au/arcgis/rest/services/public/NSW_Administrative_Boundaries/MapServer/1", dict(where="lganame='SNOWY MONARO REGIONAL'", outFields="rid,lganame")),
}


def rings(geometry):
    return [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]


def in_ring(x, y, ring):
    inside = False
    for (x1,y1),(x2,y2) in zip(ring, ring[1:]):
        if (y1 > y) != (y2 > y) and x < x1 + (y-y1)*(x2-x1)/(y2-y1):
            inside = not inside
    return inside


def inside(x, y, polygons):
    return any(in_ring(x,y,p[0]) and not any(in_ring(x,y,h) for h in p[1:]) for p in polygons)


def simplify(points, tol=.001):
    x,y = points[0]
    dx,dy = points[-1][0]-x,points[-1][1]-y
    length = dx*dx + dy*dy
    top, index = 0,0
    for i, (u,v) in enumerate(points[1:-1],1):
        t = max(0,min(1,((u-x)*dx+(v-y)*dy)/length)) if length else 0
        distance = math.hypot(u-x-t*dx,v-y-t*dy)
        if distance > top:
            top,index = distance,i
    if top <= tol:
        return [points[0],points[-1]]
    return simplify(points[:index+1],tol)[:-1] + simplify(points[index:],tol)


def build(cache):
    data, sources = {}, {}
    for key, (service, params) in LAYERS.items():
        uri = service+"/query?"+urlencode(dict(f="geojson",outSR=4326,returnGeometry="true",**params))
        path = cache/(key+".geojson")
        if not path.exists():
            with urlopen(uri,timeout=90) as response:
                raw = response.read(12_000_001)
            if len(raw)>12_000_000 or not json.loads(raw).get("features"):
                raise ValueError("invalid public geography response")
            path.write_bytes(raw)
        raw = path.read_bytes()
        sources[key] = dict(layer=service,sha256=hashlib.sha256(raw).hexdigest(),query=uri)
        data[key] = json.loads(raw)["features"]
    areas = {k:rings(data[k][0]["geometry"]) for k in ["lga","park"] if len(data[k])==1}
    points = []
    rank = ["POPULATION CENTRE","LOCALITY","MOUNTAIN","CAVE"]
    for name in NAMES:
        matches = [f for f in data["names"] if f["properties"]["name"] == name and f["properties"]["feature"] in rank]
        best = min(matches,key=lambda f:rank.index(f["properties"]["feature"]))
        if sum(f["properties"]["feature"] == best["properties"]["feature"] for f in matches) != 1:
            raise ValueError("ambiguous gazetteer selection: "+name)
        x,y = best["geometry"]["coordinates"]
        p = best["properties"]
        points.append(dict(name=name,kind="town" if name in TOWNS else "alpine" if name in VILLAGES else "park",
                           lat=round(y,6),lon=round(x,6),id=p["id"],feature=p["feature"],
                           inLga=inside(x,y,areas["lga"]),inPark=inside(x,y,areas["park"])))
    assert all(p["inLga"] for p in points if p["kind"]=="town")
    assert all(p["inPark"] for p in points if p["kind"]=="park")
    outlines = {}
    for key, polys in areas.items():
        outlines[key] = []
        for poly in polys:
            exterior,*holes = [simplify(r) for r in poly]
            if len(exterior)>=4:
                outlines[key].append([[[round(x,5),round(y,5)] for x,y in r] for r in [exterior]+holes if len(r)>=4])
    return dict(schema=1,crs="EPSG:4326",sources=sources,sites=points,outlines=outlines,
                displayToleranceDegrees=.001,scope="Snowy Monaro EMPLAN p.6; five additional named park locations. Membership tested on original polygons including holes.")


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("cache",type=Path)
    ap.add_argument("output",type=Path)
    args=ap.parse_args()
    args.cache.mkdir(exist_ok=True,parents=True)
    args.output.write_text(json.dumps(build(args.cache),ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
