"""Post-score independent saved-decision arithmetic and chronology audit."""
from collections import defaultdict
from datetime import date, timedelta
import json
import math

from run_sat_flux import OUT, verify, sha, write, BASE


def audit():
    freeze = verify()
    report = json.loads((OUT/"reserved_report.json").read_text())
    rows = [json.loads(s) for s in (OUT/"reserved_decisions.jsonl").read_text().splitlines()]
    violations = []
    def check(ok, text):
        if not ok:
            violations.append(text)
    check(sha(OUT/"reserved_decisions.jsonl") == report["decisions_sha256"], "Decisions hash differs")
    for path, expected in report["raw_sha256"].items():
        check(sha(BASE/path) == expected, f"Changed source {path}")
    groups = defaultdict(list)
    for r in rows:
        groups[(r["case"]["experiment"], r["method"])].append(r)
    reference = {}
    counts = {}
    for (e, m), group in groups.items():
        keys = [(r["case"]["plot"], r["case"]["date"]) for r in group]
        check(len(keys) == len(set(keys)), f"Duplicate decisions {e}/{m}")
        targets = {k: r["case"]["target"] for k, r in zip(keys, group)}
        if e not in reference:
            reference[e] = targets
        check(reference[e] == targets, f"Unequal targets {e}/{m}")
        fp = fn = abstain = correct = requests = positive_abstain = 0
        for r in group:
            c, d = r["case"], r["decision"]
            now = date.fromisoformat(c["date"])
            if c["last_date"]:
                check((now-date.fromisoformat(c["last_date"])).days >= 10, "Routine observation arrived early")
            if c["pending_date"]:
                check(0 < (now-date.fromisoformat(c["pending_date"])).days < 10, "Invalid pending age")
            if d["queried"]:
                check(c["index"] % 4 == 0 and c["pending_date"] is not None, "Unauthorized request opportunity")
            if d["used_date"]:
                check(d["used_date"] == (c["pending_date"] if d["queried"] else c["last_date"]), "Wrong used date")
                check(d["used_date"] < c["date"], "Current/future observation used")
            p = d["probability"]
            check(p is None or (math.isfinite(p) and 0 <= p <= 1), "Invalid probability")
            event = c["target"] >= .65
            a = d["advice"]
            requests += d["queried"]
            if a is None:
                abstain += 1
                positive_abstain += event
            elif bool(a) == event:
                correct += 1
            elif a == 1:
                fp += 1
            else:
                fn += 1
        n = len(group)
        recomputed = {"decisions": n, "correct": correct, "false_alarms": fp,
            "missed_alerts": fn, "abstentions": abstain, "queries": requests,
            "positive_targets": sum(v >= .65 for v in targets.values()),
            "abstained_positive_targets": positive_abstain,
            "coverage": (n-abstain)/n,
            "loss_per_decision": (2*fp+4*fn+.6*abstain+.12*requests)/n}
        expected = report["by_experiment"][e][m]
        for k, v in recomputed.items():
            check(math.isclose(v, expected[k], abs_tol=1e-10), f"Metric mismatch {e}/{m}/{k}")
        counts[f"{e}/{m}"] = recomputed
        if m.startswith("flux_online"):
            _, _, shrink, window = m.split("_")
            shrink, window = int(shrink), int(window)
            for r in group:
                d = r["decision"]
                now = date.fromisoformat(r["case"]["date"])
                mature = [x for x in group if x["decision"]["forecast"] is not None and
                    now-timedelta(days=window) <= date.fromisoformat(x["case"]["date"]) <= now-timedelta(days=10)]
                check(d["matured_targets"] == len(mature), "Feedback count mismatch")
                if d["forecast"] is not None:
                    correction = sum(x["case"]["target"]-(x["decision"]["forecast"]-
                                     x["decision"]["online_bias"]) for x in mature)/(len(mature)+shrink)
                    check(math.isclose(d["online_bias"], correction, abs_tol=1e-10), "Online feedback timing/bias mismatch")
    for e, comp in report["primary_comparison"].items():
        scores = report["by_experiment"][e]
        candidate = report["candidate"]
        best = min((m for m in scores if m != candidate), key=lambda m: scores[m]["loss_per_decision"])
        delta = scores[best]["loss_per_decision"]-scores[candidate]["loss_per_decision"]
        check(best == comp["best_baseline"] and math.isclose(delta, comp["advantage"], abs_tol=1e-10), "Primary comparison mismatch")
    result = {"status": "PASS" if not violations else "FAIL", "violations": violations,
              "method_decisions": len(rows), "unique_plot_dates": sum(len(v) for v in reference.values()),
              "counts": counts, "freeze_sha256": sha(OUT/"freeze.json"),
              "report_sha256": sha(OUT/"reserved_report.json"), "audit_script_sha256": sha(__import__('pathlib').Path(__file__)),
              "scope": "Saved arithmetic, common targets, observation/request chronology, delayed online correction and frozen input integrity; not field efficacy or real receipt-time validation"}
    write(OUT/"independent_audit.json", result)
    print(json.dumps({k: v for k, v in result.items() if k != "counts"}, indent=2))
    if violations:
        raise SystemExit(1)


if __name__ == "__main__":
    audit()
