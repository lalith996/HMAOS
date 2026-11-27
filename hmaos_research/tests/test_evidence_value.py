"""Software invariants for the reserved external advisory policy.

Tiny constructed rows verify mechanics only; they are never research outcomes.
"""

from datetime import date, timedelta
import unittest

from hmaos.evidence_value import (
    QUERY_COST, dated_case, decide, fit_policy, run_method, score,
)


def fixture(n=90):
    start = date(2024, 1, 1)
    return [{"date": (start + timedelta(days=i)).isoformat(),
             "value": round(.25 + .08 * ((i % 17) / 16 - .5), 5)} for i in range(n)]


class EvidenceValueTests(unittest.TestCase):
    def test_current_target_does_not_enter_decision(self):
        rows = fixture()
        fitted = fit_policy(rows[:65], 1)
        first = dated_case(rows, 70, 1)
        changed = [dict(r) for r in rows]
        changed[70]["value"] = .99
        second = dated_case(changed, 70, 1)
        self.assertEqual({k: v for k, v in first.items() if k != "target"},
                         {k: v for k, v in second.items() if k != "target"})
        for method in ("persistence", "age_one", "interval_stable", "loss_no_query", "query_every_abstention", "cev"):
            self.assertEqual(decide(first, fitted, method), decide(second, fitted, method))

    def test_calibration_ignores_test_suffix(self):
        rows = fixture()
        changed = [dict(r) for r in rows]
        changed[80]["value"] = .99
        self.assertEqual(fit_policy(rows[:65], 1), fit_policy(changed[:65], 1))

    def test_query_reveals_only_past_record(self):
        rows = fixture()
        case = dated_case(rows, 70, 3)
        self.assertLess(case["pending_date"], case["date"])
        self.assertGreater(case["pending_date"], case["source_date"])
        self.assertEqual(case["source_date"], rows[66]["date"])
        self.assertEqual(case["pending_date"], rows[69]["date"])

    def test_query_budget_and_equal_access(self):
        rows = fixture()
        fitted = fit_policy(rows[:65], 3)
        for method in ("query_every_abstention", "cev"):
            decisions = run_method(rows, 65, fitted, 3, method)
            for start in range(0, len(decisions), 5):
                self.assertLessEqual(sum(item["decision"]["queried"] for item in decisions[start:start+5]), 1)
                for item in decisions[start:start+5]:
                    if item["decision"]["queried"]:
                        self.assertLess(item["case"]["pending_date"], item["case"]["date"])

    def test_query_cost_on_unmeasured_date_is_counted(self):
        decisions = [
            {"case": {"target": None}, "decision": {"advice": None, "issued": False, "queried": True, "query_cost": QUERY_COST}},
            {"case": {"target": .2}, "decision": {"advice": 1, "issued": True, "queried": False, "query_cost": 0.0}},
        ]
        self.assertAlmostEqual(score(decisions, .25)["mean_declared_loss_measured_dates"], QUERY_COST)


if __name__ == "__main__":
    unittest.main()
