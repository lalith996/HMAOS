import copy
from datetime import date, timedelta
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from hmaos import cotton_flux_model as flux
from hmaos.cotton_decision import make_cases
from hmaos.cotton_online_value import replay_online, replay_empirical_selector


class CottonFluxTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        flux.weather.cache_clear()
        flux.plot_context.cache_clear()
        props = {"SLFC1": [{"mindepth": 40, "maxdepth": 120, "value": .3}],
                 "SLWP": [{"mindepth": 40, "maxdepth": 120, "value": .1}],
                 "IRVAL": [{"date": "2021-05-02", "value": 12},
                           {"date": "2021-05-02", "value": 4},
                           {"date": "2021-05-03", "value": 999}]}
        self.plot = self.root / "geojson/E/E_Plot.geojson"
        self.plot.parent.mkdir(parents=True)
        self.plot.write_text(json.dumps({"features": [{"id": "p", "properties": props}]}))
        self.met = self.root / "geojson/Weather/AZMET_Maricopa_station.geojson"
        self.met.parent.mkdir(parents=True)
        weather = {k: [{"date": f"2021-05-{i:02d}", "value": val} for i in range(1, 5)]
                   for k, val in (("RAIN", 2), ("REFET", 5))}
        self.met.write_text(json.dumps({"features": [{"properties": weather}]}))

    def tearDown(self):
        self.tmp.cleanup()
        flux.weather.cache_clear()
        flux.plot_context.cache_clear()

    def test_duplicate_irrigations_sum_and_both_boundary_days_are_excluded(self):
        eto, water = flux.forcing(str(self.root), "E", "p", "2021-05-01", "2021-05-03")
        self.assertAlmostEqual(eto, 5/160)
        self.assertAlmostEqual(water, (2+12+4)/160)
        self.assertIsNone(flux.forcing(str(self.root), "E", "p", "2021-05-03", "2021-05-03"))

    def test_missing_irrigation_log_and_nonfinite_weather_are_unavailable(self):
        data = json.loads(self.plot.read_text())
        data["features"][0]["properties"]["IRVAL"] = None
        self.plot.write_text(json.dumps(data))
        self.assertIsNone(flux.forcing(str(self.root), "E", "p", "2021-05-01", "2021-05-03"))
        data["features"][0]["properties"]["IRVAL"] = []
        self.plot.write_text(json.dumps(data))
        flux.plot_context.cache_clear()
        met = json.loads(self.met.read_text())
        met["features"][0]["properties"]["REFET"][1]["value"] = float("nan")
        self.met.write_text(json.dumps(met))
        self.assertIsNone(flux.forcing(str(self.root), "E", "p", "2021-05-01", "2021-05-03"))

    @staticmethod
    def records():
        return [{"experiment": "E", "site": "S", "plot": p,
                 "date": (date(2021, 5, 1)+timedelta(days=i)).isoformat(),
                 "depletion": .4 + .01*i} for p in ("a", "b") for i in range(40)]

    def test_current_and_unreceived_targets_cannot_change_earlier_decisions(self):
        records = self.records()
        modified = copy.deepcopy(records)
        for r in modified:
            if r["date"] >= "2021-05-20":
                r["depletion"] = 1.7
        model = {"eto_coefficient": .3, "water_coefficient": -.3,
                 "residuals": [-.08, 0, .08]*100}
        with patch.object(flux, "forcing", return_value=(.02, .01)):
            first = flux.replay_flux_online(records, "unused", model)
            second = flux.replay_flux_online(modified, "unused", model)
        for a, b in zip(first, second):
            if a["case"]["date"] < "2021-05-30":
                self.assertEqual(a["decision"], b["decision"])
        # First forecast is May 11. It cannot contribute feedback before May 21.
        may20 = [r for r in first if r["case"]["date"] == "2021-05-20"]
        may21 = [r for r in first if r["case"]["date"] == "2021-05-21"]
        self.assertTrue(all(r["decision"]["matured_targets"] == 0 for r in may20))
        self.assertTrue(all(r["decision"]["matured_targets"] == 2 for r in may21))

    def test_request_feedback_is_delayed_and_same_day_order_invariant(self):
        records = self.records()
        changed = copy.deepcopy(records)
        for r in changed:
            if r["date"] >= "2021-05-20":
                r["depletion"] = 1.7
        # Query methods can legitimately access a more recent PAST record.
        # Compare May 20 itself, whose target is never eligible for a request.
        residuals = [-.1, 0, .1]*50
        for fn in (replay_online, replay_empirical_selector):
            first = fn(make_cases(records), residuals)
            second = fn(make_cases(changed), residuals)
            reverse = fn(make_cases(list(reversed(records))), residuals)
            self.assertEqual(first, reverse)
            for a, b in zip(first, second):
                if a["case"]["date"] <= "2021-05-20":
                    self.assertEqual(a["decision"], b["decision"])


if __name__ == "__main__":
    unittest.main()
