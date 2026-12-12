"""Registry structure tests only; they do not test product connectivity."""
import json
import unittest
from pathlib import Path

ALLOWED = {"BLOCKED", "RESEARCH_ONLY", "NOT_APPLICABLE", "UNVERIFIED"}


class RegistryTests(unittest.TestCase):
    def test_registry_has_distinct_products_and_sample_state(self):
        data = json.loads(Path("product_registry.json").read_text(encoding="utf-8"))
        items = data["products"]
        ids = [p["id"] for p in items]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(len(items), 10)
        for p in items:
            self.assertIn(p["status"], ALLOWED)
            self.assertEqual(p["sample"], "NOT_RUN")
            self.assertTrue(p["source"].startswith(("https://", "Issue ")))

    def test_registry_never_claims_connected(self):
        data = json.loads(Path("product_registry.json").read_text(encoding="utf-8"))
        self.assertNotIn("VERIFIED_CONNECTED", [p["status"] for p in data["products"]])


if __name__ == "__main__":
    unittest.main(verbosity=2)
