"""Test mapped adjacency in both directions without inventing a downstream reach."""
import argparse
import gzip
import json
from pathlib import Path
from hydrology import query
from remote import save_json


def main(source,out):
    topo=json.loads(gzip.decompress(source.read_bytes()))
    targets={name:v["local"]["properties"]["hydroid"] for name,v in topo["sites"].items()}
    lookup={};receipts=[];paths={}
    for number,v in topo["gauges"].items():
        if len(v["cells"])!=1:continue
        first=v["cells"][0]["hydroid"];path=[];node=first
        # Short reverse test near the town gauges. Basin-scale routing is outside this test.
        while node and node not in path and len(path)<8:
            path.append(node)
            if node not in lookup:
                d,r=query(31,where=f"hydroid={int(node)}",outFields="hydroid,nextdownid,name",returnGeometry="false",f="json")
                receipts.append(r)
                if len(d["features"])!=1:break
                lookup[node]=d["features"][0]["attributes"]
            node=lookup[node]["nextdownid"]
        paths[number]=dict(path=path,mapped_sites_downstream=[n for n,k in targets.items() if k in path])
    save_json(out/"gauge-links.json.gz",dict(paths=paths,edges=lookup,receipts=receipts))
    print({k:v["mapped_sites_downstream"] for k,v in paths.items()})


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);args=p.parse_args()
    main(args.out/"drainage.json.gz",args.out)
