"""Command-line entry points for a reproducible research workflow."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .agents import roster_status
from .evaluation import benchmark
from .experiments import compare_irrigation
from .soere import export_observations
from .soil_benchmark import soil_forward_benchmark
from .pilot import plan_from_csv
from .pilot_store import PilotStore
from .preplant_benchmark import benchmark_preplant
from .audit import audit_sources
from .pilot_analysis import analyze_pilot
from .figures import build_figures
from .usda_maize import download_usda
from .water_validation import validate_water_model
from .twin_replay import replay_water_twin
from .usda_sunflower import download_sunflower
from .sunflower_transfer import evaluate_sunflower_transfer
from .bushland_transfer import download_bushland, evaluate_bushland
from .decision_benchmark import run_decision_benchmark
from .evidence_replay import run_evidence_replay
from .crop_response import evaluate_crop_response
from .irrigation_planner import run_planner_benchmark
from .sources import download_soere, fetch_power
from .india_ogd import fetch_market_snapshot
from .india_reliability import run_india_reliability
from .india_market_archive import audit_archive, download_archive


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="hmaos")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Project root")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("download-soere")
    commands.add_parser("download-usda")
    commands.add_parser("download-sunflower")
    commands.add_parser("prepare")
    commands.add_parser("benchmark")
    commands.add_parser("soil-benchmark")
    commands.add_parser("water-validation")
    commands.add_parser("twin-replay")
    commands.add_parser("sunflower-transfer")
    commands.add_parser("download-bushland")
    commands.add_parser("bushland-transfer")
    commands.add_parser("evidence-replay")
    commands.add_parser("crop-response")
    commands.add_parser("planner-benchmark")
    decision_benchmark = commands.add_parser("decision-benchmark")
    decision_benchmark.add_argument("--weather-file", type=Path, required=True)
    preplant = commands.add_parser("preplant-benchmark")
    preplant.add_argument("--weather-file", type=Path, required=True)
    audit = commands.add_parser("audit")
    audit.add_argument("--weather-file", type=Path, required=True)
    commands.add_parser("roster")
    weather = commands.add_parser("fetch-weather")
    weather.add_argument("--start", required=True, help="YYYYMMDD")
    weather.add_argument("--end", required=True, help="YYYYMMDD")
    weather.add_argument("--site", choices=("senegal", "pune"), default="senegal")
    mandi = commands.add_parser("fetch-india-mandi")
    mandi.add_argument("--state", required=True)
    mandi.add_argument("--commodity", required=True)
    mandi.add_argument("--limit", type=int, default=100)
    mandi.add_argument("--api-key-file", type=Path, default=None)
    india = commands.add_parser("india-reliability")
    india.add_argument("--weather-file", type=Path, required=True)
    commands.add_parser("download-kaggle-mandi")
    commands.add_parser("audit-kaggle-mandi")
    scenario = commands.add_parser("water-scenario")
    scenario.add_argument("--weather-file", type=Path, required=True)
    scenario.add_argument("--et-mm-day", type=float, default=4.0)
    scenario.add_argument("--daily-budget-mm", type=float, default=8.0)
    pilot = commands.add_parser("pilot-plan")
    pilot.add_argument("--plots", type=Path, required=True, help="CSV of real farm/block/plot/crop identifiers")
    pilot.add_argument("--seed", type=int, required=True)
    ledger = commands.add_parser("pilot-ledger")
    ledger.add_argument("--assignments", type=Path, required=True)
    pilot_result = commands.add_parser("pilot-analyze")
    pilot_result.add_argument("--database", type=Path, required=True)
    commands.add_parser("figures")
    arguments = parser.parse_args(argv)
    root = arguments.root
    raw = root / "data" / "raw" / "soere"
    if arguments.command == "download-soere":
        result = download_soere(raw)
    elif arguments.command == "download-usda":
        result = download_usda(root / "data" / "raw" / "usda_maize")
    elif arguments.command == "download-sunflower":
        result = download_sunflower(root / "data" / "raw" / "usda_sunflower")
    elif arguments.command == "prepare":
        result = export_observations(raw, root / "data" / "processed")
    elif arguments.command == "benchmark":
        result = benchmark(raw, root / "results" / "historical_prediction")
    elif arguments.command == "soil-benchmark":
        result = soil_forward_benchmark(raw, root / "results" / "soil_prediction")
    elif arguments.command == "water-validation":
        result = validate_water_model(root / "data" / "raw" / "usda_maize",
                                      root / "results" / "water_validation")
    elif arguments.command == "twin-replay":
        result = replay_water_twin(root / "data" / "raw" / "usda_maize",
                                   root / "results" / "digital_twin_replay")
    elif arguments.command == "sunflower-transfer":
        result = evaluate_sunflower_transfer(root / "data" / "raw" / "usda_sunflower",
                                              root / "results" / "sunflower_transfer")
    elif arguments.command == "download-bushland":
        result = download_bushland(root / "data" / "raw" / "bushland_sunflower",
                                   root / "data" / "raw" / "nasa_power" / "bushland")
    elif arguments.command == "bushland-transfer":
        result = evaluate_bushland(root / "data" / "raw" / "bushland_sunflower",
                                   root / "data" / "raw" / "nasa_power" / "bushland",
                                   root / "results" / "bushland_transfer")
    elif arguments.command == "decision-benchmark":
        result = run_decision_benchmark(arguments.weather_file, root / "docs" / "evidence.json",
                                        root / "results" / "decision_benchmark")
    elif arguments.command == "evidence-replay":
        result = run_evidence_replay(root)
    elif arguments.command == "crop-response":
        result = evaluate_crop_response(root)
    elif arguments.command == "planner-benchmark":
        result = run_planner_benchmark(root)
    elif arguments.command == "preplant-benchmark":
        result = benchmark_preplant(raw, arguments.weather_file,
                                    root / "results" / "preplant_prediction")
    elif arguments.command == "audit":
        result = audit_sources(raw, arguments.weather_file, root / "results" / "source_audit")
    elif arguments.command == "fetch-weather":
        sites = {"senegal": (14.792778, -17.225), "pune": (18.5204, 73.8567)}
        latitude, longitude = sites[arguments.site]
        weather_directory = root / "data" / "raw" / "nasa_power"
        if arguments.site != "senegal":
            weather_directory /= arguments.site
        result = {"file": str(fetch_power(arguments.start, arguments.end,
                                           weather_directory, latitude=latitude,
                                           longitude=longitude))}
    elif arguments.command == "fetch-india-mandi":
        key_file = arguments.api_key_file or root / "secrets" / "data_gov_in_api_key.txt"
        result = fetch_market_snapshot(root / "data" / "raw" / "india_ogd",
                                       state=arguments.state, commodity=arguments.commodity,
                                       limit=arguments.limit, api_key_file=key_file)
    elif arguments.command == "india-reliability":
        result = run_india_reliability(arguments.weather_file, root / "docs" / "evidence.json",
                                       root / "results" / "india_reliability")
    elif arguments.command == "download-kaggle-mandi":
        result = download_archive(root / "data" / "raw" / "kaggle_mandi")
    elif arguments.command == "audit-kaggle-mandi":
        result = audit_archive(root / "data" / "raw" / "kaggle_mandi",
                               root / "results" / "india_market_archive")
    elif arguments.command == "water-scenario":
        result = compare_irrigation(arguments.weather_file,
                                    root / "results" / "water_scenario",
                                    assumed_et_mm_day=arguments.et_mm_day,
                                    daily_budget_mm=arguments.daily_budget_mm)
    elif arguments.command == "pilot-plan":
        result = plan_from_csv(arguments.plots, root / "results" / "prospective_pilot" / "assignments.csv",
                               seed=arguments.seed)
    elif arguments.command == "pilot-ledger":
        store = PilotStore(root / "results" / "prospective_pilot" / "field_events.sqlite")
        try:
            count = store.import_assignments(arguments.assignments)
        finally:
            store.close()
        result = {"status": "empty_field_event_ledger_initialized", "assigned_plots": count,
                  "database": str(root / "results" / "prospective_pilot" / "field_events.sqlite")}
    elif arguments.command == "pilot-analyze":
        result = analyze_pilot(arguments.database, root / "results" / "prospective_pilot" / "analysis")
    elif arguments.command == "figures":
        result = {"files": [str(path) for path in build_figures(root, root / "results" / "figures")]}
    else:
        available = {"soil", "weather", "crop", "irrigation_budget", "policy_objectives",
                     "constraints", "action_log", "organic_allowlist"}
        result = roster_status(available)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
