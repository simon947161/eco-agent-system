"""Rebuild three static research figures from frozen inputs. No dashboard runtime."""
import argparse
import base64
import io
import json
from html import escape
from pathlib import Path
from math import cos,radians
import numpy as np
import rasterio
from rasterio.windows import Window
from PIL import Image
from replay import RAW,read
from acquire_silo import SITES

BLUE="#215987"; OCHRE="#b45d18"; TEAL="#28765d"; DARK="#152a3a"; MUTED="#496477"


def label(x,y,words,size=14,color=DARK,bold=False):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{escape(str(words))}</text>'


def dot(x,y):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="4.5" fill="#c22837" stroke="white" stroke-width="1.7"/>'


def finish(path,w,h,items):
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Arial,sans-serif"><rect width="100%" height="100%" fill="white"/>'+''.join(items)+'</svg>',encoding="utf-8")


def panel(result,path):
    a=[label(25,33,"Rainfall across the frozen four-site diagnostic",24,bold=True),label(25,60,"SILO (teal) and ERA5 (blue); window totals in mm to 25 Nov 2026. Same date labels; day boundaries differ.")]
    for i,(name,site) in enumerate(result["sites"].items()):
        x,y=25+i%2*427,105+i//2*153
        a.append(label(x,y,name,19,bold=True))
        for j,days in enumerate(("84","28")):
            v=site["windows"][days]["daily_rain"]; yy=y+16+53*j
            a.append(label(x,yy+14,days+" d",14))
            for k,(value,color) in enumerate([(v["silo_sum"],TEAL),(v["era_sum"],BLUE)]):
                width=value*.83
                a.append(f'<rect x="{x+42}" y="{yy+k*19}" width="{width:.2f}" height="11" fill="{color}"/>')
                a.append(label(x+48+width,yy+k*19+10,f"{value:.1f}",12))
    a.append(label(25,408,"Attribution: Queensland Government SILO; Open-Meteo / Copernicus ERA5. The same 84 and 28 dates enter both totals.",12,MUTED))
    finish(path,890,430,a)


def rings(geom):
    return geom["coordinates"] if geom["type"]=="Polygon" else [ring for poly in geom["coordinates"] for ring in poly]


def catchments(result,path):
    sites=read(RAW/"drainage.json.gz")["sites"]
    a=[label(25,34,"Catchments containing the four P0 coordinates",24,bold=True),
       label(25,58,"BoM Geofabric v3.3 contracted catchments. North is up. Each inset has its own extent; red dot = P0 point.")]
    for i,(name,s) in enumerate(sites.items()):
        x,y=25+i%2*420,86+i//2*253
        geom=s["local"]["geometry"]; points=[pt for ring in rings(geom) for pt in ring]
        lon,lat=s["point"]; k=cos(radians(lat))
        lx=min(p[0] for p in points); ux=max(p[0] for p in points);ly=min(p[1] for p in points);uy=max(p[1] for p in points)
        scale=min(340/((ux-lx)*k),144/(uy-ly))
        def xy(lon,lat):return x+14+(lon-lx)*k*scale,y+171-(lat-ly)*scale
        a.append(label(x,y+12,name+"  /  "+("VIC" if name=="Dinner Plain" else "NSW"),17,bold=True))
        d=""
        for ring in rings(geom):
            coords=[xy(*p[:2]) for p in ring]
            d+="M"+" L".join(f"{px:.2f},{py:.2f}" for px,py in coords)+" Z "
        a.append(f'<path d="{d}" fill="#cee3d8" fill-rule="evenodd" stroke="{TEAL}" stroke-width="1.4"/>')
        a.append(dot(*xy(lon,lat)))
        a.append(label(x,y+193,s["local"]["properties"]["name"].title()+"  |  ID "+str(s["local"]["properties"]["hydroid"]),14))
        a.append(label(x,y+214,s["region"]["properties"]["rivregname"].title()+"  |  "+f"{lat:.4f}, {lon:.4f}",13,MUTED))
        bar=scale/111.2
        a.append(f'<path d="M{x+290},{y+155} h{bar:.2f}" stroke="{DARK}" stroke-width="2"/>');a.append(label(x+290,y+147,"1 km",11))
    a.append(label(25,603,"Geometry generalised for display. Commonwealth of Australia (Bureau of Meteorology), Geofabric CC BY 4.0.",12,MUTED))
    finish(path,870,625,a)


def overlay(path):
    data=read(RAW/"tile.json"); colors=["#f7f4de","#dcdfb8","#b4d4b7","#82bfb3","#4a9cb1","#35749c","#344878"]
    thresholds=[20,40,60,80,100,150]
    with rasterio.open(RAW/"202611.monthly_rain.tif") as ds:
        top,left=ds.index(146.70,-34.76);bottom,right=ds.index(148.72,-37.33)
        win=Window(left,top,right-left+1,bottom-top+1); arr=ds.read(1,window=win,masked=True); T=ds.window_transform(win)
        indexed=np.digitize(arr.data,thresholds)
        rgb=np.asarray([[int(c[i:i+2],16) for i in (1,3,5)] for c in colors],dtype="uint8")[indexed]
        rgb[np.ma.getmaskarray(arr)]=[190,190,190]
        buf=io.BytesIO();Image.fromarray(rgb).save(buf,format="PNG"); pic=base64.b64encode(buf.getvalue()).decode()
        west,north=T.c,T.f; east=west+arr.shape[1]*T.a;south=north+arr.shape[0]*T.e
    x0,y0=55,94; h=422; w=h*(east-west)*cos(radians((north+south)/2))/(north-south)
    a=[label(25,35,"November 2026 monthly rainfall",24,bold=True),label(25,61,"Actual SILO grid with frozen P0 sampling locations. Geographic coordinates; north is up."),
       f'<image x="{x0}" y="{y0}" width="{w:.3f}" height="{h}" preserveAspectRatio="none" image-rendering="pixelated" href="data:image/png;base64,{pic}"/>']
    for name,(y,x) in SITES.items():
        xx=x0+(x-west)/(east-west)*w; yy=y0+(north-y)/(north-south)*h
        a.append(dot(xx,yy));a.append(label(xx+7,yy+1,name,13,bold=True))
    a.extend([label(x0,y0-5,f"{north:.3f}°",11),label(x0,y0+h+18,f"{west:.3f}°E",11),label(x0+w-43,y0+h+18,f"{east:.3f}°E",11),label(452,110,"Monthly total (mm)",16,bold=True)])
    for j,(c,legend) in enumerate(zip(colors,["<20","20–<40","40–<60","60–<80","80–<100","100–<150","150 or more"])):
        a.append(f'<rect x="454" y="{130+29*j}" width="22" height="15" fill="{c}"/>');a.append(label(486,142+29*j,legend,13))
    a.extend([label(452,369,"EPSG:4326  /  0.05° cells",13),label(452,393,"NoData = −32767 (grey)",13),label(25,565,"Source: Queensland Government SILO, CC BY 4.0. See sample/tile.json for the original TIFF checksum and dates.",12,MUTED)])
    finish(path,775,585,a)


def regions(path):
    topo=read(RAW/"drainage.json.gz")
    west,east,south,north=146.6,148.9,-37.8,-34.65
    width=316; height=525; left=45; top=85
    def xy(x,y):return left+width*(x-west)/(east-west),top+height*(north-y)/(north-south)
    a=[label(25,36,"Two river regions, four sampling coordinates",23,bold=True),
       label(25,61,"Geofabric river regions and gauging nodes. Same map extent for all locations."),
       f'<defs><clipPath id="map"><rect x="{left}" y="{top}" width="{width}" height="{height}"/></clipPath></defs>',
       f'<rect x="{left}" y="{top}" width="{width}" height="{height}" fill="#edece6"/>','<g clip-path="url(#map)">']
    seen=set()
    for name,s in topo["sites"].items():
        reg=s["region"]; key=reg["properties"]["hydroid"]
        if key in seen:continue
        seen.add(key); d=""
        for ring in rings(reg["geometry"]):
            d+="M"+" L".join("%.2f,%.2f"%xy(*pt[:2]) for pt in ring)+" Z "
        color="#c3dce3" if name=="Dinner Plain" else "#cce2be"
        a.append(f'<path d="{d}" fill="{color}" fill-rule="evenodd" stroke="#647777" stroke-width="0.8"/>')
    for n in ("224213","410059","410006","410001"):
        x,y=xy(*topo["gauges"][n]["feature"]["geometry"]["coordinates"][:2])
        a.append(f'<rect x="{x-5:.1f}" y="{y-5:.1f}" width="10" height="10" stroke="#312165" stroke-width="2" fill="none"/>')
    for name,s in topo["sites"].items():
        x,y=xy(*s["point"]);a.extend([dot(x,y),label(x+8,y-7,name,12,bold=True)])
    a.extend(['</g>',label(400,125,"River reporting regions",17,bold=True)])
    for i,(color,words) in enumerate([("#cce2be","Murrumbidgee River"),("#c3dce3","Mitchell–Thomson Rivers"),("#edece6","Other / outside selected regions")]):
        y=147+i*28;a.append(f'<rect x="400" y="{y}" width="20" height="12" fill="{color}"/>');a.append(label(432,y+12,words))
    a.append(label(400,280,"Gauge used with each weather point",16,bold=True))
    for i,(n,words) in enumerate([("224213","Dargo River / Lower Dargo Rd"),("410059","Gilmore Creek / Gilmore"),("410006","Tumut River / Tumut"),("410001","Murrumbidgee / Wagga Wagga")]):
        a.append(label(400,314+29*i,n+"   "+words,13))
    a.extend([label(400,467,"Red circle: P0 point. Open square: gauge.",13),label(400,491,"Town points and gauges can overlap at this scale.",12),
              label(45,636,"Commonwealth of Australia (Bureau of Meteorology), Geofabric v3.3. North up. Display cut to pilot extent.",12,MUTED)])
    finish(path,800,662,a)


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--results",type=Path,required=True); folder=p.parse_args().results
    d=read(folder/"diagnostics.json");panel(d,folder/"four-site-panel.svg");catchments(d,folder/"catchments.svg");overlay(folder/"rain-overlay.svg")
    regions(folder/"river-regions.svg")
