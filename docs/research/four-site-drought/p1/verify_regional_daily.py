"""Independently replay packed SILO values and compare raw archived ERA5 messages."""
import argparse
import base64
import gzip
import json
from pathlib import Path
from regional_daily import REGISTER, ERA, digest
from silo_daily import VARIABLES, value_fields


def check(data, geo):
    sites = geo["sites"]
    names = {p["name"] for p in sites}
    assert len(sites)==len(names)==27
    assert set(data["siloGrid"])==set(data["eraGrid"])==names
    assert data["registerSha256"]==digest(REGISTER.read_bytes().replace(b"\r\n", b"\n"))
    assert data["status"] in ("ok","retained")
    assert len(data["eraSources"])==4
    assert set(data["dates"])=={d for d in [data["latest"],data["common"]] if d}
    rows, paired = {},set()
    for i,record in enumerate(data["eraSources"]):
        raw = gzip.decompress(base64.b64decode(record["gzipBase64"],validate=True))
        assert digest(raw)==record["sha256"]
        batch = json.loads(raw)
        group = sites[8*i:8*i+8]
        assert len(batch)==len(group)
        for site,part in zip(group,batch):
            n = site["name"]
            assert n not in rows and data["eraGrid"][n]==[part["latitude"],part["longitude"]]
            rows[n] = part
            valid = {d for j,d in enumerate(part["daily"]["time"]) if all(part["daily"][ERA[k][0]][j] is not None for k in ("daily_rain","et_short_crop"))}
            paired = valid if len(rows)==1 else paired & valid
    assert data["common"]==max(paired,default=None)
    count = valid_silo = valid_era = 0
    for d,day in data["dates"].items():
        assert set(day)==names
        for n,item in day.items():
            assert set(item["silo"])==set(VARIABLES) and set(item["era5"])==set(ERA)
            for key,(value,flag,packed) in item["silo"].items():
                assert (value,flag)==value_fields(packed,data["siloSources"][d[:4]][key]["native"])
                valid_silo += value is not None
            for key,(field,_) in ERA.items():
                part = rows[n]["daily"]
                original = part[field][part["time"].index(d)]
                expected = round(original*10,5) if key=="vp_deficit" and original is not None else original
                assert item["era5"][key]==expected
                valid_era += expected is not None
            count+=1
    print("verified",count,"point-dates;",valid_silo,"SILO and",valid_era,"ERA5 values; nulls preserved")


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("receipt",type=Path)
    args=ap.parse_args()
    check(json.loads(args.receipt.read_bytes()),json.loads(REGISTER.read_bytes()))
