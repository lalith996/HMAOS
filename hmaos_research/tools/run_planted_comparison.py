"""Reproduce the matched planted Pune water-state scenario."""

from pathlib import Path

from hmaos.planted_comparison import run_planted_comparison


ROOT = Path(__file__).resolve().parents[1]


if __name__ == "__main__":
    report = run_planted_comparison(
        ROOT / "data/raw/nasa_power/pune/power_20250201_20250228.json",
        ROOT / "results/planted_comparison")
    print(report["summary"])
