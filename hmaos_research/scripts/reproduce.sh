#!/usr/bin/env bash
set -euo pipefail

project_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
weather_history="$project_root/data/raw/nasa_power/power_20160101_20250531.json"
weather_recent="$project_root/data/raw/nasa_power/power_20260901_20260915.json"
weather_pune="$project_root/data/raw/nasa_power/pune/power_20250801_20250831.json"

hmaos --root "$project_root" download-soere >/dev/null
hmaos --root "$project_root" download-usda >/dev/null
hmaos --root "$project_root" download-sunflower >/dev/null
hmaos --root "$project_root" download-bushland >/dev/null
hmaos --root "$project_root" download-kaggle-mandi >/dev/null
hmaos --root "$project_root" fetch-weather --start 20160101 --end 20250531 >/dev/null
hmaos --root "$project_root" fetch-weather --start 20260901 --end 20260915 >/dev/null
hmaos --root "$project_root" fetch-weather --site pune --start 20250801 --end 20250831 >/dev/null
hmaos --root "$project_root" fetch-weather --site pune --start 20250201 --end 20250228 >/dev/null
hmaos --root "$project_root" prepare >/dev/null
hmaos --root "$project_root" audit --weather-file "$weather_history" >/dev/null
hmaos --root "$project_root" benchmark >/dev/null
hmaos --root "$project_root" soil-benchmark >/dev/null
hmaos --root "$project_root" preplant-benchmark --weather-file "$weather_history" >/dev/null
hmaos --root "$project_root" water-validation >/dev/null
hmaos --root "$project_root" twin-replay >/dev/null
hmaos --root "$project_root" sunflower-transfer >/dev/null
hmaos --root "$project_root" bushland-transfer >/dev/null
hmaos --root "$project_root" water-scenario --weather-file "$weather_recent" >/dev/null
hmaos --root "$project_root" india-reliability --weather-file "$weather_pune" >/dev/null
hmaos --root "$project_root" decision-benchmark --weather-file "$weather_pune" >/dev/null
hmaos --root "$project_root" audit-kaggle-mandi >/dev/null
hmaos --root "$project_root" figures >/dev/null
hmaos --root "$project_root" evidence-replay >/dev/null
hmaos --root "$project_root" crop-response >/dev/null
hmaos --root "$project_root" planner-benchmark >/dev/null
cd "$project_root"
PYTHONPATH="$project_root/src" python3 tools/run_planted_comparison.py >/dev/null
PYTHONPATH="$project_root/src" python3 tools/audit_retrieval_effect.py >/dev/null
python3 tools/build_verified_results.py
python3 tools/build_extension_figures.py
python3 tools/build_verified_results.py
python3 tools/render_manuscript.py
python3 tools/check_manuscript_results.py
python -m unittest discover -s tests -v
printf 'Reproduced source audits, measured benchmarks, labelled scenarios and figures.\n'
