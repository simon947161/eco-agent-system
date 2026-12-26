"""Earth-fixed solar geometry. Angles in degrees except internal trig."""

import argparse
import json
from datetime import UTC, date, datetime, timedelta
from math import asin, atan2, cos, degrees, fsum, hypot, radians, sin, tan
from zoneinfo import ZoneInfo

VERSION = "earth-sun/1.0"
SECOND = timedelta(seconds=1)
HORIZON = -0.833


def wrap(x):
    return (x + 180) % 360 - 180


def coordinates(lat, lon):
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("latitude ±90, longitude ±180")
    return lat, wrap(lon)


def normal(lat, lon):
    p, l = map(radians, coordinates(lat, lon))
    return cos(p) * cos(l), cos(p) * sin(l), sin(p)


def dot(a, b):
    return fsum(x * y for x, y in zip(a, b, strict=True))


def local_utc(wall, zone, fold=None):
    """Convert an IANA wall clock, rejecting gaps and unresolved folds."""
    if wall.tzinfo is not None or fold not in (None, 0, 1):
        raise ValueError("expected wall time and optional fold 0 or 1")
    z = ZoneInfo(zone)
    choices = set()
    for f in (0, 1) if fold is None else (fold,):
        t = wall.replace(tzinfo=z, fold=f).astimezone(UTC)
        if t.astimezone(z).replace(tzinfo=None) == wall:
            choices.add(t)
    if len(choices) != 1:
        raise ValueError("missing or ambiguous local time")
    return choices.pop()


def sun(t):
    if t.utcoffset() is None:
        raise ValueError("explicit UTC or offset required")
    t = t.astimezone(UTC)
    if not 1900 <= t.year <= 2100:
        raise ValueError("UTC range 1900–2100")
    T = (t - datetime(2000, 1, 1, 12, tzinfo=UTC)).total_seconds() / 3155760000
    L = radians((280.46646 + T * (36000.76983 + 0.0003032 * T)) % 360)
    M = radians(357.52911 + T * (35999.05029 - 0.0001537 * T))
    e = 0.016708634 - T * (0.000042037 + 0.0000001267 * T)
    C = radians(
        (1.914602 - T * (0.004817 + 0.000014 * T)) * sin(M)
        + (0.019993 - 0.000101 * T) * sin(2 * M)
        + 0.000289 * sin(3 * M)
    )
    w = radians(125.04 - 1934.136 * T)
    lam = L + C - radians(0.00569 + 0.00478 * sin(w))
    eps = radians(
        23
        + (26 + (21.448 - T * (46.815 + T * (0.00059 - 0.001813 * T))) / 60) / 60
        + 0.00256 * cos(w)
    )
    dec = degrees(asin(sin(eps) * sin(lam)))
    y = tan(eps / 2) ** 2
    eq = 4 * degrees(
        y * sin(2 * L)
        - 2 * e * sin(M)
        + 4 * e * y * sin(M) * cos(2 * L)
        - 0.5 * y * y * sin(4 * L)
        - 1.25 * e * e * sin(2 * M)
    )
    minutes = (
        t - t.replace(hour=0, minute=0, second=0, microsecond=0)
    ).total_seconds() / 60
    lon = wrap(180 - (minutes + eq) / 4)
    r = 1.000001018 * (1 - e * e) / (1 + e * cos(M + C))
    return dict(
        utc=t.isoformat(),
        declination_deg=dec,
        equation_min=eq,
        subsolar_deg=[dec, lon],
        sun_ecef=normal(dec, lon),
        distance_au=r,
        normal_toa_w_m2=1361 / r**2,
    )


def point(s, lat, lon):
    lat, lon = coordinates(lat, lon)
    n = normal(lat, lon)
    v = s["sun_ecef"]
    mu = max(-1.0, min(1.0, dot(n, v)))
    p, l = radians(lat), radians(lon)
    east = dot(v, (-sin(l), cos(l), 0))
    north = dot(v, (-sin(p) * cos(l), -sin(p) * sin(l), cos(p)))
    h = degrees(atan2(mu, hypot(east, north)))
    singular = abs(lat) == 90 or hypot(east, north) < 1e-12
    hour = wrap(lon - s["subsolar_deg"][1])
    phase = (
        "day"
        if mu > 1e-14
        else (
            "boundary"
            if abs(mu) <= 1e-14
            else (
                "civil"
                if h >= -6
                else "nautical" if h >= -12 else "astronomical" if h >= -18 else "night"
            )
        )
    )
    return dict(
        lat_deg=lat,
        lon_deg=lon,
        mu=mu,
        altitude_deg=h,
        zenith_deg=90 - h,
        azimuth_deg=None if singular else degrees(atan2(east, north)) % 360,
        azimuth_status="undefined" if singular else "ok",
        solar_hours=(12 + hour / 15) % 24,
        phase=phase,
        toa_w_m2=max(0.0, mu) * s["normal_toa_w_m2"],
    )


def terminator(s):
    """Orthonormal basis, plus rotation-driven direction at each sample."""
    d, l = map(radians, s["subsolar_deg"])
    a = (-sin(l), cos(l), 0)
    b = (-sin(d) * cos(l), -sin(d) * sin(l), cos(d))
    for k in range(0, 360, 10):
        u = radians(k)
        yield dict(
            ecef=[cos(u) * x + sin(u) * y for x, y in zip(a, b)],
            edge="tangent" if k in (90, 270) else "dusk" if cos(u) > 0 else "dawn",
        )


def daily(day, zone, lat, lon, step=300):
    """Integrate one contiguous civil day. Refine extrema before finding crossings."""
    z = ZoneInfo(zone)
    start, end = [
        datetime.combine(day + timedelta(days=i), datetime.min.time(), z).astimezone(
            UTC
        )
        for i in (0, 1)
    ]
    span = int((end - start).total_seconds())
    if span <= 0 or start.astimezone(z).date() != day:
        raise ValueError("skipped date")
    if not isinstance(step, int) or not 1 <= step <= 300:
        raise ValueError("step 1..300 seconds")
    n = normal(lat, lon)
    threshold = sin(radians(HORIZON))

    def value(x):
        s = sun(start + SECOND * x)
        m = dot(n, s["sun_ecef"])
        return m - threshold, max(0.0, m) * s["normal_toa_w_m2"]

    grid = list(range(0, span, step)) + [span]
    f, power = zip(*(value(x) for x in grid))
    energy = (
        fsum(
            (b - a) * (p + q) / 2
            for a, b, p, q in zip(grid, grid[1:], power, power[1:])
        )
        / 1e6
    )
    knots = list(zip(grid, f))
    # Include extrema near midnight as well as interior grazing events.
    for i in range(len(grid)):
        if i == 0 or i == len(grid) - 1:
            signs = (1, -1)
        elif (f[i] - f[i - 1]) * (f[i + 1] - f[i]) <= 0:
            signs = (1,) if f[i] >= f[i - 1] else (-1,)
        else:
            continue
        for sign in signs:
            a, b = grid[max(0, i - 1)], grid[min(len(grid) - 1, i + 1)]
            for _ in range(32):
                u, v = (2 * a + b) / 3, (a + 2 * b) / 3
                if sign * value(u)[0] < sign * value(v)[0]:
                    a = u
                else:
                    b = v
            knots.append(((a + b) / 2, value((a + b) / 2)[0]))
    knots.sort()
    events = []
    lit = 0.0
    for (a, x), (b, y) in zip(knots, knots[1:]):
        if (x > 0) == (y > 0):
            if x > 0:
                lit += b - a
            continue
        lo, hi = a, b
        while hi - lo > 0.001:
            mid = (lo + hi) / 2
            if (value(mid)[0] > 0) == (x > 0):
                lo = mid
            else:
                hi = mid
        root = a if x == 0 else b if y == 0 else (lo + hi) / 2
        lit += root - a if x > 0 else b - root
        if root < span:
            t = start + SECOND * root
            events.append(
                dict(
                    kind="rise" if y > 0 else "set",
                    utc=t.isoformat(),
                    local=t.astimezone(z).isoformat(),
                    utc_day_shift=(t.date() - day).days,
                )
            )
    kinds = [e["kind"] for e in events]
    state = (
        ("polar_day" if lit > 0 else "polar_night")
        if not events
        else ("normal" if kinds == ["rise", "set"] else "cross_boundary")
    )
    return dict(
        date=str(day),
        zone=zone,
        start_utc=start.isoformat(),
        seconds=span,
        status=state,
        events=events,
        daylight_s=lit,
        step_s=step,
        toa_mj_m2=energy,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("lat", type=float)
    parser.add_argument("lon", type=float)
    parser.add_argument("times", nargs="+", type=datetime.fromisoformat)
    parser.add_argument("--day", type=date.fromisoformat)
    parser.add_argument("--zone")
    args = parser.parse_args()
    if bool(args.day) != bool(args.zone):
        parser.error("supply --day and --zone together")
    out = dict(version=VERSION, frames=[])
    for instant in args.times:
        frame = sun(instant)
        frame.update(
            point=point(frame, args.lat, args.lon), terminator=list(terminator(frame))
        )
        out["frames"].append(frame)
    if args.day:
        out["daily"] = daily(args.day, args.zone, args.lat, args.lon)
    print(json.dumps(out, indent=2, allow_nan=False))
