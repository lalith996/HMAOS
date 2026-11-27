import json
import csv
from datetime import date, timedelta
from pathlib import Path
import tempfile
import unittest

from hmaos.agents import AGENTS, coordinate, irrigation_proposals
from hmaos.evaluation import benchmark
from hmaos.experiments import compare_irrigation
from hmaos.soere import harvest_observations, soil_observations
from hmaos.pilot import plan_from_csv
from hmaos.pilot_store import PilotStore
from hmaos.pilot_analysis import analyze_pilot
from hmaos.features import preplant_features
from hmaos.engine import DecisionInputs, FieldEvidence, run_decision
from hmaos.india_ogd import parse_market_records
from hmaos.india_market_archive import audit_archive
from hmaos.sources import read_power
from hmaos.twin import Action, Cell, Weather, step, predict_deficit_mm
from hmaos.usda_maize import measured_intervals
from hmaos.water_validation import validate_water_model
from hmaos.digital_twin import initialize_water_twin, advance_water_twin, assimilate_water_twin
from hmaos.twin_replay import _replay, replay_water_twin
from hmaos.sunflower_transfer import evaluate_sunflower_transfer
from hmaos.usda_sunflower import sunflower_daily_rows
from hmaos.bushland_transfer import evaluate_bushland, hargreaves_et_mm
from hmaos.decision_benchmark import run_decision_benchmark


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "soere"
WEATHER = ROOT / "data" / "raw" / "nasa_power" / "power_20260901_20260915.json"


class ArchitectureTests(unittest.TestCase):
    def test_hargreaves_temperature_and_season_geometry(self):
        summer = hargreaves_et_mm(date(2020, 6, 21), 30, 15)
        winter = hargreaves_et_mm(date(2020, 12, 21), 30, 15)
        self.assertGreater(summer, winter)
        with self.assertRaises(ValueError):
            hargreaves_et_mm(date(2020, 6, 21), 10, 20)

    def test_water_twin_requires_ordered_measurement_updates(self):
        first = date(2020, 1, 1)
        state = initialize_water_twin(first, 20, "measured soil water")
        with self.assertRaises(ValueError):
            advance_water_twin(state, first + timedelta(days=2), 3, 1)
        state = advance_water_twin(state, first + timedelta(days=1), 3, 1)
        self.assertEqual(state.predicted_deficit_mm, 22)
        with self.assertRaises(ValueError):
            assimilate_water_twin(state, first + timedelta(days=1), float("nan"), "sensor")
        with self.assertRaises(ValueError):
            assimilate_water_twin(state, first + timedelta(days=2), 18, "sensor")
        corrected = assimilate_water_twin(state, state.date, 18, "sensor")
        self.assertEqual(corrected.predicted_deficit_mm, 18)
        self.assertEqual(corrected.updates, 1)

    def test_replay_scores_before_same_day_assimilation(self):
        rows = [{"year": 2013, "treatment_code": 1, "date": f"2020-01-0{day}",
                 "measured_deficit_mm": observed, "reference_et_mm": 2,
                 "canopy_coefficient": 1, "precip_gross_mm": 0, "irrigation_gross_mm": 0,
                 "source_doi": "test-source"}
                for day, observed in ((1, 10), (2, 20), (3, 22))]
        predictions = _replay(rows, 0, 1, 1, "every_measurement")
        self.assertEqual([row["prediction_mm"] for row in predictions], [12, 22])
        self.assertEqual([row["persistence_mm"] for row in predictions], [10, 20])
        self.assertEqual(sum(row["assimilated_after_scoring"] for row in predictions), 2)

    def test_18_unique_agents_in_six_layers(self):
        self.assertEqual(len(AGENTS), 18)
        self.assertEqual(len({a.name for a in AGENTS}), 18)
        self.assertEqual(len({a.layer for a in AGENTS}), 6)

    def test_organic_audit_and_budget(self):
        proposals = [Action((0, 0), 10, 2, "compost"), Action((0, 1), 10, 2, "digestate")]
        approved, audit = coordinate(proposals, irrigation_budget_mm=8, organic_budget_kg=1)
        self.assertAlmostEqual(sum(a.irrigation_mm for a in approved), 8)
        self.assertAlmostEqual(sum(a.organic_amendment_kg for a in approved), 1)
        with self.assertRaises(ValueError):
            coordinate([Action((0, 0), 0, 1, "synthetic_npk")], irrigation_budget_mm=8, organic_budget_kg=1)
        with self.assertRaises(ValueError):
            coordinate([Action((0, 0), float("nan"))], irrigation_budget_mm=8)
        with self.assertRaises(ValueError):
            coordinate([Action((0, 0), 2), Action((0, 0), 3)], irrigation_budget_mm=8)

    def test_water_balance_and_lateral_conservation(self):
        cells = (Cell(0, 0, 70, 100, 5, 5, .1, 6, 4),
                 Cell(0, 1, 20, 100, 5, 5, .1, 6, 4))
        weather = Weather(3, 28, 4, "recorded rain; assumed ET")
        proposals = irrigation_proposals(cells, weather)
        approved, _ = coordinate(proposals, irrigation_budget_mm=10)
        result = step(cells, weather, approved, lateral_fraction=.1)
        self.assertAlmostEqual(result.water_residual_mm, 0, places=8)
        self.assertTrue(all(0 <= c.moisture_mm <= c.capacity_mm for c in result.cells))
        self.assertAlmostEqual(predict_deficit_mm(30, 7, 4), 33)

    def test_pilot_assignment_and_empty_ledger(self):
        # Temporary identifiers test software only; they are never research data.
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            plots = directory / "plots.csv"
            with plots.open("w", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=["farm_id", "block_id", "plot_id", "crop", "cropped_area_m2"])
                writer.writeheader()
                writer.writerows([{"farm_id": "test_farm", "block_id": "b", "plot_id": f"p{i}",
                                  "crop": "tomato", "cropped_area_m2": "8"} for i in range(4)])
            assignments = directory / "assignments.csv"
            report = plan_from_csv(plots, assignments, seed=9)
            self.assertEqual(report["n_plots"], 4)
            store = PilotStore(directory / "events.sqlite")
            try:
                self.assertEqual(store.import_assignments(assignments), 4)
                self.assertEqual(store.connection.execute("SELECT COUNT(*) FROM events").fetchone()[0], 0)
                with self.assertRaises(Exception):
                    store.connection.execute("UPDATE plots SET arm='hmaos' WHERE plot_id='p0'")
                with self.assertRaises(ValueError):
                    store.add_event(farm_id="test_farm", plot_id="p0", observed_at="2026-01-01",
                                    event_type="harvest", variable="fresh_mass", value=1, unit="kg",
                                    source="scale", actor="tester")
            finally:
                store.close()
            incomplete = analyze_pilot(directory / "events.sqlite", directory / "analysis")
            self.assertEqual(incomplete["status"], "incomplete_real_field_outcomes")
            self.assertIsNone(incomplete["primary_effect"])

    def test_decision_path_requires_real_measurements_for_advisory(self):
        cells = (Cell(0, 0, 30, 100, 5, 5, .1, 6.5, 4),)
        weather = Weather(2, 29, 4, "NASA POWER daily estimate")
        evidence = ROOT / "docs" / "evidence.json"
        scenario = run_decision(DecisionInputs(cells, weather, 8, "assumed", "assumed"), evidence)
        self.assertEqual(scenario["status"], "simulated_counterfactual")
        self.assertAlmostEqual(scenario["simulated_state"]["water_residual_mm"], 0)
        self.assertLessEqual(scenario["coordination_audit"]["approved_water_mm"], 8)
        self.assertTrue(scenario["source_explanations"][0]["evidence"])
        with self.assertRaises(ValueError):
            run_decision(DecisionInputs(cells, weather, 8, "assumed", "assumed", "field_advisory"), evidence)
        with self.assertRaises(ValueError):
            run_decision(DecisionInputs(cells, weather, 8, "measured_on_farm",
                                        "locally_calibrated", "field_advisory"), evidence)
        with self.assertRaises(ValueError):
            run_decision(DecisionInputs(cells, weather, 8, "measured_on_farm",
                                        "locally_calibrated", "field_advisory",
                                        "local_reference_et"), evidence)
        records = (FieldEvidence("moisture", 30, "mm", "2026-09-29", "test_moisture", (0, 0)),
                   FieldEvidence("capacity", 100, "mm", "2026-09-01", "test_capacity", (0, 0)),
                   FieldEvidence("reference_et", 4, "mm/day", "2026-09-29", "test_et"))
        advisory = run_decision(DecisionInputs(cells, weather, 8, "measured_on_farm",
                                               "locally_calibrated", "field_advisory",
                                               "local_reference_et", "2026-09-29", records), evidence)
        self.assertEqual(advisory["status"], "human_review_advisory")
        self.assertNotIn("simulated_state", advisory)
        with self.assertRaises(ValueError):
            run_decision(DecisionInputs(cells, weather, 8, "measured_on_farm",
                                        "locally_calibrated", "field_advisory",
                                        "local_reference_et", "2026-09-29",
                                        (FieldEvidence("moisture", 30, "mm", "2026-09-27", "stale", (0, 0)),
                                         *records[1:])), evidence)

    def test_indian_market_parser_keeps_missing_unit_unknown(self):
        # Parser fixture tests software behavior; these are not research observations.
        row = {"state": "Maharashtra", "district": "Pune", "market": "Pune",
               "commodity": "Tomato", "arrival_date": "28/09/2026",
               "min_price": "100", "max_price": "200", "modal_price": "150"}
        records = parse_market_records({"records": [row]})
        self.assertEqual(records[0]["arrival_date"], "2026-09-28")
        self.assertIsNone(records[0]["reported_price_unit"])
        with self.assertRaises(ValueError):
            parse_market_records({"records": [{**row, "modal_price": "250"}]})


@unittest.skipUnless(RAW.exists(), "Public raw workbooks not downloaded")
class MeasuredDataTests(unittest.TestCase):
    def test_harvest_completeness_and_area(self):
        rows = harvest_observations(RAW)
        self.assertGreater(len(rows), 500)
        complete = [row for row in rows if row["complete_record"]]
        self.assertGreater(len(complete), 500)
        self.assertTrue(all(row["cropped_area_m2"] == 48 for row in complete))
        self.assertTrue(all(abs(row["fresh_yield_kg_m2"] * 48 - row["mass_kg"]) < 1e-8 for row in complete))
        self.assertTrue(all(row["observed_rows"] == row["expected_rows"] for row in complete))
        discrepancies = [row for row in rows if row["year_discrepancy"]]
        self.assertEqual(len(discrepancies), 21)
        self.assertTrue(all(row["crop"] == "lettuce" and row["cycle"] == "C10"
                            and row["recorded_year"] == 2024 and row["year"] == 2025
                            for row in discrepancies))

    def test_soil_depth_preserved(self):
        rows = soil_observations(RAW)
        self.assertGreater(len(rows), 700)
        self.assertIn([0, 10], [row["depth_cm"] for row in rows])
        self.assertIn([0, 20], [row["depth_cm"] for row in rows])

    def test_year_holdout_and_deterministic_result(self):
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            one = benchmark(RAW, Path(first))
            two = benchmark(RAW, Path(second))
            self.assertEqual(one["results"], two["results"])
            self.assertEqual(sum(x["n_plot_cycle_records"] for x in one["results"].values()), 576)


@unittest.skipUnless(WEATHER.exists(), "Public POWER data not downloaded")
class WeatherTests(unittest.TestCase):
    def test_weather_provenance_and_scenario_label(self):
        days = read_power(WEATHER)
        self.assertEqual(len(days), 15)
        self.assertTrue(all(day["PRECTOTCORR"] is not None for day in days))
        with tempfile.TemporaryDirectory() as directory:
            result = compare_irrigation(WEATHER, Path(directory))
            self.assertIn("counterfactual", result["status"])
            self.assertNotIn("yield", result["results"])

    @unittest.skipUnless((ROOT / "data" / "raw" / "nasa_power" / "power_20160101_20250531.json").exists(),
                         "Historical POWER data not downloaded")
    def test_preplant_features_have_strict_time_cutoffs(self):
        historical = ROOT / "data" / "raw" / "nasa_power" / "power_20160101_20250531.json"
        rows = preplant_features(RAW, historical)
        self.assertGreater(len(rows), 500)
        self.assertTrue(all(row["last_soil_date"] is None or
                            row["last_soil_date"] < row["sowing_date"] for row in rows))
        self.assertTrue(all(row["preplant_weather_days"] >= 25 for row in rows))


@unittest.skipUnless((ROOT / "data" / "raw" / "usda_maize" / "2012-2013_Maize_Compiled_database.xlsx").exists(),
                     "USDA controlled field data not downloaded")
class USDAWaterTests(unittest.TestCase):
    def test_full_season_replay_keeps_failure_visible(self):
        raw = ROOT / "data" / "raw" / "usda_maize"
        self.assertTrue(raw.exists(), "USDA controlled field data not downloaded")
        with tempfile.TemporaryDirectory() as directory:
            result = replay_water_twin(raw, Path(directory))
            open_loop = result["schedules"]["never"]
            updated = result["schedules"]["every_measurement"]
            self.assertEqual(open_loop["n_targets"], 426)
            self.assertEqual(open_loop["updates"], 0)
            self.assertGreater(open_loop["mae_mm"], open_loop["persistence_mae_mm"])
            self.assertLess(updated["mae_mm"], updated["persistence_mae_mm"])
            self.assertEqual(updated["updates"], 426)

    def test_independent_year_measured_water_validation(self):
        raw = ROOT / "data" / "raw" / "usda_maize"
        intervals = measured_intervals(raw)
        self.assertGreater(len(intervals), 800)
        self.assertEqual({row["year"] for row in intervals}, {2012, 2013})
        with tempfile.TemporaryDirectory() as directory:
            result = validate_water_model(raw, Path(directory))
            self.assertEqual(result["train_year"], 2012)
            self.assertEqual(result["test_year"], 2013)
            self.assertLess(result["mae_mm"]["unit_coefficients"], result["mae_mm"]["persistence"])


@unittest.skipUnless((ROOT / "data" / "raw" / "usda_sunflower" / "Daily Waterbalance.csv").exists(),
                     "USDA sunflower data not downloaded")
class SunflowerTransferTests(unittest.TestCase):
    def test_no_target_derived_columns_and_transfer_failure_visible(self):
        raw = ROOT / "data" / "raw" / "usda_sunflower"
        row = sunflower_daily_rows(raw)[0]
        self.assertNotIn("modeled_deficit_mm", row)
        self.assertNotIn("calibrated_crop_coefficient", row)
        with tempfile.TemporaryDirectory() as directory:
            report = evaluate_sunflower_transfer(raw, Path(directory))
            self.assertEqual(report["eligible_treatment_years"], 79)
            self.assertEqual(report["schedules"]["never"]["n_targets"], 1982)
            self.assertGreater(report["schedules"]["never"]["mae_mm"],
                               report["schedules"]["never"]["persistence_mae_mm"])


@unittest.skipUnless((ROOT / "data" / "raw" / "bushland_sunflower" / "manifest.json").exists(),
                     "Bushland source files not downloaded")
class BushlandTransferTests(unittest.TestCase):
    def test_independent_site_retains_negative_result_and_scores_before_updates(self):
        with tempfile.TemporaryDirectory() as directory:
            report = evaluate_bushland(ROOT / "data" / "raw" / "bushland_sunflower",
                                       ROOT / "data" / "raw" / "nasa_power" / "bushland",
                                       Path(directory))
            primary = report["summary"][report["primary"]]
            self.assertEqual(report["eligible_series"], 4)
            self.assertEqual(primary["n_targets"], 28)
            self.assertGreater(primary["mae_mm"], primary["persistence_mae_mm"])
            predictions = [json.loads(line) for line in
                           (Path(directory) / "predictions.jsonl").read_text().splitlines()]
            first = next(row for row in predictions if row["demand"] == "hargreaves_et_mm"
                         and row["schedule"] == "every_measurement" and row["year"] == 2009
                         and row["lysimeter"] == "NE")
            self.assertGreater(first["observation_age_days"], 0)
            self.assertNotEqual(first["prediction_mm"], first["measured_deficit_mm"])


@unittest.skipUnless((ROOT / "data" / "raw" / "nasa_power" / "pune" /
                      "power_20250801_20250831.json").exists(), "Pune weather not downloaded")
class DecisionBenchmarkTests(unittest.TestCase):
    def test_fault_abstention_and_simple_cap_equivalence_are_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            report = run_decision_benchmark(ROOT / "data" / "raw" / "nasa_power" / "pune" /
                                            "power_20250801_20250831.json",
                                            ROOT / "docs" / "evidence.json", Path(directory))
            self.assertEqual(report["summary"]["hmaos"]["decisions_on_faulted_cases"], 0)
            self.assertEqual(report["summary"]["hmaos"]["budget_violations"], 0)
            self.assertTrue(report["hmaos_equals_simple_cap_on_valid_cases"])
            self.assertGreater(report["summary"]["uncapped_rule"]["budget_violations"], 0)

@unittest.skipUnless((ROOT / "data" / "raw" / "kaggle_mandi" / "manifest.json").exists(),
                     "Kaggle market archive not downloaded")
class IndianMarketArchiveTests(unittest.TestCase):
    def test_market_archive_is_real_but_incomplete_for_daily_pune_analysis(self):
        with tempfile.TemporaryDirectory() as directory:
            result = audit_archive(ROOT / "data" / "raw" / "kaggle_mandi", Path(directory))
        self.assertGreater(result["rows"], 700_000)
        self.assertGreater(result["rows_with_invalid_price_order_or_value"], 0)
        self.assertLess(result["pune_tomato_distinct_dates"], 100)


if __name__ == "__main__":
    unittest.main()
