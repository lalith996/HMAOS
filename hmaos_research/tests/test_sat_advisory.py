"""Software invariants; constructed rows are not research observations."""

from datetime import date, timedelta
import unittest

from hmaos.sat_advisory import METHODS, after_query, decide, fit, make_case, online_residuals, run, score


def rows(n=100):
    start = date(2024, 1, 1)
    return [{"date": (start + timedelta(days=i)).isoformat(),
             "value": .30 + .05 * ((i % 19) / 18 - .5)} for i in range(n)]


class AdvisoryTests(unittest.TestCase):
    def test_current_target_hidden_from_all_decisions(self):
        data = rows()
        fitted = fit(data[:70], 1)
        changed = [dict(row) for row in data]
        changed[80]["value"] = .99
        one, two = make_case(data, 80, 1), make_case(changed, 80, 1)
        self.assertEqual({k: v for k, v in one.items() if k != "target"},
                         {k: v for k, v in two.items() if k != "target"})
        for method in METHODS:
            self.assertEqual(decide(one, fitted, method, True), decide(two, fitted, method, True))

    def test_query_reveals_only_older_record(self):
        data = rows()
        case = make_case(data, 80, 3)
        updated = after_query(case)
        self.assertLess(updated["source_date"], updated["date"])
        self.assertGreater(updated["source_date"], case["source_date"])
        self.assertEqual(updated["previous_date"], case["source_date"])

    def test_budget_and_same_information(self):
        data = rows()
        fitted = fit(data[:70], 3)
        outputs = {method: run(data, 70, fitted, 3, method) for method in METHODS}
        for method in ("query_persistence", "query_trend", "calibrated_query"):
            result = outputs[method]
            for start in range(0, len(result), 5):
                self.assertLessEqual(sum(r["decision"]["queried"] for r in result[start:start + 5]), 1)
        self.assertEqual([[r["case"]["date"] for r in result] for result in outputs.values()],
                         [[r["case"]["date"] for r in outputs["persistence"]]] * len(METHODS))

    def test_missing_target_query_cost_still_counted(self):
        example = [{"case": {"target": None}, "decision": {"advice": None, "queried": True}},
                   {"case": {"target": .2}, "decision": {"advice": 1, "queried": False}}]
        self.assertAlmostEqual(score(example, .25)["loss_per_measured_date"], .12)

    def test_strategy_selection_uses_calibration_only(self):
        data = rows()
        changed = [dict(row) for row in data]
        changed[80]["value"] = .99
        self.assertEqual(fit(data[:70], 1), fit(changed[:70], 1))

    def test_online_residuals_exclude_unarrived_labels(self):
        data = rows()
        baseline = online_residuals(data, 80, 3, .05)
        changed = [dict(row) for row in data]
        for index in range(77, 100):
            changed[index]["value"] = .99
        self.assertEqual(baseline, online_residuals(changed, 80, 3, .05))
        fitted = fit(data[:70], 3)
        changed = [dict(row) for row in data]
        changed[80]["value"] = .99
        first = run(data, 70, fitted, 3, "online_query")[10]["decision"]
        second = run(changed, 70, fitted, 3, "online_query")[10]["decision"]
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
