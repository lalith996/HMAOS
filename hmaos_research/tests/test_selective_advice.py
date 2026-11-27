"""Necessary leakage, separation and resource checks; fixtures are not study data."""
import copy
from datetime import date,timedelta
import json
import math
import unittest

from hmaos.selective_advice import accept,action,dated_case,fit_bundle,finite_quantile,summarize


def fixture_group():
    days=[]
    for i in range(30):
        days.append({"date":(date(2021,5,1)+timedelta(days=i)).isoformat(),"crop":"fixture",
                     "target_vwc":.2+i*.001,"target_timestamps":24,"rain":0.,"eto":3.,"irrigation":0.})
    return {"series_id":"fixture:2021","sensor":"fixture","year":2021,
            "location":"fixture","partition":"development","days":days}


class SelectiveAdviceTests(unittest.TestCase):
    def test_current_and_future_outcomes_cannot_change_features(self):
        original=fixture_group()
        mutated=copy.deepcopy(original)
        for row in mutated["days"][15:]:
            row.update(target_vwc=.9,rain=300.,eto=400.,irrigation=1000.)
        for delay in (0,1,3):
            before=dated_case(original,15,delay)
            after=dated_case(mutated,15,delay)
            self.assertEqual(before["features"],after["features"])
            self.assertLess(before["last_soil_on"],before["date"])
            self.assertLessEqual(before["soil_available_on"],before["date"])

    def test_delayed_arrivals_exclude_recent_observations(self):
        group=fixture_group()
        case=dated_case(group,15,3)
        self.assertEqual(case["age_days"],4)
        self.assertEqual(case["last_soil_on"],group["days"][11]["date"])

    def test_missing_history_is_not_filled(self):
        group=fixture_group()
        group["days"][13]["irrigation"]=None
        case=dated_case(group,15,0)
        self.assertIsNone(case["features"])
        self.assertEqual(case["exclusion"],"missing_or_invalid_historical_water_input")

    def test_test_values_cannot_change_fit_or_gate_thresholds(self):
        cases=[]
        for partition,year in (("development",2021),("calibration",2022),("chronological_test",2023)):
            for place in ("A","B","C"):
                for i in range(90):
                    x=[.22+.01*math.sin(i),1.+i%4,.001,.01,1.,0.,3.,1.,0.,3.,1.,.1,math.sin(i/90),math.cos(i/90)]
                    cases.append({"partition":partition,"series_id":f"{place}:{year}","location":place,
                                  "date":(date(year,5,1)+timedelta(days=i)).isoformat(),"features":x,
                                  "target_vwc":x[0]+.003*math.sin(i*.7)})
        baseline=fit_bundle(cases)
        mutated=copy.deepcopy(cases)
        for row in mutated:
            if row["partition"]=="chronological_test":
                row["target_vwc"]=900.
                row["features"]=[-999.]*14
        self.assertEqual(json.dumps(baseline,sort_keys=True),json.dumps(fit_bundle(mutated),sort_keys=True))
        self.assertNotIn("A:2023",baseline["training_series"])

    def test_controller_paths_and_remaining_budgets(self):
        for hmaos in (False,True):
            remaining=350.
            total=0.
            for _ in range(180):
                value=action(.01,remaining,hmaos=hmaos)
                self.assertLessEqual(value,8.)
                self.assertLessEqual(value,remaining)
                total+=value
                remaining-=value
            self.assertAlmostEqual(total,350.)
        for state in (.01,.20,.25,.40):
            self.assertAlmostEqual(action(state,3.),action(state,3.,hmaos=True))
        with self.assertRaises(ValueError):
            action(float("nan"),3.)

    def test_zero_issuance_is_undefined_risk(self):
        result=summarize([],"combined")
        self.assertIsNone(result["risk"])
        self.assertEqual(result["issued"],0)

    def test_units_and_future_arrivals_rejected(self):
        case=dated_case(fixture_group(),15,0)
        self.assertFalse(accept({},dict(case,unit="mm"),{"ridge":.2},"no_gate"))
        self.assertFalse(accept({},dict(case,soil_available_on="2099-01-01"),{"ridge":.2},"no_gate"))

    def test_finite_order_statistic(self):
        self.assertEqual(finite_quantile(range(10),.9),9)


if __name__=="__main__":
    unittest.main()
