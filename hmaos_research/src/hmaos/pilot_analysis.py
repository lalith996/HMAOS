"""Refuses efficacy estimates until all assigned real plots have harvest closeout."""

from __future__ import annotations

from collections import defaultdict
import json
from pathlib import Path
import random
import sqlite3
from statistics import mean


def _effect(strata: dict, assignments: dict) -> float:
    total = sum(len(rows) for rows in strata.values())
    weighted = 0.0
    for rows in strata.values():
        active = [row["yield_kg_m2"] for row in rows if assignments[row["key"]] == "hmaos"]
        control = [row["yield_kg_m2"] for row in rows if assignments[row["key"]] == "standard_practice"]
        if not active or not control:
            raise ValueError("Each stratum requires both trial arms")
        weighted += len(rows) / total * (mean(active) - mean(control))
    return weighted


def analyze_pilot(database: Path, destination: Path, *, seed: int = 20260929,
                  permutations: int = 5000) -> dict:
    if not database.exists():
        raise FileNotFoundError(database)
    connection = sqlite3.connect(f"file:{database}?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    try:
        plots = [dict(row) for row in connection.execute("SELECT * FROM plots")]
        events = [dict(row) for row in connection.execute("SELECT * FROM events")]
    finally:
        connection.close()
    destination.mkdir(parents=True, exist_ok=True)
    if not plots:
        report = {"status": "no_real_plots", "primary_effect": None}
    else:
        by_plot = defaultdict(list)
        for event in events:
            by_plot[(event["farm_id"], event["plot_id"])].append(event)
        missing = []
        rows = []
        for plot in plots:
            key = (plot["farm_id"], plot["plot_id"])
            actual = by_plot[key]
            harvest = [event for event in actual if event["event_type"] == "harvest"
                       and event["variable"] == "fresh_mass" and event["unit"] == "kg"]
            closeout = [event for event in actual if event["event_type"] == "harvest_closeout"
                        and event["variable"] == "complete"]
            if not harvest or not closeout or max(event["observed_at_utc"] for event in closeout) < max(event["observed_at_utc"] for event in harvest):
                missing.append({"farm_id": plot["farm_id"], "plot_id": plot["plot_id"],
                                "has_harvest": bool(harvest), "has_valid_closeout": bool(closeout)})
                continue
            rows.append({"key": key, "farm_id": plot["farm_id"], "block_id": plot["block_id"],
                         "plot_id": plot["plot_id"], "crop": plot["crop"], "arm": plot["arm"],
                         "cropped_area_m2": plot["cropped_area_m2"],
                         "fresh_mass_kg": sum(event["value"] for event in harvest),
                         "yield_kg_m2": sum(event["value"] for event in harvest) / plot["cropped_area_m2"]})
        if missing:
            report = {"status": "incomplete_real_field_outcomes", "assigned_plots": len(plots),
                      "complete_plots": len(rows), "missing_or_unclosed_plots": missing,
                      "primary_effect": None,
                      "reason": "No intention-to-treat estimate until every assigned plot has a verified harvest and closeout, including true zero harvests."}
        else:
            strata = defaultdict(list)
            for row in rows:
                strata[(row["farm_id"], row["block_id"], row["crop"])].append(row)
            labels = {row["key"]: row["arm"] for row in rows}
            observed = _effect(strata, labels)
            rng = random.Random(seed)
            extreme = 0
            for _ in range(permutations):
                permuted = {}
                for members in strata.values():
                    trial_labels = [row["arm"] for row in members]
                    rng.shuffle(trial_labels)
                    permuted.update({row["key"]: label for row, label in zip(members, trial_labels)})
                extreme += abs(_effect(strata, permuted)) >= abs(observed)
            report = {"status": "measured_trial_analysis", "assigned_plots": len(plots),
                      "complete_plots": len(rows), "strata": len(strata),
                      "primary_effect": {"hmaos_minus_standard_practice_fresh_kg_m2": observed,
                                         "two_sided_randomization_p": (extreme + 1) / (permutations + 1),
                                         "permutations": permutations, "seed": seed},
                      "analysis_unit": "physical plot; weighted mean of within-stratum arm differences",
                      "note": "Interpret only under the registered assignment and measurement protocol; inspect deviations, missingness and site dependence."}
            with (destination / "plot_outcomes.jsonl").open("w") as stream:
                for row in rows:
                    stream.write(json.dumps({**row, "key": list(row["key"])}, sort_keys=True) + "\n")
    (destination / "pilot_analysis.json").write_text(json.dumps(report, indent=2) + "\n")
    return report
