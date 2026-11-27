"""Measure offline advice-replay processing time on this laptop.

This does not simulate network/sensor latency and is not field validation.
"""

from __future__ import annotations

import json
import platform
from pathlib import Path
from statistics import median
from time import perf_counter

from hmaos.evidence_value import run_method
from hmaos.evidence_value_sources import load_karnataka_daily
from hmaos.evidence_value_sources_amendment import load_germany_daily


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/evidence_value_external"
OUT = ROOT / "results/evidence_value_external_parser_amendment"


def main() -> None:
    calibrated = json.loads((OUT / "calibration.json").read_text())
    series = {"Karnataka:Berambadi:15cm": load_karnataka_daily(RAW / "karnataka")}
    for plot, rows in load_germany_daily(RAW / "germany/SoilMoisture.zip").items():
        series[f"Germany:{plot}:10cm"] = rows  # Original frozen result identifier; physically 0–15 cm layer.
    timings = []
    for key, rows in series.items():
        start = next(i for i, row in enumerate(rows) if row["date"] >= "2023-01-01") if key.startswith("Karnataka") else max(1, int(len(rows) * .35))
        fitted = calibrated[f"{key}:delay_1"]
        for method in ("cev", "query_every_abstention"):
            samples = []
            for _ in range(5):
                begin = perf_counter()
                decisions = run_method(rows, start, fitted, 1, method)
                samples.append(perf_counter() - begin)
            timings.append({"series": key.replace(":10cm", ":0-15cm-layer"), "method": method,
                            "decision_dates": len(decisions), "five_replay_seconds": samples,
                            "median_milliseconds_per_decision": 1000 * median(samples) / len(decisions)})
    result = {
        "status": "descriptive_offline_laptop_replay",
        "not_included": ["sensor transport", "remote archive request", "farmer response", "irrigation execution"],
        "platform": platform.platform(), "machine": platform.machine(), "python": platform.python_version(),
        "timings": timings,
    }
    (OUT / "runtime_replay.json").write_text(json.dumps(result, indent=2))
    print(json.dumps({"status": result["status"], "series": len(series),
                      "median_ms_per_decision_range": [min(x["median_milliseconds_per_decision"] for x in timings),
                                                       max(x["median_milliseconds_per_decision"] for x in timings)]}, indent=2))


if __name__ == "__main__":
    main()
