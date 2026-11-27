"""Freeze and once-score the reserved external evidence-value comparison."""

from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import random
from math import sqrt

from hmaos.evidence_value import (
    ABSTAIN_COST, DELAYS, FALSE_NEGATIVE_COST, FALSE_POSITIVE_COST, METHODS,
    PRIMARY_DELAY, QUERY_COST, fit_policy, run_method, score,
    finite_quantile,
)
from hmaos.evidence_value_sources import load_germany_daily, load_karnataka_daily


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/evidence_value_external"
OUT = ROOT / "results/evidence_value_external"
PINNED = [
    "docs/EVIDENCE_VALUE_POLICY_FREEZE.md",
    "src/hmaos/evidence_value.py",
    "src/hmaos/evidence_value_sources.py",
    "tools/run_evidence_value_external.py",
    "tests/test_evidence_value.py",
    "data/raw/evidence_value_external/source_metadata.json",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def files_to_pin() -> dict[str, str]:
    paths = [ROOT / name for name in PINNED]
    paths.extend(sorted((RAW / "karnataka").glob("*")))
    paths.extend(sorted((RAW / "germany").glob("*")))
    if not paths or any(not path.is_file() for path in paths):
        raise FileNotFoundError("A frozen code, mapping or raw source file is missing")
    return {str(path.relative_to(ROOT)): sha(path) for path in paths}


def freeze() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "freeze_manifest.json"
    if path.exists():
        raise FileExistsError("Freeze exists; it cannot be silently replaced")
    manifest = {
        "date": "2026-10-14",
        "state": "local pre-external-outcome freeze; not external preregistration",
        "protocol": "docs/EVIDENCE_VALUE_POLICY_FREEZE.md",
        "primary_delay": PRIMARY_DELAY,
        "methods": list(METHODS),
        "files": files_to_pin(),
        "external_numeric_outcomes_read_at_freeze": False,
    }
    path.write_text(json.dumps(manifest, indent=2))
    print(json.dumps({"status": "frozen", "files": len(manifest["files"]), "path": str(path)}, indent=2))


def verify_freeze() -> dict:
    manifest = json.loads((OUT / "freeze_manifest.json").read_text())
    current = files_to_pin()
    if current != manifest["files"]:
        changed = sorted(k for k in set(current) | set(manifest["files"]) if current.get(k) != manifest["files"].get(k))
        raise ValueError(f"Freeze mismatch: {changed}")
    return manifest


def cost(item: dict, threshold: float) -> tuple[float, int]:
    """Loss numerator and denominator; queries on missing dates still cost."""
    case, decision = item["case"], item["decision"]
    total = QUERY_COST if decision["queried"] else 0.0
    target = case["target"]
    if target is None:
        return total, 0
    advice = decision["advice"]
    if advice is None:
        total += ABSTAIN_COST
    elif advice == 1 and target >= threshold:
        total += FALSE_POSITIVE_COST
    elif advice == 0 and target < threshold:
        total += FALSE_NEGATIVE_COST
    return total, 1


def combine_scores(rows: list[dict]) -> dict:
    if not rows:
        return {"dates": 0, "measured_targets": 0, "mean_declared_loss_measured_dates": None}
    dates = sum(v["metrics"]["dates"] for v in rows)
    measured = sum(v["metrics"]["measured_targets"] for v in rows)
    def count(key):
        return sum(v["metrics"][key] for v in rows)
    total_loss = sum(v["metrics"]["mean_declared_loss_measured_dates"] * v["metrics"]["measured_targets"] for v in rows if v["metrics"]["measured_targets"])
    return {
        "dates": dates, "measured_targets": measured,
        "issued": count("issued"), "scored_issued": count("scored_issued"),
        "coverage_all_dates": count("issued") / dates if dates else None,
        "coverage_measured_dates": count("scored_issued") / measured if measured else None,
        "positive_reference_targets": count("positive_reference_targets"),
        "positive_reference_prevalence": count("positive_reference_targets") / measured if measured else None,
        "missed_positive_reference": count("missed_positive_reference"),
        "false_positive_advice": count("false_positive_advice"),
        "queries": count("queries"),
        "queries_returned_under_ideal_access": count("queries"),
        "advice_after_query": sum(v["advice_after_query"] for v in rows),
        "policy_disagreement_scored": (
            sum(v["metrics"]["policy_disagreement_scored"] * v["metrics"]["scored_issued"]
                for v in rows if v["metrics"]["scored_issued"])
            / count("scored_issued") if count("scored_issued") else None
        ),
        "interval_coverage": (
            sum(v["interval_hits"] for v in rows) / sum(v["interval_scoreable"] for v in rows)
            if sum(v["interval_scoreable"] for v in rows) else None
        ),
        "interval_scoreable": sum(v["interval_scoreable"] for v in rows),
        "mean_declared_loss_measured_dates": total_loss / measured if measured else None,
    }


def minimum_improvement_bootstrap(source_rows: list[dict], n_draws: int = 2000) -> dict:
    """Resample calendar blocks with every plot in a block kept together."""
    target_rows = [r for r in source_rows if r["delay"] == PRIMARY_DELAY]
    dates = sorted({r["date"] for r in target_rows})
    if not dates:
        return {"status": "undefined"}
    from datetime import date
    origin = date.fromisoformat(dates[0])
    blocks: dict[int, dict[str, list[float]]] = defaultdict(lambda: defaultdict(lambda: [0.0, 0.0]))
    for row in target_rows:
        block = (date.fromisoformat(row["date"]) - origin).days // 14
        pair = blocks[block][row["method"]]
        pair[0] += row["loss_numerator"]
        pair[1] += row["measured_denominator"]
    block_ids = sorted(blocks)
    rng = random.Random(20261014)
    draws = []
    for _ in range(n_draws):
        selected = rng.choices(block_ids, k=len(block_ids))
        totals = {method: [0.0, 0.0] for method in METHODS}
        for block in selected:
            for method in METHODS:
                part = blocks[block][method]
                totals[method][0] += part[0]
                totals[method][1] += part[1]
        if min(v[1] for v in totals.values()) <= 0:
            continue
        losses = {method: v[0] / v[1] for method, v in totals.items()}
        draws.append(min(losses[method] - losses["cev"] for method in METHODS if method != "cev"))
    if len(draws) < n_draws * .95:
        return {"status": "insufficient_measured_blocks", "valid_draws": len(draws)}
    draws.sort()
    return {"status": "descriptive_calendar_block_interval", "block_days": 14,
            "draws": len(draws), "seed": 20261014,
            "lower_95": draws[int(.025 * len(draws))],
            "upper_95": draws[min(len(draws)-1, int(.975 * len(draws)))],
            "definition": "minimum paired improvement over all five baselines, recomputed in each draw"}


def evaluate() -> None:
    manifest = verify_freeze()
    if (OUT / "report.json").exists():
        raise FileExistsError("External score already exists; a silent retest is forbidden")
    series = {}
    exclusions = []
    try:
        series["Karnataka:Berambadi:15cm"] = ("Karnataka", load_karnataka_daily(RAW / "karnataka"), "2023-01-01")
    except Exception as exc:
        exclusions.append({"source": "Karnataka", "reason": str(exc)})
    try:
        germany = load_germany_daily(RAW / "germany/SoilMoisture.zip")
        for plot, rows in germany.items():
            split = max(1, int(len(rows) * .35))
            if split < 30 or len(rows) - split < 30 or sum(r["value"] is not None for r in rows[:split]) < 30 or sum(r["value"] is not None for r in rows[split:]) < 30:
                exclusions.append({"source": "Germany", "plot": plot, "reason": "fewer than 30 measured dates in calibration or test"})
                continue
            series[f"Germany:{plot}:10cm"] = ("Germany", rows, rows[split]["date"])
    except Exception as exc:
        exclusions.append({"source": "Germany", "reason": str(exc)})

    details = []
    summaries = []
    calibration = {}
    for key, (source, rows, first_test_date) in sorted(series.items()):
        start = next((i for i, row in enumerate(rows) if row["date"] >= first_test_date), len(rows))
        cal_rows = rows[:start]
        if len(cal_rows) < 30 or sum(r["value"] is not None for r in cal_rows) < 30:
            exclusions.append({"source": source, "series": key, "reason": "fewer than 30 measured calibration dates"})
            continue
        season_by_date = {r["date"]: r.get("season") for r in rows}
        for delay in DELAYS:
            try:
                fitted = fit_policy(cal_rows, delay)
            except ValueError as exc:
                exclusions.append({"source": source, "series": key, "delay": delay, "reason": str(exc)})
                continue
            calibration[f"{key}:delay_{delay}"] = fitted
            width_unit = finite_quantile((abs(v) for v in fitted["residuals"]), .90)
            for method in METHODS:
                decisions = run_method(rows, start, fitted, delay, method)
                metrics = score(decisions, fitted["threshold"])
                interval_rows = [item for item in decisions if item["case"]["target"] is not None and item["case"]["last_value"] is not None]
                hits = sum(abs(item["case"]["target"] - item["case"]["last_value"]) <= width_unit * sqrt(item["case"]["age"]) for item in interval_rows)
                summaries.append({"source": source, "series": key, "delay": delay, "method": method,
                                  "metrics": metrics, "advice_after_query": sum(item["decision"]["queried"] and item["decision"]["issued"] for item in decisions),
                                  "interval_hits": hits, "interval_scoreable": len(interval_rows)})
                for item in decisions:
                    numerator, denominator = cost(item, fitted["threshold"])
                    case = item["case"]
                    interval_hit = (abs(case["target"] - case["last_value"]) <= width_unit * sqrt(case["age"])) if case["target"] is not None and case["last_value"] is not None else None
                    details.append({"source": source, "series": key, "date": item["case"]["date"],
                                    "year": item["case"]["date"][:4],
                                    "season": season_by_date[item["case"]["date"]],
                                    "delay": delay, "method": method, "threshold": fitted["threshold"],
                                    "target": item["case"]["target"], "age": item["case"]["age"],
                                    "source_date": item["decision"]["source_date"],
                                    "advice": item["decision"]["advice"],
                                    "queried": item["decision"]["queried"],
                                    "interval_hit": interval_hit,
                                    "loss_numerator": numerator, "measured_denominator": denominator})

    by_source = {}
    for source in sorted({v["source"] for v in summaries}):
        by_source[source] = {}
        for delay in DELAYS:
            by_source[source][f"delay_{delay}"] = {
                method: combine_scores([v for v in summaries if v["source"] == source and v["delay"] == delay and v["method"] == method])
                for method in METHODS
            }
        by_source[source]["bootstrap_primary_delay"] = minimum_improvement_bootstrap([v for v in details if v["source"] == source])
    by_year_season = {}
    for key in sorted({(r["source"], r["series"], r["year"], r["season"] or "unlabelled", r["delay"], r["method"]) for r in details}):
        selected = [r for r in details if (r["source"], r["series"], r["year"], r["season"] or "unlabelled", r["delay"], r["method"]) == key]
        denom = sum(r["measured_denominator"] for r in selected)
        by_year_season["|".join(map(str, key))] = {
            "dates": len(selected), "measured_targets": denom,
            "issued": sum(r["advice"] is not None for r in selected),
            "coverage_all_dates": sum(r["advice"] is not None for r in selected) / len(selected) if selected else None,
            "positive_reference_targets": sum(r["target"] is not None and r["target"] < r["threshold"] for r in selected),
            "missed_positive_reference": sum(r["target"] is not None and r["target"] < r["threshold"] and r["advice"] != 1 for r in selected),
            "false_positive_advice": sum(r["target"] is not None and r["target"] >= r["threshold"] and r["advice"] == 1 for r in selected),
            "queries": sum(r["queried"] for r in selected),
            "interval_scoreable": sum(r["interval_hit"] is not None for r in selected),
            "interval_coverage": (sum(r["interval_hit"] for r in selected if r["interval_hit"] is not None) /
                                  sum(r["interval_hit"] is not None for r in selected)) if any(r["interval_hit"] is not None for r in selected) else None,
            "mean_declared_loss_measured_dates": sum(r["loss_numerator"] for r in selected) / denom if denom else None,
        }

    required_sources = {"Karnataka", "Germany"}
    complete = required_sources.issubset(by_source) and all(
        by_source[s][f"delay_{PRIMARY_DELAY}"][m]["measured_targets"] > 0
        for s in required_sources for m in METHODS
    )
    superiority = complete and all(
        by_source[s]["bootstrap_primary_delay"].get("lower_95", float("-inf")) > 0
        and by_source[s][f"delay_{PRIMARY_DELAY}"]["cev"]["coverage_all_dates"] >= .30
        and all(by_source[s][f"delay_{PRIMARY_DELAY}"]["cev"]["mean_declared_loss_measured_dates"] <
                by_source[s][f"delay_{PRIMARY_DELAY}"][m]["mean_declared_loss_measured_dates"]
                for m in METHODS if m != "cev")
        for s in required_sources
    )
    report = {
        "status": "external_once_scored" if complete else "external_support_incomplete",
        "freeze_manifest_sha256": sha(OUT / "freeze_manifest.json"),
        "prospective_external_outcomes_before_method_freeze": False,
        "journal_readiness_certified": False, "measured_farm_outcome": False,
        "query_access": "constructed ideal retrieval of one already observed past record; no measured telemetry",
        "primary_delay": PRIMARY_DELAY, "primary_metric": "declared loss per measured-target date, all query costs included",
        "source_results": by_source, "by_year_season": by_year_season,
        "series_summaries": summaries, "exclusions": exclusions,
        "success_rule_met": bool(superiority),
        "source_support_complete": bool(complete),
        "capped_mm_rule": "Retained in original separate equal-gate review; not comparable to this binary point-sensor policy",
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "calibration.json").write_text(json.dumps(calibration, indent=2))
    (OUT / "decisions.jsonl").write_text("".join(json.dumps(v) + "\n" for v in details))
    (OUT / "report.json").write_text(json.dumps(report, indent=2))
    print(json.dumps({"status": report["status"], "sources": list(by_source),
                      "series": len(series), "decision_rows": len(details),
                      "success_rule_met": report["success_rule_met"], "exclusions": exclusions}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("freeze", "evaluate", "verify"))
    action = parser.parse_args().action
    if action == "freeze":
        freeze()
    elif action == "verify":
        verify_freeze()
        print("Freeze verified")
    else:
        evaluate()
