"""Causal conditional water-state reconstruction; not a validated action model.

The evaporation store is a wet-surface memory within the single profile, not
another volume added to root-zone storage. This is a simplified balance, not
the full FAO dual-coefficient model. Measurement updates can rewind past state
estimates, but predictions saved at their original issue dates are never edited.
"""
from collections import defaultdict
from dataclasses import dataclass, asdict
from datetime import date, timedelta
from itertools import product
import math
import random
from statistics import mean

from .crop_response import crop_coefficient


@dataclass(frozen=True)
class Parameters:
    capacity_mm: float = 200.
    irrigation_efficiency: float = 1.
    demand_scale: float = 1.
    rain_fraction: float = 1.


def basal_coefficient(crop_day):
    if crop_day < 0:
        raise ValueError("Cannot reconstruct before planting")
    if crop_day < 30:
        return .15
    if crop_day < 70:
        return .15 + (crop_day - 30) / 40
    if crop_day < 120:
        return 1.15
    return max(.30, 1.15 - .85 * (crop_day - 120) / 50)


def step(deficit, evaporation_store, source, parameters, kind="dual", linear=None):
    """Advance a bounded profile; drainage occurs after the day's ET."""
    if kind not in ("dual", "single", "linear"):
        raise ValueError("Unknown balance")
    p = parameters
    rain, irrigation, eto = (source[k] for k in ("rain_mm", "irrigation_mm", "eto_mm"))
    if not all(math.isfinite(v) and v >= 0 for v in
               (deficit, evaporation_store, rain, irrigation, eto, *asdict(p).values())):
        raise ValueError("Finite nonnegative inputs required")
    if not p.capacity_mm > 0 or deficit > p.capacity_mm or not 0 < p.irrigation_efficiency <= 1 or not 0 < p.rain_fraction <= 1:
        raise ValueError("Invalid profile or water fraction")
    if source["crop_day"] < 0:
        raise ValueError("Invalid crop age")
    gross = rain + irrigation
    evaporation = 0.
    if kind == "linear":
        if linear is None or not 0 <= linear["demand_factor"] <= 2 or not 0 <= linear["water_factor"] <= 1:
            raise ValueError("Bounded fitted linear coefficients required")
        supply = gross * linear["water_factor"]
        potential = eto * crop_coefficient(source["crop_day"]) * linear["demand_factor"]
        stress = 1.
        actual = min(p.capacity_mm - deficit + supply, potential)
        new_store = 0.
    else:
        supply = rain * p.rain_fraction + irrigation * p.irrigation_efficiency
        k = basal_coefficient(source["crop_day"]) if kind == "dual" else crop_coefficient(source["crop_day"])
        potential = eto * k * p.demand_scale
        readily_fraction = min(.8, max(.1, .55 + .04 * (5 - potential)))
        threshold = readily_fraction * p.capacity_mm
        stress = min(1., max(0., (p.capacity_mm - deficit) / (p.capacity_mm - threshold)))
        if kind == "dual":
            cover = min(.8, max(0., .8 * (k - .15)))
            wet_fraction = 1. if rain > 0 else min(1., .1 * math.sqrt(irrigation))
            exposed_wet_fraction = .75 * (1 - cover) * wet_fraction
            store = min(12., evaporation_store + min(supply, 12 * exposed_wet_fraction))
            evaporation = min(eto, store)
        else:
            store = 0.
        requested = potential * stress + evaporation
        actual = min(p.capacity_mm - deficit + supply, requested)
        # If storage is exhausted, allocate actual ET to evaporation first.
        evaporation = min(evaporation, actual)
        new_store = max(0., store - evaporation)
    drainage = max(0., supply - deficit - actual)
    final = deficit - supply + actual + drainage
    residual = (p.capacity_mm - final) - ((p.capacity_mm - deficit) + supply - actual - drainage)
    return {"deficit_mm": final, "evaporation_store_mm": new_store,
            "effective_supply_mm": supply, "unaccounted_gross_water_mm": gross - supply,
            "actual_et_mm": actual, "soil_evaporation_mm": evaporation,
            "potential_transpiration_or_single_et_mm": potential, "stress_factor": stress,
            "drainage_mm": drainage, "mass_residual_mm": residual}


def reconstruct(days, parameters, *, kind="dual", linear=None, extra_delay=0, open_loop=False):
    """Predict before current observations arrive; weather is known at day end."""
    if extra_delay < 0:
        raise ValueError("Arrival delay must be nonnegative")
    if not days:
        return []
    dates = [date.fromisoformat(r["date"]) for r in days]
    if dates != [dates[0] + timedelta(days=i) for i in range(len(days))]:
        raise ValueError("Daily calendar has a gap or duplicate")
    observed = [i for i, r in enumerate(days) if r["observed_deficit_mm"] is not None
                and math.isfinite(r["observed_deficit_mm"]) and r["observed_deficit_mm"] >= 0]
    history = {}
    rows = []
    anchor = None
    for i, source in enumerate(days):
        eligible = [j for j in observed if dates[j] + timedelta(days=1 + extra_delay) <= dates[i]]
        if not eligible:
            continue
        latest = eligible[0] if open_loop else eligible[-1]
        corrected = latest != anchor
        correction = None
        if corrected:
            measured = days[latest]["observed_deficit_mm"]
            new_deficit = min(parameters.capacity_mm, measured)
            old = history.get(latest)
            correction = new_deficit - old["deficit_mm"] if old else None
            history[latest] = {"deficit_mm": new_deficit,
                               "evaporation_store_mm": old["evaporation_store_mm"] if old else 0.}
            anchor = latest
            start = latest + 1
        else:
            start = i
        for j in range(start, i + 1):
            previous = history[j - 1]
            history[j] = step(previous["deficit_mm"], previous["evaporation_store_mm"],
                              days[j], parameters, kind, linear)
        prediction = history[i]
        rows.append({"date": source["date"], "observed_deficit_mm": source["observed_deficit_mm"],
                     "prediction_mm": prediction["deficit_mm"], **prediction,
                     "persistence_mm": days[anchor]["observed_deficit_mm"],
                     "observation_date": dates[anchor].isoformat(),
                     "observation_arrival_date": (dates[anchor] + timedelta(days=1 + extra_delay)).isoformat(),
                     "observation_age_days": (dates[i] - dates[anchor]).days,
                     "observation_exceeds_capacity": days[anchor]["observed_deficit_mm"] > parameters.capacity_mm,
                     "state_update_received": corrected,
                     "intervening_management_fully_numeric": all(not r.get("blank_management", False) for r in days[anchor+1:i+1]),
                     "assimilation_deficit_correction_mm": correction,
                     "rain_mm": source["rain_mm"], "irrigation_mm": source["irrigation_mm"],
                     "eto_mm": source["eto_mm"], "blank_management": source.get("blank_management", False)})
    return rows


def candidates():
    return [Parameters(*v) for v in product((150., 200., 250.), (.6, .8, 1.), (.6, .8, 1., 1.2), (.8, 1.))]


def fit_physical(groups, kind):
    ranking = []
    for p in candidates():
        errors = defaultdict(list)
        for (year, _), days in sorted(groups.items()):
            errors[year].extend(abs(r["prediction_mm"] - r["observed_deficit_mm"])
                               for r in reconstruct(days, p, kind=kind)
                               if r["observed_deficit_mm"] is not None and r["observed_deficit_mm"] >= 0)
        ranking.append({"parameters": asdict(p), "objective_mm": mean(mean(v) for v in errors.values()),
                        "by_year_mae_mm": {str(y): mean(v) for y, v in errors.items()}})
    best = min(enumerate(ranking), key=lambda item: (item[1]["objective_mm"], item[0]))[1]
    return {"chosen": best, "candidates": ranking}


def fit_linear(groups):
    intervals = defaultdict(list)
    for (year, _), days in groups.items():
        measured = [i for i, r in enumerate(days) if r["observed_deficit_mm"] is not None and r["observed_deficit_mm"] >= 0]
        for start, end in zip(measured, measured[1:]):
            span = days[start + 1:end + 1]
            intervals[year].append((sum(r["eto_mm"] * crop_coefficient(r["crop_day"]) for r in span),
                                    -sum(r["rain_mm"] + r["irrigation_mm"] for r in span),
                                    days[end]["observed_deficit_mm"] - days[start]["observed_deficit_mm"]))
    rows = [(x, z, y, 1 / len(values)) for values in intervals.values() for x, z, y in values]
    xx = sum(w * x*x for x,z,y,w in rows); zz = sum(w * z*z for x,z,y,w in rows)
    xz = sum(w * x*z for x,z,y,w in rows); xy = sum(w * x*y for x,z,y,w in rows); zy = sum(w * z*y for x,z,y,w in rows)
    options = []
    determinant = xx * zz - xz*xz
    if determinant > 1e-12:
        a, b = (xy * zz - zy * xz) / determinant, (zy * xx - xy * xz) / determinant
        if 0 <= a <= 2 and 0 <= b <= 1:
            options.append((a,b))
    for a in (0.,2.):
        options.append((a,min(1.,max(0.,(zy - a*xz) / zz)) if zz else 0.))
    for b in (0.,1.):
        options.append((min(2.,max(0.,(xy - b*xz) / xx)) if xx else 0.,b))
    a,b = min(options,key=lambda p:sum(w*(p[0]*x+p[1]*z-y)**2 for x,z,y,w in rows))
    return {"demand_factor": a,"water_factor": b,"development_intervals":len(rows)}


def metrics(rows):
    errors = [r["prediction_mm"] - r["observed_deficit_mm"] for r in rows]
    return {"targets": len(errors), "mae_mm": mean(map(abs, errors)),
            "rmse_mm": math.sqrt(mean(e*e for e in errors)), "bias_mm": mean(errors),
            "max_mass_residual_mm": max((abs(r["mass_residual_mm"]) for r in rows if r["mass_residual_mm"] is not None),default=None),
            "above_capacity_observation_predictions": sum(r["observation_exceeds_capacity"] for r in rows)}


def paired_interval(primary, baseline, draws=2000):
    """Descriptive calendar-block interval: all treatments share resampled days."""
    index = {(r["treatment"], r["date"]): r for r in baseline}
    differences = defaultdict(list)
    for r in primary:
        b = index[(r["treatment"], r["date"])]
        differences[r["date"]].append(abs(b["prediction_mm"] - b["observed_deficit_mm"])
                                       - abs(r["prediction_mm"] - r["observed_deficit_mm"]))
    first, last = map(date.fromisoformat, (min(differences), max(differences)))
    n = (last - first).days + 1
    dates = [(first + timedelta(days=i)).isoformat() for i in range(n)]
    blocks = [[v for day in dates[start:start+7] for v in differences.get(day, [])]
              for start in range(max(1,n-6))]
    # Missing target dates are retained in the calendar, not compressed to adjacent observations.
    rng = random.Random(20261002)
    values = []
    for _ in range(draws):
        sample = [v for block in rng.choices(blocks,k=math.ceil(n/7)) for v in block]
        if sample:
            values.append(mean(sample))
    values.sort()
    return [values[int(.025*(len(values)-1))],values[int(.975*(len(values)-1))]]
