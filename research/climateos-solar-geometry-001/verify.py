"""Generate independent fixtures with --refresh, otherwise replay offline."""

import csv
import sys
from datetime import UTC, date, datetime, timedelta
from math import degrees
from zoneinfo import ZoneInfo
from pathlib import Path

from solar import daily, point, sun, wrap

CN = "Asia/Shanghai"
AU = "Australia/Sydney"
SITES = {
    "Harbin": (45.8, 126.5, CN),
    "Sanya": (18.3, 109.5, CN),
    "Cooma": (-36.235, 149.125, AU),
    "Tumut": (-35.30, 148.22, AU),
    "Wagga Wagga": (-35.11, 147.37, AU),
    "Dinner Plain": (-37.02, 147.24, "Australia/Melbourne"),
}
DAYS = ["03-21", "06-21", "09-23", "12-22"]
HERE = Path(__file__).parent


def reference(lat, lon, start, t):
    import ephem

    assert ephem.__version__ == "4.2"
    o = ephem.Observer()
    o.lat, o.lon = str(lat), str(lon)
    o.pressure = 0
    o.horizon = "-0:49:58.8"
    o.date = t.astimezone(UTC).replace(tzinfo=None)
    body = ephem.Sun(o)
    values = [degrees(body.alt), degrees(body.az)]
    o.date = start.astimezone(UTC).replace(tzinfo=None)
    for fn in (o.next_rising, o.next_setting):
        event = fn(ephem.Sun(), use_center=True).datetime().replace(tzinfo=UTC)
        values.append((event - start.astimezone(UTC)).total_seconds())
    return values


def run(refresh=False):
    table = HERE / "comparison.csv"
    if not refresh:
        with table.open() as src:
            old = iter(list(csv.DictReader(src)))
    rows, season = [], []
    for name, (lat, lon, zone) in SITES.items():
        for md in (["01-01"] if zone == CN else []) + DAYS:
            d = date.fromisoformat("2027-" + md)
            start = datetime.combine(d, datetime.min.time(), ZoneInfo(zone))
            t = (start + timedelta(hours=10)).astimezone(UTC)
            s = sun(t)
            p = point(s, lat, lon)
            a = daily(d, zone, lat, lon)
            assert a["status"] == "normal"
            fine = daily(d, zone, lat, lon, 60)
            rise, setting = a["events"]
            vals = [p["altitude_deg"], p["azimuth_deg"]] + [
                (
                    datetime.fromisoformat(e["utc"]) - start.astimezone(UTC)
                ).total_seconds()
                for e in a["events"]
            ]
            refs = reference(lat, lon, start, t) if refresh else None
            for j, (key, tol) in enumerate(
                zip(("alt_deg", "az_deg", "rise_s", "set_s"), (0.5, 0.5, 300, 300))
            ):
                inputs = [name, str(lat), str(lon), zone, str(d), t.isoformat(), key]
                if refresh:
                    ref = refs[j]
                else:
                    row = next(old)
                    assert list(row.values())[:7] == inputs
                    ref = float(row["reference"])
                delta = vals[j] - ref
                if j == 1:
                    delta = wrap(delta)
                rows.append(
                    inputs
                    + [
                        vals[j],
                        ref,
                        delta,
                        tol,
                        "PASS" if abs(delta) <= tol else "FAIL",
                    ]
                )
            season.append(
                [
                    name,
                    d,
                    rise["local"],
                    setting["local"],
                    a["daylight_s"],
                    p["altitude_deg"],
                    p["azimuth_deg"],
                    a["toa_mj_m2"],
                    fine["toa_mj_m2"],
                    a["toa_mj_m2"] - fine["toa_mj_m2"],
                ]
            )
    if refresh:
        for file, header, data in [
            (
                table,
                "site lat lon zone date utc_10_local metric computed reference residual tolerance result",
                rows,
            ),
            (
                HERE / "seasons.csv",
                "site date rise set daylight_s alt10_deg az10_deg MJ300 MJ60 delta_MJ",
                season,
            ),
        ]:
            with file.open("w", newline="") as out:
                w = csv.writer(out, lineterminator="\n")
                w.writerow(header.split())
                w.writerows(data)
    else:
        assert next(old, None) is None
    for key in ("alt_deg", "az_deg", "rise_s", "set_s"):
        group = [r for r in rows if r[6] == key]
        print(
            key,
            len(group),
            "max_abs",
            max(abs(r[-3]) for r in group),
            "limit",
            group[0][-2],
        )
    print("max_abs_MJ_300_minus_60", max(abs(r[-1]) for r in season))
    failed = [r for r in rows if r[-1] != "PASS"]
    print(len(rows), "comparisons,", len(failed), "failures")
    if failed:
        raise AssertionError(failed)


if __name__ == "__main__":
    run(sys.argv[1:] == ["--refresh"])
