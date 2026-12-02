import copy
import gzip
import json
import tempfile
import unittest
from datetime import date,timedelta
from pathlib import Path

from acquire_silo import SITES
from events import flow, hours, match, rain_day
from raster_adapter import inspect
from remote import RAW, ROOT
from replay import compare, complete_total, confirmed, months_back, read, replay, unpack, verify
from vegetation import decode, weekly


class Pilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=replay()
        cls.noaa=read(RAW/"viirs.json.gz")

    def test_corruption_rejected(self):
        with self.assertRaises(ValueError):verify({"sample/tile.json":"0"*64})
        rec=read(RAW/"silo.json.gz")[0];rec["packed"][0][0]+=1
        with self.assertRaises(ValueError):unpack([rec])

    def test_missing_total_and_pairs(self):
        self.assertIsNone(complete_total({"a":1},["a","b"]))
        obj=compare([0,1],[None,1]);self.assertEqual(obj["paired"],1);self.assertIsNone(obj["era_sum"])
        for site in self.r["sites"].values():
            self.assertEqual(site["windows"]["84"]["max_temp"]["paired"],83)
            self.assertEqual(site["windows"]["28"]["max_temp"]["paired"],27)

    def test_reference_and_month_cutoff(self):
        span=months_back(2026,10,30)
        self.assertEqual((len(span),span[0],span[-1]),(30,"2024-05","2026-10"))
        for s in self.r["sites"].values():
            self.assertEqual(s["antecedent"]["2026-10"]["reference_n"],30)
            self.assertEqual(s["windows"]["84"]["same_season"]["daily_rain"]["reference_n"],10)

    def test_asymmetric_drought_transition(self):
        self.assertEqual(confirmed([10,10],10,25,3),{"active":False,"setting_in":True})
        self.assertTrue(confirmed([10,10,10,25,26,26],10,25,3)["active"])
        self.assertFalse(confirmed([10,10,10,25,26,26,26],10,25,3)["active"])

    def test_rain_clock_requires_full_day(self):
        h=hours(read(RAW/"hourly.json.gz")["Batlow"]);d=date(2026,11,10)
        self.assertIsNotNone(rain_day(h,d,10))
        self.assertIsNone(rain_day({},d,10))

    def test_week_requires_clear_valid_days(self):
        w=weekly(self.noaa)
        self.assertIsNone(w["2026-11-16"]["Tumut"]["mvc"])
        self.assertEqual(w["2026-11-16"]["Tumut"]["files"],6)
        sample=next(r for r in self.noaa if "points" in r)
        point={"packed":sample["fill"],"qa":0}
        self.assertIsNone(decode(sample,point))
        for r in self.noaa:
            for point in r.get("points",{}).values():
                if decode(r,point) is not None:
                    self.assertIsNone(decode(r,dict(point,qa=point["qa"]|1024)))
                    return
        self.fail("no positive QA control")

    def test_raster_requires_declared_grid_and_rights(self):
        m=read(RAW/"tile.json");m["metadata"]["crs"]="EPSG:3857"
        with self.assertRaises(ValueError):inspect(RAW/"202611.monthly_rain.tif",m,SITES)
        m=read(RAW/"tile.json");m["licence"]=""
        with self.assertRaises(ValueError):inspect(RAW/"202611.monthly_rain.tif",m,SITES)

    def test_gauges_have_distinct_roles(self):
        g=read(RAW/"drainage.json.gz")
        self.assertNotEqual(g["sites"]["Dinner Plain"]["region"]["properties"]["hydroid"],g["sites"]["Batlow"]["region"]["properties"]["hydroid"])
        self.assertIn("410059",g["network"]["nsw_routes"]["Batlow"]["gauge_cells_on_path"])
        self.assertIn("224213",[x["stationno"] for x in g["sites"]["Dinner Plain"]["containing_station_catchments"]])
        links=read(RAW/"gauge-links.json.gz")
        self.assertIn("Tumut",links["paths"]["410006"]["mapped_sites_downstream"])
        self.assertIn("Wagga Wagga",links["paths"]["410001"]["mapped_sites_downstream"])

    def test_event_quality_and_no_reuse(self):
        for site in self.r["sites"].values():
            starts=[p[key] for p in site["pairs"] for key in ("drier","wetter")]
            self.assertEqual(len(starts),len(set(starts)))
            masked=[dict(e,snow_signal=None) for e in site["events"]]
            self.assertEqual(match(masked),[])
        self.assertEqual(len(flow(RAW/"gauge-224213.xml.gz")),98)

    def test_fire_coverage(self):
        correct=read(RAW/"land-history-se-aus.json.gz")
        self.assertEqual(correct["layer"]["name"],"Other States")
        for s in correct["sites"].values():
            self.assertIn("/3/query?",s["fires"]["source"]["url"])
            self.assertNotIn("error",s["fires"])

    def test_cost_run_matches_frozen_packed_data(self):
        records=read(RAW/"silo.json.gz"); cost=read(ROOT/"results"/"daily-cost.json")
        for one in cost["records"]:
            full=next(r for r in records if r["variable"]==one["variable"])
            self.assertEqual(one["packed"][0],full["packed"][full["dates"].index(cost["day"])])
        self.assertLess(cost["transferred_bytes"],2_000_000)

    def test_replay_matches_frozen_result(self):
        self.assertEqual(self.r,read(ROOT/"results"/"diagnostics.json"))


if __name__=="__main__":
    unittest.main()
