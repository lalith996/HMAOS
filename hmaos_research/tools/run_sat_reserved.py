"""Hash-freeze and once-score the reserved SAT advisory comparison."""

from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import date
import hashlib
import json
from pathlib import Path
import random

from hmaos.sat_advisory import (ABSTAIN_COST, DELAYS, FN_COST, FP_COST, METHODS,
                                PRIMARY_DELAY, QUERY_COST, fit, run, score)
from hmaos.sat_advisory_sources import load_rothamsted, load_virginia


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/sat_reserved"
OUT = ROOT / "results/sat_reserved"
PINS = (
    "docs/SAT_RESERVED_ADVISORY_PROTOCOL.md", "src/hmaos/sat_advisory.py",
    "src/hmaos/sat_advisory_sources.py", "tests/test_sat_advisory.py",
    "tools/run_sat_reserved.py", "data/raw/sat_reserved/rothamsted_sensor_moisture.xlsx",
    "data/raw/sat_reserved/virginia_sm.zip",
)
SIZES = {"rothamsted_sensor_moisture.xlsx": 2337248, "virginia_sm.zip": 4562697}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pinned() -> dict[str, str]:
    for name, expected in SIZES.items():
        if (RAW / name).stat().st_size != expected:
            raise ValueError(f"Unexpected source size: {name}")
    return {name: sha(ROOT / name) for name in PINS}


def freeze() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "freeze_manifest.json"
    if path.exists():
        raise FileExistsError("Freeze already exists")
    path.write_text(json.dumps({"date": "2026-10-17", "state": "local pre-score freeze; not public registration",
                                "source_values_inspected_before_freeze": False,
                                "development_sources": "previously inspected Karnataka and German GCEF",
                                "primary_delay": PRIMARY_DELAY, "candidate": "online_query",
                                "files_sha256": pinned()}, indent=2))
    print(f"Frozen: {path}")


def verify() -> dict:
    manifest = json.loads((OUT / "freeze_manifest.json").read_text())
    current = pinned()
    if current != manifest["files_sha256"]:
        raise ValueError("Frozen source, method, test, or protocol changed")
    return manifest


def loss(row: dict) -> tuple[float, int]:
    target, advice, threshold = row["target"], row["advice"], row["threshold"]
    value = QUERY_COST if row["queried"] else 0.0
    if target is None:
        return value, 0
    value += (ABSTAIN_COST if advice is None else
              FP_COST if advice == 1 and target >= threshold else
              FN_COST if advice == 0 and target < threshold else 0.0)
    return value, 1


def aggregate(rows: list[dict]) -> dict:
    measured = sum(r["measured_denominator"] for r in rows)
    scoreable_prob = [r for r in rows if r["target"] is not None and r["probability_low"] is not None]
    issued_measured = sum(r["target"] is not None and r["advice"] is not None for r in rows)
    return {"decision_dates": len(rows), "measured_targets": measured,
            "missing_targets": len(rows) - measured,
            "issued": sum(r["advice"] is not None for r in rows),
            "coverage_all_dates": sum(r["advice"] is not None for r in rows) / len(rows) if rows else None,
            "coverage_measured_dates": issued_measured / measured if measured else None,
            "queries": sum(r["queried"] for r in rows),
            "positive_reference": sum(r["target"] is not None and r["target"] < r["threshold"] for r in rows),
            "missed_positive": sum(r["target"] is not None and r["target"] < r["threshold"] and r["advice"] != 1 for r in rows),
            "false_positive": sum(r["target"] is not None and r["target"] >= r["threshold"] and r["advice"] == 1 for r in rows),
            "loss_per_measured_date": sum(r["loss_numerator"] for r in rows) / measured if measured else None,
            "brier_on_available_predictions": (sum((r["probability_low"] - int(r["target"] < r["threshold"])) ** 2
                                                   for r in scoreable_prob) / len(scoreable_prob) if scoreable_prob else None),
            "prediction_count": len(scoreable_prob)}


def bootstrap(source_rows: list[dict], draws: int = 2000) -> dict:
    primary = [r for r in source_rows if r["delay"] == PRIMARY_DELAY]
    dates = sorted({r["date"] for r in primary})
    if not dates:
        return {"status": "undefined"}
    origin = date.fromisoformat(dates[0])
    blocks = defaultdict(lambda: defaultdict(lambda: [0.0, 0]))
    for row in primary:
        key = (date.fromisoformat(row["date"]) - origin).days // 14
        blocks[key][row["method"]][0] += row["loss_numerator"]
        blocks[key][row["method"]][1] += row["measured_denominator"]
    keys = sorted(blocks)
    rng = random.Random(20261017)
    differences = []
    for _ in range(draws):
        totals = {m: [0.0, 0] for m in METHODS}
        for key in rng.choices(keys, k=len(keys)):
            for method in METHODS:
                pair = blocks[key][method]
                totals[method][0] += pair[0]
                totals[method][1] += pair[1]
        if min(v[1] for v in totals.values()) == 0:
            continue
        losses = {m: v[0] / v[1] for m, v in totals.items()}
        differences.append(min(losses[m] - losses["online_query"] for m in METHODS if m != "online_query"))
    if len(differences) < .95 * draws:
        return {"status": "insufficient_valid_draws", "valid_draws": len(differences)}
    differences.sort()
    return {"status": "descriptive_block_interval", "blocks": len(keys), "block_days": 14,
            "draws": len(differences), "seed": 20261017,
            "lower_95": differences[int(.025 * len(differences))],
            "upper_95": differences[min(len(differences) - 1, int(.975 * len(differences)))]}


def evaluate() -> None:
    manifest = verify()
    if (OUT / "report.json").exists():
        raise FileExistsError("A scored report already exists")
    sources = {}
    exclusions = []
    try:
        sources["Rothamsted"] = load_rothamsted(RAW / "rothamsted_sensor_moisture.xlsx")
    except Exception as exc:
        exclusions.append({"source": "Rothamsted", "reason": str(exc)})
    try:
        sources["Virginia"] = load_virginia(RAW / "virginia_sm.zip")
    except Exception as exc:
        exclusions.append({"source": "Virginia", "reason": str(exc)})
    records, calibration = [], {}
    for source, series in sorted(sources.items()):
        for name, rows in sorted(series.items()):
            split = max(1, int(len(rows) * .35))
            if (split < 30 or len(rows) - split < 30 or
                sum(r["value"] is not None for r in rows[:split]) < 30 or
                sum(r["value"] is not None for r in rows[split:]) < 30):
                exclusions.append({"source": source, "series": name,
                                   "reason": "fewer than 30 measured calibration or evaluation dates"})
                continue
            for delay in DELAYS:
                try:
                    fitted = fit(rows[:split], delay)
                except ValueError as exc:
                    exclusions.append({"source": source, "series": name, "delay": delay, "reason": str(exc)})
                    continue
                calibration[f"{name}:delay_{delay}"] = fitted
                for method in METHODS:
                    result = run(rows, split, fitted, delay, method)
                    metrics = score(result, fitted["threshold"])
                    if metrics["measured_targets"] == 0:
                        exclusions.append({"source": source, "series": name, "delay": delay,
                                           "method": method, "reason": "zero measured targets"})
                        continue
                    for item in result:
                        case, decision = item["case"], item["decision"]
                        record = {"source": source, "series": name, "date": case["date"],
                                  "year": case["date"][:4], "delay": delay, "method": method,
                                  "threshold": fitted["threshold"], "target": case["target"],
                                  "source_date": decision["source_date"], "age_after": decision["age_after"],
                                  "advice": decision["advice"], "queried": decision["queried"],
                                  "forecast": decision["forecast"],
                                  "probability_low": decision["probability_low"]}
                        numerator, denominator = loss(record)
                        record.update(loss_numerator=numerator, measured_denominator=denominator)
                        records.append(record)
    site_results = {}
    for source in ("Rothamsted", "Virginia"):
        selected = [r for r in records if r["source"] == source]
        if not selected:
            continue
        by_delay = {f"delay_{d}": {m: aggregate([r for r in selected if r["delay"] == d and r["method"] == m])
                                  for m in METHODS} for d in DELAYS}
        site_results[source] = {**by_delay, "bootstrap_primary": bootstrap(selected)}
    by_series_year = {}
    for key in sorted({(r["source"], r["series"], r["year"], r["delay"], r["method"]) for r in records}):
        by_series_year["|".join(map(str, key))] = aggregate(
            [r for r in records if (r["source"], r["series"], r["year"], r["delay"], r["method"]) == key])
    cap_violations = []
    for key in sorted({(r["series"], r["delay"], r["method"]) for r in records}):
        subset = sorted((r for r in records if (r["series"], r["delay"], r["method"]) == key),
                        key=lambda r: r["date"])
        for index in range(0, len(subset), 5):
            if sum(r["queried"] for r in subset[index:index + 5]) > 1:
                cap_violations.append({"series": key[0], "delay": key[1],
                                       "method": key[2], "start": subset[index]["date"]})
    complete = all(source in site_results and all(
        site_results[source][f"delay_{PRIMARY_DELAY}"][m]["measured_targets"] > 0 for m in METHODS)
        for source in ("Rothamsted", "Virginia"))
    success = bool(complete and not cap_violations and all(
        site_results[source]["bootstrap_primary"].get("lower_95", float("-inf")) > 0 and
        site_results[source][f"delay_{PRIMARY_DELAY}"]["online_query"]["coverage_all_dates"] >= .30 and
        all(site_results[source][f"delay_{PRIMARY_DELAY}"]["online_query"]["loss_per_measured_date"] <
            site_results[source][f"delay_{PRIMARY_DELAY}"][m]["loss_per_measured_date"]
            for m in METHODS if m != "online_query")
        for source in ("Rothamsted", "Virginia")))
    report = {"status": "once_scored" if complete else "source_support_incomplete",
              "freeze_manifest_sha256": sha(OUT / "freeze_manifest.json"),
              "primary_delay": PRIMARY_DELAY, "candidate": "online_query",
              "source_results": site_results, "by_series_year": by_series_year,
              "exclusions": exclusions, "success_rule_met": success,
              "query_cap_violations": cap_violations,
              "measured_farm_outcome": False,
              "query_access": "constructed retrieval of a recorded past value; no observed transmission times",
              "source_values_inspected_before_freeze": manifest["source_values_inspected_before_freeze"]}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "calibration.json").write_text(json.dumps(calibration, indent=2, allow_nan=False))
    (OUT / "decisions.jsonl").write_text("".join(json.dumps(r, allow_nan=False) + "\n" for r in records))
    (OUT / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False))
    print(json.dumps({"status": report["status"], "sources": list(site_results),
                      "rows": len(records), "exclusions": exclusions,
                      "success_rule_met": success}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("freeze", "verify", "evaluate"))
    choice = parser.parse_args().action
    if choice == "freeze":
        freeze()
    elif choice == "verify":
        verify()
        print("Freeze verified")
    else:
        evaluate()
