"""Offline synthetic example. One aligned cell/member per call, C and mm/month."""
from math import isfinite
from statistics import quantiles


def valid(pair):
    t, p = pair
    if any(x is None or not isfinite(x) for x in pair):
        return False
    if p < 0:
        raise ValueError("negative precipitation")
    return True


def detect(reference, member, mode):
    """Mappings keyed by unique (year, calendar month). Return all 120 flags."""
    if mode not in ("raw", "own"):
        raise ValueError("unknown threshold mode")
    history = reference if mode == "raw" else member
    flags = {}
    for month in range(1, 13):
        pairs = [history.get((y, month), (None, None)) for y in range(1979, 2015)]
        complete = all(valid(pair) for pair in pairs)
        if complete:
            t, p = zip(*pairs)
            hot = quantiles(t, n=10, method="inclusive")[8]
            dry = quantiles(p, n=10, method="inclusive")[0]
        for year in range(2015, 2025):
            key = year, month
            pair = member.get(key, (None, None))
            flags[key] = (pair[0] > hot and pair[1] < dry
                          if valid(pair) and complete else None)
    return flags


def summary(flags):
    values = [x for x in flags.values() if x is not None]
    return sum(values), len(values), sum(values) / len(values) if values else None
