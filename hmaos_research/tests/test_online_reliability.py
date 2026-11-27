"""Tests of arrival-aware feedback and the two independent action pathways."""
import copy
from datetime import date,timedelta
import unittest
from hmaos.online_reliability import run_series


def fixture():
    return {"series_id":"fixture:2014","sensor":"fixture","year":2014,"source_doi":"fixture",
            "days":[{"date":(date(2014,3,1)+timedelta(days=i)).isoformat(),"target_vwc":.2+i*.0001,
                     "evaluated":i>=31,"quality_reason":None} for i in range(100)]}


class OnlineTests(unittest.TestCase):
    def test_future_labels_cannot_change_forecasts_gates_or_feedback(self):
        group=fixture()
        changed=copy.deepcopy(group)
        for r in changed["days"][75:]:
            r["target_vwc"]=.55
        for delay in (0,1,3):
            before=run_series(group,delay)
            after=run_series(changed,delay)
            for a,b in zip(before,after):
                if a["date"]<=group["days"][75]["date"]:
                    for key in ("prediction","radii","decisions","calibration_count","latest_calibration_target"):
                        self.assertEqual(a[key],b[key])

    def test_arrived_feedback_and_caps(self):
        for delay in (0,1,3):
            rows=run_series(fixture(),delay)
            for r in rows:
                if r["latest_calibration_target"]:
                    self.assertLessEqual(r["latest_calibration_target"],r["information_cutoff"])
                if r["calibration_count"]<20:
                    self.assertFalse(r["decisions"]["online_age"]["issued"])
                a,b=r["decisions"]["online_age"],r["decisions"]["hmaos_online_age"]
                self.assertEqual(a["issued"],b["issued"])
                self.assertAlmostEqual(a["water_mm"],b["water_mm"])
                for decision in r["decisions"].values():
                    self.assertFalse(decision["cap_violation"])
                    self.assertGreaterEqual(decision["remaining_mm"],0)


if __name__=="__main__":unittest.main()
