"""Synthetic CPU arithmetic only. Neither upstream model is implemented."""
from datetime import datetime, timezone
from math import isfinite, isclose


def average(values, fractions):
    if not values or len(values) != len(fractions):
        raise ValueError("incomplete support")
    if any(x is None or not isfinite(x) for x in [*values, *fractions]):
        raise ValueError("missing")
    if min(fractions) < 0 or not isclose(sum(fractions), 1):
        raise ValueError("invalid fractions")
    return sum(x*w for x, w in zip(values, fractions))


def rain(depth, unit):
    if unit != "mm/day" or depth is None or not isfinite(depth) or depth < 0:
        raise ValueError("rain")
    return [depth] * 4


def weather(rows, weights):
    """Rows of (temperature, unit, init, valid) for one synthetic cell."""
    if not rows or len({r[1:] for r in rows}) != 1:
        raise ValueError("mixed metadata")
    _, unit, start, end = rows[0]
    if unit != "degC" or any(not isinstance(t, datetime) or t.tzinfo != timezone.utc
                             for t in (start, end)) or end <= start:
        raise ValueError("invalid metadata")
    values = [r[0] for r in rows]
    mean = average(values, weights)
    def quantile(q):
        s = 0
        for x, w in sorted(zip(values, weights)):
            s += w
            if s >= q:
                return x
    return mean, tuple(quantile(q) for q in (.1, .5, .9))
