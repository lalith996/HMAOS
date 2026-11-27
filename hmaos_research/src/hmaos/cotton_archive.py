"""Parse USDA Maricopa cotton profiles without filling missing soil layers.

The 40--120 cm profile is a deliberately limited subprofile proxy.  It is
neither whole-root-zone depletion nor an observed crop-stress diagnosis.
"""

from __future__ import annotations

from collections import defaultdict
from datetime import date
import json
from pathlib import Path

TOP, BOTTOM = 40, 120


def layer_average(layers: list[dict], lo: int, hi: int) -> float | None:
    """Overlap-weighted mean, requiring complete non-overlapping coverage."""
    spans = []
    for item in layers:
        left = max(lo, int(item["mindepth"]))
        right = min(hi, int(item["maxdepth"]))
        if right > left and item.get("value") is not None:
            spans.append((left, right, float(item["value"])))
    spans.sort()
    edge, total = lo, 0.0
    for left, right, value in spans:
        if left != edge:
            return None
        total += (right - left) * value
        edge = right
    return total / (hi - lo) if edge == hi else None


def profile_depletion(swc: list[dict], fc: list[dict], wp: list[dict]) -> float | None:
    """(FC - measured water) / (FC - WP) for complete 40--120 cm profile."""
    theta = layer_average(swc, TOP, BOTTOM)
    field = layer_average(fc, TOP, BOTTOM)
    wilt = layer_average(wp, TOP, BOTTOM)
    if None in (theta, field, wilt):
        return None
    if not (0 <= theta <= .7 and 0 < wilt < field <= .7):
        return None
    return (field - theta) / (field - wilt)


def load_experiment(root: Path, experiment: str) -> tuple[list[dict], dict]:
    """One plot-date is one decision. Average valid tubes only within its plot.

    Restrict to planting..harvest inclusive. Dates inconsistent with the
    experiment year fail rather than being silently repaired.
    """
    base = root / "geojson" / experiment
    plots = json.loads((base / f"{experiment}_Plot.geojson").read_text())["features"]
    tubes = json.loads((base / f"{experiment}_SoilWaterContent.geojson").read_text())["features"]
    by_plot: dict[str, list[dict]] = defaultdict(list)
    for tube in tubes:
        by_plot[tube["properties"]["pid"]].append(tube["properties"])
    records = []
    exclusions = defaultdict(int)
    expected_year = int(experiment[:4])
    for plot in plots:
        props = plot["properties"]
        pid = plot.get("id") or plot.get("pid")
        if not pid or not props.get("PDATE") or not props.get("HADAT"):
            exclusions["missing_plot_or_season"] += 1
            continue
        planted, harvested = date.fromisoformat(props["PDATE"]), date.fromisoformat(props["HADAT"])
        if planted.year != expected_year or harvested.year != expected_year:
            exclusions["season_year_mismatch"] += 1
            continue
        grouped: dict[str, list[float]] = defaultdict(list)
        for tube in by_plot.get(pid, []):
            dates: dict[str, list[dict]] = defaultdict(list)
            for layer in tube.get("SWLD") or []:
                stamp = layer.get("date")
                if stamp:
                    dates[stamp].append(layer)
            for stamp, layers in dates.items():
                observed = date.fromisoformat(stamp)
                if observed.year != expected_year:
                    exclusions["measurement_year_mismatch"] += 1
                    continue
                if not planted <= observed <= harvested:
                    exclusions["outside_crop_season"] += 1
                    continue
                value = profile_depletion(layers, props.get("SLFC1") or [], props.get("SLWP") or [])
                if value is None:
                    exclusions["incomplete_or_invalid_profile"] += 1
                    continue
                grouped[stamp].append(value)
        for stamp, values in grouped.items():
            records.append({"site": experiment.split("_")[1], "experiment": experiment,
                            "plot": str(pid), "date": stamp, "depletion": sum(values) / len(values),
                            "tubes": len(values)})
    records.sort(key=lambda r: (r["plot"], r["date"]))
    return records, {"plots": len(plots), "tubes": len(tubes), "valid_plot_dates": len(records),
                     "exclusions": dict(exclusions)}
