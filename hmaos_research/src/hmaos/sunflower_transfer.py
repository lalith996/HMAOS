"""Predeclared no-refit transfer check on independent-crop measured water states."""

from __future__ import annotations

from collections import defaultdict
from datetime import date, timedelta
import json
from pathlib import Path
import random
from statistics import mean

from .twin_replay import _replay, _metrics
from .usda_sunflower import SUNFLOWER_DOI, sunflower_daily_rows


def _eligible(days: list[dict]) -> str | None:
    measured = [i for i, row in enumerate(days) if row["measured_deficit_mm"] is not None]
    if len(measured) < 2:
        return "fewer_than_two_measured_targets"
    span = days[measured[0]:measured[-1] + 1]
    if len({row["date"] for row in span}) != len(span):
        return "duplicate_dates"
    for current, next_row in zip(span, span[1:]):
        if date.fromisoformat(next_row["date"]) != date.fromisoformat(current["date"]) + timedelta(days=1):
            return "calendar_gap"
    if any(row["measured_deficit_mm"] is not None and row["measured_deficit_mm"] < 0 for row in span):
        return "negative_measured_deficit"
    for row in span[1:]:
        if any(row[key] is None or row[key] < 0 for key in
               ("precip_gross_mm", "irrigation_gross_mm", "reference_et_mm", "canopy_coefficient")):
            return "missing_or_negative_daily_input"
        if row["canopy_coefficient"] > 1:
            return "cover_outside_0_to_100pct"
    return None


def _year_block_interval(rows: list[dict], *, seed: int = 20260930, draws: int = 2000) -> list[float]:
    groups = defaultdict(list)
    for row in rows:
        groups[row["year"]].append(row)
    years = sorted(groups)
    rng = random.Random(seed)
    values = []
    for _ in range(draws):
        sample = [row for _ in years for row in groups[rng.choice(years)]]
        values.append(mean(abs(row["persistence_mm"] - row["measured_deficit_mm"])
                           - abs(row["prediction_mm"] - row["measured_deficit_mm"])
                           for row in sample))
    values.sort()
    return [values[int(.025 * (draws - 1))], values[int(.975 * (draws - 1))]]


def evaluate_sunflower_transfer(directory: Path, destination: Path) -> dict:
    groups = defaultdict(list)
    for row in sunflower_daily_rows(directory):
        groups[(row["year"], row["treatment_code"])].append(row)
    eligible, excluded = {}, []
    for key, days in sorted(groups.items()):
        days.sort(key=lambda row: row["date"])
        reason = _eligible(days)
        if reason:
            excluded.append({"year": key[0], "treatment_code": key[1], "reason": reason})
        else:
            eligible[key] = days
    if not eligible:
        raise ValueError("No eligible sunflower treatment-years; see source availability")
    summary, predictions = {}, []
    for name, cadence in (("every_measurement", 0), ("never", None)):
        rows = [prediction for key in sorted(eligible)
                for prediction in _replay(eligible[key], cadence, 1.0, 1.0, name)]
        summary[name] = {**_metrics(rows),
                         "year_block_bootstrap_95pct_mae_improvement_mm": _year_block_interval(rows),
                         "by_year": {str(year): {"n_targets": sum(row["year"] == year for row in rows),
                                                "mae_mm": mean(abs(row["prediction_mm"] - row["measured_deficit_mm"])
                                                               for row in rows if row["year"] == year)}
                                     for year in sorted({row["year"] for row in rows})}}
        predictions.extend(rows)
    report = {"status": "fixed_rule_cross_crop_retrospective_transfer", "source_doi": SUNFLOWER_DOI,
              "predeclared_protocol": "docs/SUNFLOWER_TRANSFER_PROTOCOL.md",
              "source_treatment_years": len(groups), "eligible_treatment_years": len(eligible),
              "excluded_treatment_years": excluded, "evaluated_years": sorted({year for year, _ in eligible}),
              "schedules": summary,
              "target": "measured fixed-depth 1350 mm soil-water deficit, treatment level",
              "crop_demand_proxy": "alfalfa-reference ET times source interpolated canopy-cover fraction",
              "leakage_guard": "Source modeled deficit, calibrated Kcb, water-balance Kcb, calculated ET and stress coefficient excluded",
              "limitations": ["Same research farm as maize; this is cross-crop/season transfer, not independent-site transfer.",
                              "Interpolated cover uses whole-season cover measurements and is not an operational forecast.",
                              "Cover fraction is an uncalibrated sunflower demand proxy, not a validated crop coefficient.",
                              "Measured-deficit labels depend on source-estimated seasonal field capacity, which was adjusted as needed.",
                              "Recorded future daily weather and irrigation make this retrospective state reconstruction.",
                              "No HMAOS intervention, yield or economic outcome is tested."]}
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    with (destination / "predictions.jsonl").open("w") as stream:
        for row in predictions:
            stream.write(json.dumps(row, sort_keys=True) + "\n")
    return report
