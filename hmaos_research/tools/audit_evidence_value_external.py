"""Independent accounting check and readable summaries for the preserved run.

This reads frozen outputs. It never refits the policy or changes predictions.
"""

from __future__ import annotations

from collections import defaultdict
import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "results/evidence_value_external_parser_amendment"
METHODS = ("persistence", "age_one", "interval_stable", "loss_no_query", "query_every_abstention", "cev")


def corrected_series(value: str) -> str:
    return value.replace(":10cm", ":0-15cm-layer")


def main() -> None:
    report = json.loads((RESULT / "report.json").read_text())
    calibration = json.loads((RESULT / "calibration.json").read_text())
    rows = [json.loads(line) for line in (RESULT / "decisions.jsonl").open()]
    groups = defaultdict(list)
    for row in rows:
        groups[(row["source"], row["series"], row["delay"], row["method"])].append(row)
        assert row["source_date"] is None or row["source_date"] < row["date"]
        expected = .12 if row["queried"] else 0.0
        target, action, threshold = row["target"], row["advice"], row["threshold"]
        if target is not None:
            if action is None:
                expected += .60
            elif action == 1 and target >= threshold:
                expected += 2.0
            elif action == 0 and target < threshold:
                expected += 4.0
        assert abs(row["loss_numerator"] - expected) < 1e-10, row
        assert row["measured_denominator"] == int(target is not None)
    assert len(rows) == sum(len(v) for v in groups.values())
    assert set(r["method"] for r in rows) == set(METHODS)
    by_source = defaultdict(lambda: defaultdict(list))
    by_year = defaultdict(list)
    for (source, series, delay, method), values in groups.items():
        values.sort(key=lambda x: x["date"])
        assert len(values) == len({x["date"] for x in values})
        assert all(abs(v["threshold"] - calibration[f"{series}:delay_{delay}"]["threshold"]) < 1e-12 for v in values)
        if method in ("query_every_abstention", "cev"):
            for start in range(0, len(values), 5):
                assert sum(v["queried"] for v in values[start:start+5]) <= 1
        by_source[(source, delay)][method].extend(values)
        for value in values:
            by_year[(source, corrected_series(series), value["year"], delay, method)].append(value)
    for (source, delay), methods in by_source.items():
        assert set(methods) == set(METHODS)
        assert {tuple(sorted((r["series"], r["date"]) for r in v)) for v in methods.values()}.__len__() == 1
        for method, values in methods.items():
            measured = sum(v["measured_denominator"] for v in values)
            loss = sum(v["loss_numerator"] for v in values) / measured
            published = report["source_results"][source][f"delay_{delay}"][method]
            assert measured == published["measured_targets"]
            assert len(values) == published["dates"]
            assert abs(loss - published["mean_declared_loss_measured_dates"]) < 1e-10
            assert sum(v["queried"] for v in values) == published["queries"]
    initial = json.loads((ROOT / "results/evidence_value_external/report.json").read_text())
    assert initial["source_results"]["Karnataka"] == report["source_results"]["Karnataka"]
    output = RESULT / "primary_by_year.csv"
    with output.open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(("source", "series", "year", "method", "decision_dates", "measured_targets",
                         "coverage_all_dates", "queries", "false_positive_advice", "missed_positive_reference",
                         "declared_loss_per_measured_date"))
        for (source, series, year, delay, method), values in sorted(by_year.items()):
            if delay != 1:
                continue
            measured = sum(v["measured_denominator"] for v in values)
            writer.writerow((source, series, year, method, len(values), measured,
                             sum(v["advice"] is not None for v in values) / len(values),
                             sum(v["queried"] for v in values),
                             sum(v["target"] is not None and v["target"] >= v["threshold"] and v["advice"] == 1 for v in values),
                             sum(v["target"] is not None and v["target"] < v["threshold"] and v["advice"] != 1 for v in values),
                             sum(v["loss_numerator"] for v in values) / measured if measured else ""))
    audit = {
        "status": "passed", "decision_rows": len(rows), "series_delay_method_groups": len(groups),
        "checks": ["independent loss arithmetic", "one source date before each decision", "query limit",
                   "threshold equals calibration", "matched decision dates across methods", "published aggregation",
                   "original and amended Karnataka outputs identical"],
        "known_output_label_correction": "Original frozen runner labels German 0-15 cm layer as ':10cm'; CSV corrects label only, not measurements or scores",
        "primary_by_year": str(output.relative_to(ROOT)),
    }
    (RESULT / "audit.json").write_text(json.dumps(audit, indent=2))
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()
