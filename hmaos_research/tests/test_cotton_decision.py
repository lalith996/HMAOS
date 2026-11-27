import unittest

from hmaos.cotton_archive import layer_average, profile_depletion
from hmaos.cotton_decision import DELAY_DAYS, QUERY_EVERY, make_cases, replay, score


class CottonDecisionTest(unittest.TestCase):
    def test_profile_requires_every_layer_and_overlaps_depths(self):
        fc = [{"mindepth": 30, "maxdepth": 60, "value": .3},
              {"mindepth": 60, "maxdepth": 90, "value": .32},
              {"mindepth": 90, "maxdepth": 120, "value": .34}]
        wp = [{**x, "value": .1} for x in fc]
        sw = [{"mindepth": x, "maxdepth": x+20, "value": .2} for x in (40, 60, 80, 100)]
        self.assertAlmostEqual(layer_average(fc, 40, 120), .3225)
        self.assertAlmostEqual(profile_depletion(sw, fc, wp), (.3225-.2)/(.3225-.1))
        self.assertIsNone(profile_depletion(sw[:2] + sw[3:], fc, wp))

    def test_request_reveals_only_earlier_delayed_record(self):
        days = ["2021-05-01", "2021-05-08", "2021-05-15", "2021-05-22"]
        records = [{"site": "A", "experiment": "2021_A", "plot": "p", "date": d,
                    "depletion": .1*i} for i, d in enumerate(days)]
        cases = make_cases(records)
        self.assertIsNone(cases[1]["last"])
        self.assertEqual(cases[2]["last_date"], days[0])
        self.assertEqual(cases[2]["pending_date"], days[1])
        self.assertTrue(all(c["pending_date"] < c["date"] for c in cases if c["pending_date"]))
        self.assertEqual(DELAY_DAYS, 10)
        self.assertEqual(QUERY_EVERY, 4)

    def test_equal_request_opportunities_and_accounting(self):
        records = [{"site": "A", "experiment": "2021_A", "plot": "p",
                    "date": f"2021-05-{i+1:02d}", "depletion": .6} for i in range(16)]
        cases = make_cases(records)
        outcomes = replay(cases, [-.1, 0, .1]*40, "query_all")
        self.assertLessEqual(sum(r["decision"]["queried"] for r in outcomes), 16//4)
        s = score(outcomes)
        self.assertEqual(s["correct"]+s["false_alarms"]+s["missed_alerts"]+s["abstentions"], 16)


if __name__ == "__main__":
    unittest.main()
