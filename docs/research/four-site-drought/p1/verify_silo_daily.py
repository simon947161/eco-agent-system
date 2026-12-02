"""Check the SILO daily artifact against its native integers and the supplied ERA5 evidence."""
import argparse
from datetime import date, datetime
import json
from pathlib import Path

from silo_daily import SITES, UNITS, VARIABLES, closed_label, comparison, era_input, value_fields


def verify(batch, live):
    rows, cutoff, era = era_input(live)
    def check(condition, message):
        if not condition:
            raise ValueError(message)
    check(batch["schema"] == 1 and batch["status"] == "ok", "not a fresh successful acquisition")
    check(batch["units"] == UNITS and batch["eraSource"] == era, "unit or ERA5 evidence mismatch")
    ceiling = closed_label(datetime.fromisoformat(batch["retrievedAt"]))
    latest = date.fromisoformat(batch["latest"])
    common = date.fromisoformat(batch["common"]) if batch["common"] else None
    check(latest <= ceiling and (common is None or common <= min(latest,cutoff)), "date alignment")
    check(set(batch["dates"]) == {str(d) for d in [latest,common] if d}, "date set")
    check(batch["nativeCellQualityCode"] is None, "no native cell source-code band")
    for label, sites in batch["dates"].items():
        totals = [0,0,0]
        day = date.fromisoformat(label)
        sources = batch["sources"][str(day.year)]
        check(set(sites) == set(SITES) and set(sources) == set(VARIABLES), "station or variable set")
        for name, (lat,lon) in SITES.items():
            check(set(sites[name]) == set(VARIABLES), "missing variable")
            for var, c in sites[name].items():
                src = sources[var]
                check(src["native"]["units"] == UNITS[var] and src["etag"] and src["url"].endswith(f"/{day.year}.{var}.nc"), "source metadata")
                y,x = src["centres"][name]
                check(max(abs(y-lat),abs(x-lon)) <= .02501, "cell centre")
                check(value_fields(c["raw"],src["native"]) == (c["silo"],c["siloFlag"]), "packed SILO value/flag")
                check(comparison(var,name,day,rows,cutoff) == (c["era5"],c["eraFlag"]), "ERA5 value/flag")
                totals[0] += c["silo"] is not None
                totals[1] += c["eraFlag"] == "era5_reanalysis"
                totals[2] += c["eraFlag"] == "daily_max_different_definition"
        print(label, "SILO valid / comparable ERA5 / definition-sensitive VPD:", *totals)
    for year in batch["sources"].values():
        for src in year.values():
            check(src["requested_ranges"] <= 15 and src["transferred_bytes"] <= 200_000, "per-file cap")


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch",required=True,type=Path)
    parser.add_argument("--live",required=True,type=Path)
    args=parser.parse_args()
    verify(json.loads(args.batch.read_text(encoding="utf-8")),json.loads(args.live.read_text(encoding="utf-8")))
