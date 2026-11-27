"""Development-stage cotton alert using dated irrigation and AZMET forcing.

This is separate from the frozen cotton request experiment. Rain, reference ET
and irrigation on the decision date are excluded because intraday ordering is
unknown. Historical plot irrigation lists have dates, not entry timestamps.
"""

from __future__ import annotations

from collections import defaultdict, deque
from datetime import date, timedelta
from functools import lru_cache
import json
from math import isfinite, sqrt
from pathlib import Path

from hmaos.cotton_archive import layer_average
from hmaos.cotton_decision import DELAY_DAYS, THRESHOLD, choose, make_cases, score


@lru_cache(maxsize=2)
def weather(root: str) -> dict:
    path = Path(root) / "geojson/Weather/AZMET_Maricopa_station.geojson"
    props = json.loads(path.read_text())["features"][0]["properties"]
    return {key: {row["date"]: row.get("value") for row in props[key]}
            for key in ("RAIN", "REFET")}


@lru_cache(maxsize=30)
def plot_context(root: str, experiment: str) -> dict:
    path = Path(root) / "geojson" / experiment / f"{experiment}_Plot.geojson"
    plots = json.loads(path.read_text())["features"]
    context = {}
    for plot in plots:
        props = plot["properties"]
        fc = layer_average(props.get("SLFC1") or [], 40, 120)
        wp = layer_average(props.get("SLWP") or [], 40, 120)
        dated = props.get("IRVAL")
        if fc is None or wp is None or wp >= fc or dated is None:
            continue
        irrigation = defaultdict(float)
        valid = True
        for row in dated:
            if (not row.get("date") or row.get("value") is None
                    or not isfinite(float(row["value"])) or float(row["value"]) < 0):
                valid = False
                break
            irrigation[row["date"]] += float(row["value"])
        if valid:
            context[str(plot.get("id") or plot.get("pid"))] = {
                "taw_mm": 800 * (fc-wp), "irrigation_mm": dict(irrigation)}
    return context


def forcing(root: str, experiment: str, plot: str, start: str, end: str) -> tuple[float, float] | None:
    """ETo/TAW and (rain+irrigation)/TAW strictly between observation dates."""
    info = plot_context(root, experiment).get(plot)
    if not info or info["taw_mm"] <= 0:
        return None
    series = weather(root)
    day = date.fromisoformat(start) + timedelta(days=1)
    stop = date.fromisoformat(end)
    if date.fromisoformat(start) >= stop:
        return None
    eto = rain_irrigation = 0.0
    while day < stop:
        stamp = day.isoformat()
        r = series["RAIN"].get(stamp)
        e = series["REFET"].get(stamp)
        if (r is None or e is None or not isfinite(r) or not isfinite(e)
                or r < 0 or e < 0):
            return None
        eto += e
        rain_irrigation += r + info["irrigation_mm"].get(stamp, 0.0)
        day += timedelta(days=1)
    return eto/info["taw_mm"], rain_irrigation/info["taw_mm"]


def transitions(root: str, records: list[dict]) -> list[tuple[tuple[float, float], float, int]]:
    by_plot = defaultdict(list)
    for row in records:
        by_plot[(row["experiment"], row["plot"])].append(row)
    result = []
    for (experiment, plot), rows in by_plot.items():
        rows.sort(key=lambda r: r["date"])
        for old, new in zip(rows, rows[1:]):
            x = forcing(root, experiment, plot, old["date"], new["date"])
            days = (date.fromisoformat(new["date"]) - date.fromisoformat(old["date"])).days
            if x is not None and days > 0:
                result.append((x, new["depletion"]-old["depletion"], days))
    return result


def fit(root: str, records: list[dict]) -> dict:
    samples = transitions(root, records)
    if len(samples) < 100:
        raise ValueError("Fewer than 100 complete documented flux transitions")
    s11 = s22 = s12 = t1 = t2 = 0.0
    for (e, water), delta, _ in samples:
        s11 += e*e
        s22 += water*water
        s12 += e*water
        t1 += e*delta
        t2 += water*delta
    ridge = .001
    determinant = (s11+ridge)*(s22+ridge)-s12*s12
    a = ((s22+ridge)*t1-s12*t2)/determinant
    b = ((s11+ridge)*t2-s12*t1)/determinant
    # Bounded effective subprofile flux fractions. The fitted values are not
    # whole-profile ET or infiltration parameters.
    a = max(0.0, min(2.0, a))
    b = max(-1.0, min(0.0, b))
    residuals = sorted((delta-a*x[0]-b*x[1])/sqrt(days) for x, delta, days in samples)
    return {"eto_coefficient": a, "water_coefficient": b,
            "residuals": residuals, "transitions": len(samples)}


def predict(case: dict, root: str, model: dict, use_pending: bool = False) -> dict:
    source = case["pending"] if use_pending else case["last"]
    stamp = case["pending_date"] if use_pending else case["last_date"]
    if source is None or stamp is None:
        return {"advice": None, "probability": None, "forecast": None, "used_date": None}
    x = forcing(root, case["experiment"], case["plot"], stamp, case["date"])
    if x is None:
        return {"advice": None, "probability": None, "forecast": None, "used_date": stamp}
    forecast = source + model["eto_coefficient"]*x[0] + model["water_coefficient"]*x[1]
    days = (date.fromisoformat(case["date"])-date.fromisoformat(stamp)).days
    cut = (THRESHOLD-forecast)/sqrt(days)
    residuals = model["residuals"]
    p = (1+sum(r >= cut for r in residuals))/(len(residuals)+2)
    return {"advice": choose(p)[0], "probability": p,
            "forecast": forecast, "used_date": stamp}


def replay_flux(records: list[dict], root: str, model: dict) -> list[dict]:
    return [{"case": case, "decision": {**predict(case, root, model), "queried": False}}
            for case in make_cases(records)]


def summarize(records: list[dict], root: str, model: dict) -> dict:
    return score(replay_flux(records, root, model))


def replay_flux_online(records: list[dict], root: str, model: dict,
                       pseudo_count: int = 20, window_days: int = 60) -> list[dict]:
    """Update only an additive site-season bias after past targets have arrived."""
    if pseudo_count <= 0 or window_days < DELAY_DAYS:
        raise ValueError("Positive shrinkage and a window covering receipt delay are required")
    cases = sorted(make_cases(records), key=lambda r: (r["date"], r["experiment"], r["plot"]))
    pending = deque()
    matured = deque()
    output = []
    for case in cases:
        now = date.fromisoformat(case["date"])
        while pending and date.fromisoformat(pending[0]["date"]) + timedelta(days=DELAY_DAYS) <= now:
            matured.append(pending.popleft())
        while matured and date.fromisoformat(matured[0]["date"]) < now-timedelta(days=window_days):
            matured.popleft()
        base = predict(case, root, model)
        if base["forecast"] is None:
            decision = {**base, "queried": False, "online_bias": 0.0, "matured_targets": len(matured)}
        else:
            correction = sum(x["error"] for x in matured)/(len(matured)+pseudo_count)
            forecast = base["forecast"] + correction
            days = (now-date.fromisoformat(base["used_date"])).days
            cut = (THRESHOLD-forecast)/sqrt(days)
            residuals = model["residuals"]
            p = (1+sum(r >= cut for r in residuals))/(len(residuals)+2)
            decision = {"advice": choose(p)[0], "probability": p,
                        "forecast": forecast, "used_date": base["used_date"],
                        "queried": False, "online_bias": correction,
                        "matured_targets": len(matured)}
            pending.append({"date": case["date"],
                            "error": case["target"]-base["forecast"]})
        output.append({"case": case, "decision": decision})
    return sorted(output, key=lambda r: (r["case"]["experiment"], r["case"]["plot"], r["case"]["date"]))
