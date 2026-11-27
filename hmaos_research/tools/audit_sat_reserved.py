"""Independent row-level checks and figures for the once-scored SAT replay."""

from __future__ import annotations

from collections import defaultdict
from datetime import date
import hashlib
import json
from pathlib import Path

from hmaos.sat_advisory import ABSTAIN_COST, FN_COST, FP_COST, QUERY_COST


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/sat_reserved"


def inspect() -> dict:
    manifest = json.loads((OUT / "freeze_manifest.json").read_text())
    for relative, expected in manifest["files_sha256"].items():
        actual = hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()
        assert actual == expected, f"Frozen file changed: {relative}"
    report = json.loads((OUT / "report.json").read_text())
    assert report["freeze_manifest_sha256"] == hashlib.sha256(
        (OUT / "freeze_manifest.json").read_bytes()).hexdigest()
    rows = [json.loads(line) for line in (OUT / "decisions.jsonl").open()]
    cohorts = defaultdict(list)
    outcomes = defaultdict(set)
    for row in rows:
        key = (row["series"], row["delay"], row["method"])
        cohorts[key].append(row)
        outcomes[(row["series"], row["delay"], row["date"])].add(row["target"])
        if row["source_date"] is not None:
            assert row["source_date"] < row["date"], "Future or same-day evidence"
            assert row["age_after"] == (date.fromisoformat(row["date"]) -
                                        date.fromisoformat(row["source_date"])).days
        assert row["age_after"] is None or row["age_after"] <= 30, "Stale evidence used"
        target, advice = row["target"], row["advice"]
        recalculated = QUERY_COST * bool(row["queried"])
        if target is not None:
            recalculated += (ABSTAIN_COST if advice is None else
                             FP_COST if advice == 1 and target >= row["threshold"] else
                             FN_COST if advice == 0 and target < row["threshold"] else 0.0)
        assert abs(recalculated - row["loss_numerator"]) < 1e-10
        assert row["measured_denominator"] == int(target is not None)
    assert all(len(values) == 1 for values in outcomes.values()), "Methods received unequal targets"
    cap_violations = 0
    for key, items in cohorts.items():
        items.sort(key=lambda item: item["date"])
        assert len({item["date"] for item in items}) == len(items), f"Duplicate date: {key}"
        for start in range(0, len(items), 5):
            cap_violations += sum(item["queried"] for item in items[start:start+5]) > 1
        source = items[0]["source"]
        summary = report["source_results"][source][f"delay_{key[1]}"][key[2]]
        # Report is a source aggregate; verify it below after grouping streams.
        assert summary["measured_targets"] >= sum(item["measured_denominator"] for item in items)
    assert cap_violations == 0
    for source, results in report["source_results"].items():
        for delay in (0, 1, 3):
            for method, published in results[f"delay_{delay}"].items():
                items = [r for r in rows if r["source"] == source and
                         r["delay"] == delay and r["method"] == method]
                measured = sum(r["target"] is not None for r in items)
                assert measured == published["measured_targets"]
                assert sum(r["queried"] for r in items) == published["queries"]
                assert sum(r["advice"] is not None for r in items) == published["issued"]
                if measured:
                    assert abs(sum(r["loss_numerator"] for r in items) / measured -
                               published["loss_per_measured_date"]) < 1e-10
    result = {"status": "passed", "decision_rows": len(rows),
              "cohorts": len(cohorts), "unique_decision_targets": len(outcomes),
              "future_or_same_day_sources": 0, "stale_sources": 0,
              "query_cap_violations": cap_violations,
              "report_sha256": hashlib.sha256((OUT / "report.json").read_bytes()).hexdigest()}
    (OUT / "independent_audit.json").write_text(json.dumps(result, indent=2))
    return result


def figures() -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    report = json.loads((OUT / "report.json").read_text())
    methods = ["persistence", "cost_persistence", "query_persistence",
               "cost_trend", "query_trend", "calibrated_query", "online_query"]
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), sharex=True)
    for ax, source in zip(axes, ("Rothamsted", "Virginia")):
        data = report["source_results"][source]["delay_1"]
        values = [data[method]["loss_per_measured_date"] for method in methods]
        colors = ["#155e75" if method == "online_query" else "#94a3b8" for method in methods]
        ax.barh(methods[::-1], values[::-1], color=colors[::-1])
        ax.set_title(f"{source}: one-day added delay")
        ax.set_xlabel("Declared loss per measured date (lower is better)")
        ax.grid(axis="x", alpha=.2)
    fig.suptitle("Reserved agricultural sensor replay: all prespecified methods")
    fig.tight_layout()
    fig.savefig(OUT / "primary_loss_by_site.png", dpi=200)
    fig.savefig(OUT / "primary_loss_by_site.svg")
    plt.close(fig)

    names, online_minus_persistence, online_minus_query = [], [], []
    for treatment in ("Corn_Full_irr", "Corn_No_irr", "Corn_Precision",
                      "Cotton_Full_irr", "Cotton_No_irr"):
        prefix = f"Virginia|Virginia:{treatment}:SM_1|2021|1|"
        series = report["by_series_year"]
        if prefix + "online_query" not in series:
            continue
        names.append(treatment.replace("_", " "))
        current = series[prefix + "online_query"]["loss_per_measured_date"]
        online_minus_persistence.append(current - series[prefix + "persistence"]["loss_per_measured_date"])
        online_minus_query.append(current - series[prefix + "query_persistence"]["loss_per_measured_date"])
    fig, ax = plt.subplots(figsize=(9, 4.8))
    places = list(range(len(names)))
    ax.barh([x - .18 for x in places], online_minus_persistence, height=.35,
            label="online − persistence", color="#155e75")
    ax.barh([x + .18 for x in places], online_minus_query, height=.35,
            label="online − request every abstention", color="#d97706")
    ax.set_yticks(places, names)
    ax.axvline(0, color="black", linewidth=.8)
    ax.set_xlabel("Difference in declared loss (negative favours online)")
    ax.set_title("Virginia treatment streams: mixed results within one setting")
    ax.legend(frameon=False)
    ax.grid(axis="x", alpha=.2)
    fig.tight_layout()
    fig.savefig(OUT / "virginia_treatment_differences.png", dpi=200)
    fig.savefig(OUT / "virginia_treatment_differences.svg")
    plt.close(fig)


if __name__ == "__main__":
    print(json.dumps(inspect(), indent=2))
    figures()
