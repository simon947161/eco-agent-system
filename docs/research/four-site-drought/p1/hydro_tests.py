"""Offline mutation tests for the gauge receipt, including blank and quality handling."""
from copy import deepcopy
from datetime import datetime,timezone
from pathlib import Path
import sys
import json
import unittest
from park_hydro import verify, station_rows, verify_owner, unpack

class HydroReceipt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads(Path(RECEIPT).read_bytes())
        if "providers" in cls.data:
            cls.data=dict(cls.data["providers"]["hydro"],stations=[s for s in cls.data["stations"] if s["collection"]=="hydro"])
        elif "hydro" in cls.data:
            cls.data=cls.data["hydro"]

    def test_replay(self):
        verify(self.data)

    def test_wrong_owner(self):
        rows=station_rows(unpack(self.data["registry"]))
        row=rows[0]
        with self.assertRaises(ValueError):
            verify_owner(row["station_no"],rows+[dict(row,site_no="w00205-"+row["station_no"])])

    def test_tampering(self):
        changed=deepcopy(self.data)
        active=next(q for s in changed["stations"] for q in s["series"] if q["status"]=="ok")
        active["records"][0]["value"]=12345
        with self.assertRaises(ValueError):
            verify(changed)

    def test_quality_and_missing(self):
        records=[r for s in self.data["stations"] for q in s["series"] for r in q["records"]]
        for r in records:
            end=datetime.fromisoformat(r["end"])
            self.assertLessEqual(end,datetime.fromisoformat(self.data["checkedAt"]))
            if r["quality"]=="210":
                self.assertIsNone(r["value"])
            if r["quality"]=="130" and r["value"] is not None:
                self.assertEqual(r["value"],0.0)

if __name__=="__main__":
    RECEIPT=sys.argv.pop(1)
    unittest.main()
