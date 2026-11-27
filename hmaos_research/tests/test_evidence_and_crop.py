from dataclasses import replace
from datetime import date, timedelta
import json
from pathlib import Path
from copy import deepcopy
import tempfile
import unittest
from unittest.mock import patch

from hmaos.crop_response import CropParameters, crop_water_step, maize_sources, evaluate_crop_response
from hmaos.engine import run_observation_decision
from hmaos.evidence_gate import EvidencePacket, Observation, assess_evidence, capped_request
from hmaos.evidence_replay import apply_fault, independent_oracle, FAULTS
from hmaos.irrigation_planner import choose_horizon_irrigation, resolve_crop_evidence, trailing_forecast

ROOT = Path(__file__).resolve().parents[1]


class EvidenceAndCropTests(unittest.TestCase):
    def setUp(self):
        self.catalog = json.loads((ROOT / "docs/source_schemas.json").read_text())
        schema = self.catalog[0]
        observations = tuple(Observation(variable, value, unit, "2013-06-01", "2013-06-02", schema["source_id"])
                             for variable, value, unit in (("deficit_mm", 80.0, "mm"),
                                                           ("rain_history_mm", 0.0, "mm/day"),
                                                           ("demand_history_mm", 5.0, "mm/day")))
        self.packet = EvidencePacket("2013-06-02", schema["source_id"], schema["profile_depth_mm"], observations)

    def test_delayed_evidence_and_faults_cannot_receive_advice(self):
        self.assertTrue(independent_oracle(self.packet))
        valid = run_observation_decision(self.packet, 8, self.catalog)
        self.assertFalse(valid["abstained"])
        self.assertEqual(valid["action_mm"], 8)
        for fault in FAULTS:
            invalid = apply_fault(self.packet, fault)
            self.assertFalse(independent_oracle(invalid), fault)
            result = run_observation_decision(invalid, 8, self.catalog)
            self.assertTrue(result["abstained"], fault)
            self.assertEqual(result["action_mm"], 0, fault)

    def test_same_gate_fairness_and_schema_corruption(self):
        schema = self.catalog[0]
        gate = assess_evidence(self.packet, schema)
        simple = capped_request(self.packet, 4) if gate["supported"] else 0
        on = run_observation_decision(self.packet, 4, self.catalog)
        off = run_observation_decision(self.packet, 4, self.catalog, retrieval=False)
        self.assertEqual(on["action_mm"], simple)
        self.assertEqual(on["action_mm"], off["action_mm"])
        self.assertTrue(run_observation_decision(self.packet, 4, self.catalog, shuffled=True)["abstained"])

    def test_water_conservation_and_bounds_under_extreme_inputs(self):
        params = CropParameters(150, 0.8, 0.8)
        for state in (0.0, 45.0, 149.0, 150.0):
            for rain in (0.0, 400.0):
                result = crop_water_step(state, rain, 8, 20, 85, params)
                self.assertGreaterEqual(result["depletion_mm"], 0)
                self.assertLessEqual(result["depletion_mm"], 150)
                self.assertAlmostEqual(result["water_residual_mm"], 0)
                self.assertLessEqual(result["actual_et_mm"], result["potential_et_mm"])

    def test_future_weather_is_excluded_from_forecast(self):
        days = [{"date": (date(2013, 6, 1) + timedelta(days=i)).isoformat(),
                 "eto_mm": 5.0, "precip_gross_mm": 0.0} for i in range(10)]
        expected = trailing_forecast(days, 5)
        for row in days[5:]:
            row["eto_mm"] = 1000
            row["precip_gross_mm"] = 1000
        self.assertEqual(trailing_forecast(days, 5), expected)
        self.assertEqual(expected[2], "2013-06-05")

    def test_heldout_targets_cannot_change_fitted_crop_parameters(self):
        sources = maize_sources(ROOT)
        changed = deepcopy(sources)
        for row in changed["harvests"]:
            if row["year"] == 2013:
                row["observed_grain_kg_ha"] += 10000
        for (year, _), days in changed["daily"].items():
            if year == 2013:
                for row in days:
                    if row["measured_deficit_mm"] is not None:
                        row["measured_deficit_mm"] += 50
        with tempfile.TemporaryDirectory() as directory:
            temporary = Path(directory)
            (temporary / "docs").mkdir()
            (temporary / "docs/CROP_RESPONSE_PLANNER_PROTOCOL.md").write_bytes(
                (ROOT / "docs/CROP_RESPONSE_PLANNER_PROTOCOL.md").read_bytes())
            with patch("hmaos.crop_response.maize_sources", return_value=sources):
                original = evaluate_crop_response(temporary)
            with patch("hmaos.crop_response.maize_sources", return_value=changed):
                altered = evaluate_crop_response(temporary)
        self.assertEqual(original["parameters"], altered["parameters"])
        self.assertEqual(original["response"], altered["response"])
        self.assertNotEqual(original["plot_mae_kg_ha"], altered["plot_mae_kg_ha"])

    def test_horizon_search_respects_remaining_budget(self):
        for remaining in (0, 2, 4, 7, 8, 100):
            action, _ = choose_horizon_irrigation(130, 8, 0, 90, CropParameters(150, 0.8, 0.8), remaining)
            self.assertLessEqual(action, min(8, remaining))
            self.assertGreaterEqual(action, 0)
        catalog = json.loads((ROOT / "docs/planner_evidence.json").read_text())
        self.assertEqual(resolve_crop_evidence(catalog, retrieval=True), resolve_crop_evidence(catalog, retrieval=False))
        self.assertFalse(resolve_crop_evidence(catalog, retrieval=True, shuffled=True)["supported"])


if __name__ == "__main__":
    unittest.main()
