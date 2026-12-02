"""Read a declared, locally licensed research TIFF. Never fetch or publish it."""
import argparse
import json
from pathlib import Path
import rasterio
from rasterio.warp import transform
from remote import digest

REQUIRED=("variable","units","period","attribution","licence","source","metadata")


def inspect(path,meta,sites):
    if any(not meta.get(k) for k in REQUIRED) or not meta["source"].get("sha256"):
        raise ValueError("incomplete provenance or licence")
    if digest(path.read_bytes())!=meta["source"]["sha256"]:raise ValueError("TIFF hash mismatch")
    with rasterio.open(path) as ds:
        declared=meta["metadata"]
        if (ds.count!=1 or not ds.crs or ds.nodata is None or ds.crs.to_string()!=declared.get("crs")
                or list(ds.res)!=declared.get("resolution") or ds.nodata!=declared.get("nodata")
                or list(ds.transform)[:6]!=declared.get("affine")):
            raise ValueError("CRS, grid, band or nodata mismatch")
        values={}
        for name,(y,x) in sites.items():
            x1,y1=transform("EPSG:4326",ds.crs,[x],[y])
            r,c=ds.index(x1[0],y1[0])
            if not (0<=r<ds.height and 0<=c<ds.width):raise ValueError("site outside raster")
            raw=next(ds.sample([(x1[0],y1[0])],masked=True))[0]
            values[name]=None if getattr(raw,"mask",False) else float(raw)*ds.scales[0]+ds.offsets[0]
        return values


if __name__=="__main__":
    from acquire_silo import SITES
    p=argparse.ArgumentParser();p.add_argument("tiff",type=Path);p.add_argument("metadata",type=Path)
    args=p.parse_args();print(inspect(args.tiff,json.loads(args.metadata.read_text()),SITES))
