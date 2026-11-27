"""Checks that the planted scenario is matched and does not invent harvest."""

import json
from pathlib import Path
import tempfile
import unittest

from hmaos.planted_comparison import run_planted_comparison


class PlantedComparisonTests(unittest.TestCase):
    def test_same_crop_weather_budget_and_no_harvest_model(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "power.json"
            source.write_text(json.dumps({
                "properties": {"parameter": {
                    "PRECTOTCORR": {"20250201": 0, "20250202": 0},
                    "T2M": {"20250201": 25, "20250202": 25}}}}))
            report = run_planted_comparison(source, root / "out")
            traces = [json.loads(line) for line in
                      (root / "out/daily_planted_trace.jsonl").read_text().splitlines()]
            self.assertEqual(len(traces), 8)
            self.assertEqual({r["crop"] for r in traces}, {"tomato"})
            self.assertEqual({r["date"] for r in traces}, {"2025-02-01", "2025-02-02"})
            self.assertTrue(all(r["applied_water_mm_sum"] <= 8 for r in traces))
            self.assertTrue(all(c["harvested_kg"] == 0 for r in traces
                                for c in r["ending_cells"]))
            by_policy = {policy: [r for r in traces if r["policy"] == policy]
                         for policy in report["summary"]}
            self.assertEqual([r["approved_actions"] for r in by_policy["hmaos"]],
                             [r["approved_actions"] for r in by_policy["simple_capped_rule"]])
            self.assertEqual([r["ending_cells"] for r in by_policy["hmaos"]],
                             [r["ending_cells"] for r in by_policy["simple_capped_rule"]])
            self.assertIn("no growth", " ".join(report["limitations"]))


if __name__ == "__main__":
    unittest.main()
