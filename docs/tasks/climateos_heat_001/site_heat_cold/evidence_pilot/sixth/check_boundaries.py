"""Small counterchecks on copies of the published five-row window."""
import argparse
from copy import deepcopy
from datetime import datetime, timedelta
from pathlib import Path
from unittest import TestCase

from replay import article_rows, rinse_window


def check(rows):
    test = TestCase()
    actual = rinse_window(rows)
    test.assertEqual(actual["integrated_intervals"], 4)
    test.assertEqual(round(sum(actual["interval_return_estimates_L"]), 3), 23.799)
    test.assertEqual(actual["exclusive_clean_water_supply_samples"], 0)
    test.assertEqual(actual["exclusive_pre_rinse_and_drain_samples"], 5)

    # A second open return path makes the two adjoining volumes unassignable.
    split = deepcopy(rows)
    split[2]["return_recovery_water"] = "True"
    test.assertEqual(rinse_window(split)["interval_return_estimates_L"][1:3], [None, None])
    test.assertEqual(rinse_window(split)["integrated_duration_s"], 4)

    # An open clean-water valve alone cannot identify how much clean water was drawn.
    split = deepcopy(rows)
    split[2]["supply_clean_water"] = "True"
    test.assertEqual(rinse_window(split)["exclusive_clean_water_supply_samples"], 0)
    split[2]["supply_pre_rinse"] = "False"
    test.assertEqual(rinse_window(split)["exclusive_clean_water_supply_samples"], 1)
    split[2]["supply_pump"] = "False"
    test.assertEqual(rinse_window(split)["exclusive_clean_water_supply_samples"], 0)

    # Never bridge a missing observation or extrapolate a final sampling interval.
    gap = deepcopy(rows)
    for row in gap[2:]:
        t = datetime.fromisoformat(row["timestamp"]) + timedelta(seconds=2)
        row["timestamp"] = t.isoformat(sep=" ")
    test.assertEqual(rinse_window(gap)["integrated_intervals"], 3)
    test.assertEqual(rinse_window(gap)["integrated_duration_s"], 6)

    invalid = deepcopy(rows)
    for row in invalid:
        row["return_flow"] = "-1"
    test.assertIsNone(rinse_window(invalid)["estimated_return_volume_on_drain_route_L"])
    for key, value in (("pipeline", "other"), ("timestamp", rows[0]["timestamp"]),
                       ("return_temperature", "NaN"), ("return_drain", "")):
        invalid = deepcopy(rows)
        invalid[1][key] = value
        with test.assertRaises(ValueError):
            rinse_window(invalid)
    print("PASS: observed window, split valves, pump state, gaps, reverse flow, identity, clock and missing values")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("article", type=Path)
    check(article_rows(cli.parse_args().article))
