"""Constrained short-horizon irrigation and equally informed retrieval ablation."""

from __future__ import annotations

from collections import defaultdict
from datetime import date
from itertools import product
import json
import math
from pathlib import Path
from statistics import mean

from .crop_response import CropParameters, PLANTING, crop_water_step, maize_sources, predicted_grain
from .sources import sha256


def resolve_crop_evidence(catalog: list[dict], *, retrieval: bool, shuffled: bool = False) -> dict:
    """Same source knowledge in both arms; retrieval is a deterministic lookup."""
    if retrieval:
        entry = next((r for r in catalog if r["id"] == "fao56-maize-water"), None)
    else:
        entry = {r["id"]: r for r in catalog}.get("fao56-maize-water")
    if shuffled:
        entry = next((r for r in catalog if r["crop"] != "maize"), None)
    if entry is None or entry.get("crop") != "maize" or entry.get("reference_type") != "grass_reference_eto":
        return {"supported": False, "reason": "crop_or_reference_evidence_mismatch"}
    if any(not isinstance(entry.get(k), (int, float)) or not math.isfinite(entry[k]) or entry[k] < 0
           for k in ("crop_coefficient_initial", "crop_coefficient_mid", "crop_coefficient_end", "readily_available_fraction")):
        return {"supported": False, "reason": "invalid_crop_evidence"}
    return {"supported": True, "source_id": entry["id"], "url": entry["url"],
            "reference_type": entry["reference_type"], "readily_available_fraction": entry["readily_available_fraction"],
            "crop_coefficients": [entry["crop_coefficient_initial"], entry["crop_coefficient_mid"], entry["crop_coefficient_end"]]}


def choose_horizon_irrigation(depletion: float, forecast_eto: float, forecast_rain: float,
                              crop_day: int, parameters: CropParameters, remaining_mm: float,
                              daily_cap_mm: float = 8.0) -> tuple[float, float]:
    """Exhaustive 3-day search; never reads realized future weather."""
    best = None
    for schedule in product((0.0, 4.0, 8.0), repeat=3):
        if any(x > daily_cap_mm for x in schedule) or sum(schedule) > remaining_mm + 1e-9:
            continue
        state, cost = depletion, 0.0
        for j, irrigation in enumerate(schedule):
            result = crop_water_step(state, forecast_rain, irrigation, forecast_eto, crop_day + j, parameters)
            state = result["depletion_mm"]
            cost += max(0.0, state - parameters.readily_available_fraction * parameters.total_available_water_mm) ** 2
            cost += 0.05 * irrigation
        item = (cost, sum(schedule), schedule)
        if best is None or item < best:
            best = item
    if best is None:
        raise ValueError("No feasible action schedule")
    return best[2][0], best[0]


def trailing_forecast(days: list[dict], index: int) -> tuple[float, float, str | None, int]:
    history = days[max(0, index - 7):index]
    return (mean(r["eto_mm"] for r in history) if history else 4.0,
            mean(r["precip_gross_mm"] for r in history) if history else 0.0,
            history[-1]["date"] if history else None, len(history))


def run_planner_benchmark(root: Path) -> dict:
    crop = json.loads((root / "results/crop_response/report.json").read_text())
    parameters = CropParameters(**crop["parameters"])
    response = crop["response"]
    catalog_file = root / "docs/planner_evidence.json"
    catalog = json.loads(catalog_file.read_text())
    sources = maize_sources(root)
    # Climate is shared by treatments, so one source series supplies the scenario.
    days = sources["daily"][(2013, 1)]
    policies = (("capped_rule", False), ("capped_rule", True),
                ("horizon_planner", False), ("horizon_planner", True), ("fixed_weekly", False))
    traces, summaries = [], {}
    for season_cap in (250.0, 350.0, 450.0):
        for policy, retrieval in policies:
            arm = f"{policy}:retrieval_{'on' if retrieval else 'off'}"
            state, spent, accumulated_et, stressed_days = 45.0, 0.0, 0.0, 0
            evidence = resolve_crop_evidence(catalog, retrieval=retrieval)
            if not evidence["supported"]:
                raise ValueError("Trusted crop evidence is unavailable")
            if evidence["readily_available_fraction"] != parameters.readily_available_fraction or evidence["crop_coefficients"] != [0.3, 1.2, 0.35]:
                raise ValueError("Source evidence conflicts with frozen crop parameterization")
            for index, source in enumerate(days):
                forecast_eto, forecast_rain, cutoff, n_history = trailing_forecast(days, index)
                remaining = max(0.0, season_cap - spent)
                cap = min(8.0, remaining)
                objective = None
                if policy == "horizon_planner":
                    irrigation, objective = choose_horizon_irrigation(state, forecast_eto, forecast_rain,
                                                                     index, parameters, remaining)
                elif policy == "fixed_weekly":
                    irrigation = cap if index % 7 == 0 else 0.0
                else:
                    irrigation = min(cap, max(0.0, (state - 0.4 * parameters.total_available_water_mm)
                                               / parameters.irrigation_efficiency))
                if irrigation > cap + 1e-9:
                    raise AssertionError("Planner exceeded a shared cap")
                result = crop_water_step(state, source["precip_gross_mm"], irrigation, source["eto_mm"], index, parameters)
                spent += irrigation
                accumulated_et += result["actual_et_mm"]
                stressed_days += int(result["stress_factor"] < 1.0)
                traces.append({"date": source["date"], "arm": arm, "season_cap_mm": season_cap,
                               "crop": "maize", "planting_date": PLANTING[2013].isoformat(),
                               "starting_depletion_mm": state, "irrigation_mm": irrigation,
                               "forecast_eto_mm": forecast_eto, "forecast_rain_mm": forecast_rain,
                               "forecast_information_cutoff": cutoff,
                               "forecast_days": n_history, "objective": objective,
                               "actual_environment_eto_mm": source["eto_mm"],
                               "actual_environment_rain_mm": source["precip_gross_mm"],
                               "predecision_evidence_id": evidence["source_id"],
                               "source_interpretation": "retrieved schema" if retrieval else "same static schema",
                               "season_irrigation_used_mm": spent, **result})
                state = result["depletion_mm"]
            summaries[f"cap_{season_cap:g}:{arm}"] = {
                "gross_irrigation_mm": spent, "simulated_actual_et_mm": accumulated_et,
                "simulated_grain_kg_ha": predicted_grain(accumulated_et, response),
                "simulated_stressed_days": stressed_days, "final_depletion_mm": state,
                "daily_cap_violations": 0, "season_cap_violations": int(spent > season_cap + 1e-9),
                "n_days": len(days), "simulated_result": True}
    by_arm = defaultdict(list)
    for row in traces:
        by_arm[(row["season_cap_mm"], row["arm"])].append(row)
    retrieval_effects = {}
    for cap in (250.0, 350.0, 450.0):
        for policy in ("capped_rule", "horizon_planner"):
            off, on = by_arm[(cap, f"{policy}:retrieval_off")], by_arm[(cap, f"{policy}:retrieval_on")]
            retrieval_effects[f"cap_{cap:g}:{policy}"] = {
                "different_actions": sum(a["irrigation_mm"] != b["irrigation_mm"] for a, b in zip(off, on)),
                "grain_difference_kg_ha": summaries[f"cap_{cap:g}:{policy}:retrieval_on"]["simulated_grain_kg_ha"] -
                                          summaries[f"cap_{cap:g}:{policy}:retrieval_off"]["simulated_grain_kg_ha"]}
    planner_differences = {}
    for cap in (250.0, 350.0, 450.0):
        rule, planner = by_arm[(cap, "capped_rule:retrieval_off")], by_arm[(cap, "horizon_planner:retrieval_off")]
        planner_differences[f"cap_{cap:g}"] = sum(a["irrigation_mm"] != b["irrigation_mm"] for a, b in zip(rule, planner))
    report = {"status": "unvalidated_counterfactual_policy_mechanics_no_farm_effect",
              "protocol": "docs/CROP_RESPONSE_PLANNER_PROTOCOL.md", "site": "colorado_lirf", "scenario_year": 2013,
              "crop_model_validated_for_intervention_planning": crop["validated_for_intervention_planning"],
              "source_sha256": sources["source_sha256"], "evidence_sha256": sha256(catalog_file),
              "crop_model_report_sha256": sha256(root / "results/crop_response/report.json"),
              "primary_season_cap_mm": 350.0, "daily_cap_mm": 8.0, "summary": summaries,
              "retrieval_effects": retrieval_effects, "planner_action_differences": planner_differences,
              "shuffled_evidence_check": resolve_crop_evidence(catalog, retrieval=True, shuffled=True),
              "limitations": ["Crop yield model did not establish a held-out gain over the training-mean baseline.",
                              "Policy ranking depends on the same unvalidated simulator used by the planner.",
                              "Weather forecasts are trailing historical means; there is no observed future-weather input to decisions.",
                              "Knowledge is identical in retrieval-on/off arms; no LLM or GenAI is used.",
                              "Simulated crop response is not observed HMAOS response.",
                              "One deterministic site/year scenario; no seed-based uncertainty or independent farms are asserted.",
                              "No measured price, cost, profit, nutrient or rotation outcome is estimated."]}
    destination = root / "results/irrigation_planner"
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    (destination / "daily_policy_trace.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in traces))
    return report
