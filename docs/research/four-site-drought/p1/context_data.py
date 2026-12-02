"""Public static landscape samples, hourly ERA5 covariates and the SILO GeoTIFF demo."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import gzip
import json
from math import atan, cos, degrees, floor, hypot, radians
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np
import rasterio
from rasterio.warp import transform
from rasterio.windows import Window

from acquire_silo import SITES
from remote import save_json, digest
from hydrology import read_url

SILO_TIFF="https://silo-open-data.s3.ap-southeast-2.amazonaws.com/Official/monthly/monthly_rain/2026/202611.monthly_rain.tif"
CLAY="https://data.tern.org.au/model-derived/slga/NationalMaps/SoilAndLandscapeGrid/CLY/v1/CLY_000_005_EV_N_P_AU_NAT_C_20140801.tif"
FIRE="https://di-daa.img.arcgis.com/arcgis/rest/services/Land_and_vegetation/Fires_Forest_2016_21_Burn_Frequency/ImageServer"
ARCHIVE="https://archive-api.open-meteo.com/v1/archive"


def raster_metadata(ds):
    return dict(crs=ds.crs.to_string() if ds.crs else None,resolution=list(ds.res),nodata=ds.nodata,
                dtype=ds.dtypes[0],size=[ds.width,ds.height],bounds=list(ds.bounds),affine=list(ds.transform)[:6],
                scales=list(ds.scales),offsets=list(ds.offsets))


def subset(url,lat,lon,slope=False):
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif",
                      GDAL_HTTP_CONNECTTIMEOUT="8",GDAL_HTTP_TIMEOUT="18",GDAL_HTTP_MAX_RETRY="0"):
        with rasterio.open("/vsicurl/"+url) as ds:
            x,y=transform("EPSG:4326",ds.crs,[lon],[lat]); r,c=ds.index(x[0],y[0])
            arr=ds.read(1,window=Window(c-1,r-1,3,3),masked=True)
            result={"url":url, "pixel": [r,c],"metadata":raster_metadata(ds),
                    "raw_3x3":arr.astype(float).filled(np.nan).tolist()}
            result["raw_3x3"]=[[float(x) if np.isfinite(x) else None for x in row] for row in result["raw_3x3"]]
            if slope and not np.ma.getmaskarray(arr).any():
                z=arr.astype(float)
                dx=(z[1,2]-z[1,0])/(2*ds.res[0]*111320*cos(radians(lat)))
                dy=(z[2,1]-z[0,1])/(2*ds.res[1]*111132)
                result["slope_degrees"]=round(degrees(atan(hypot(dx,dy))),2)
            return result


def site_context(item):
    name,(lat,lon)=item; s=f"S{abs(floor(lat)):02d}"; e=f"E{floor(lon):03d}"
    tile=f"Copernicus_DSM_COG_10_{s}_00_{e}_00_DEM"
    wc=f"S{abs(3*floor(lat/3)):02d}E{3*floor(lon/3):03d}"
    urls={"dem":f"https://copernicus-dem-30m.s3.amazonaws.com/{tile}/{tile}.tif",
          "worldcover":f"https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{wc}_Map.tif",
          "clay":CLAY}
    result={}
    for key,url in urls.items():
        try:
            result[key]=subset(url,lat,lon,key=="dem")
        except Exception as err:
            result[key]={"url":url,"error":str(err)[:600]}
    args=dict(geometry=json.dumps({"x":lon,"y":lat,"spatialReference":{"wkid":4326}}),
              geometryType="esriGeometryPoint",returnGeometry="false",returnCatalogItems="false",f="json")
    fireurl=FIRE+"/identify?"+urlencode(args)
    try:
        raw,rec=read_url(fireurl)
        result["forest_fire_2016_21"]={"response":json.loads(raw),"source":rec}
    except Exception as err:
        result["forest_fire_2016_21"]={"url":fireurl,"error":str(err)}
    return name,result


def hourly(item,model="era5"):
    name,(lat,lon)=item
    fields="precipitation,snowfall,snow_depth,temperature_2m" if model=="era5" else "snow_depth"
    url=ARCHIVE+"?"+urlencode(dict(latitude=lat,longitude=lon,models=model,timezone="GMT",
                                  start_date="2026-08-26",end_date="2026-11-30",hourly=fields))
    try:
        raw,rec=read_url(url,1_000_000)
        payload=json.loads(raw)
        assert payload["utc_offset_seconds"]==0 and "hourly" in payload
        return name,dict(source=rec,payload=raw.decode())
    except Exception as err:
        return name,dict(url=url,error=str(err))


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);p.add_argument("--part",choices=["static","hourly","snow","tile"],required=True)
    args=p.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    if args.part=="tile":
        d,rec=read_url(SILO_TIFF,1_000_000)
        path=args.out/"202611.monthly_rain.tif"
        if path.exists():raise FileExistsError(path)
        path.write_bytes(d)
        with rasterio.open(path) as ds:
            meta=raster_metadata(ds); print(meta)
        save_json(args.out/"tile.json",dict(source=rec,metadata=meta,variable="monthly_rain",units="mm",
                  period="2026-11",attribution="Queensland Government SILO; CC BY 4.0",licence="https://creativecommons.org/licenses/by/4.0/"))
    else:
        with ThreadPoolExecutor(max_workers=4 if args.part=="static" else 2) as pool:
            reader=site_context if args.part=="static" else hourly
            if args.part=="snow":
                from functools import partial
                reader=partial(hourly,model="era5_land")
            result=dict(pool.map(reader,SITES.items()))
        save_json(args.out/(args.part+".json.gz"),result)
        print({n:([k for k,v in val.items() if "error" in v] if args.part=="static" else val.get("error","ok")) for n,val in result.items()})
