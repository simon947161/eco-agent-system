"""Second-source soil and 2020–25 burn extents. NoData stays unknown."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote, urlencode
import json
from acquire_silo import SITES
from hydrology import read_url
from remote import save_json


def record(url):
    raw,receipt=read_url(url,2_000_000)
    return json.loads(raw),receipt


def main(out):
    item,meta=record("https://www.arcgis.com/sharing/rest/content/items/8f7e2ae98cdd40feacfc06e001615243?f=json")
    base=quote(item["url"],safe=":/")
    service,_=record(base+"?f=json")
    layers=[v for v in service["layers"] if v["name"]=="Other States"]
    if len(layers)!=1:raise ValueError("VIC/NSW layer not uniquely identified")
    layer=layers[0]["id"]
    def site(item):
        name,(y,x)=item
        soilurl="https://rest.isric.org/soilgrids/v2.0/properties/query?"+urlencode(
            [("lon",x),("lat",y),("property","clay"),("depth","0-5cm"),("value","mean"),("value","Q0.05"),("value","Q0.95")])
        burnurl=base+f"/{layer}/query?"+urlencode(dict(f="json",geometry=f"{x},{y}",geometryType="esriGeometryPoint",inSR=4326,
                       spatialRel="esriSpatialRelIntersects",returnGeometry="false",outFields="*"))
        data={}
        for key,url in [("soil",soilurl),("fires",burnurl)]:
            try:
                body,rec=record(url)
                if "error" in body or body.get("exceededTransferLimit"):raise ValueError(str(body.get("error","truncated")))
                data[key]=dict(response=body.get("properties",{}).get("layers") if key=="soil" else
                               [f["attributes"] for f in body["features"]],source=rec)
            except Exception as exc:data[key]=dict(url=url,error=str(exc))
        return name,data
    with ThreadPoolExecutor(4) as pool: rows=dict(pool.map(site,SITES.items()))
    save_json(out/"land-history-se-aus.json.gz",{"item":meta,"catalogue":item["title"],"layer":layers[0],"sites":rows})
    print({n:[v["soil"].get("response"),len(v["fires"].get("response",[]))] for n,v in rows.items()})


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);main(p.parse_args().out)
