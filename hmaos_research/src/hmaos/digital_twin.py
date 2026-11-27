"""Measured-state water twin. Observations enter only on their recorded date."""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date, timedelta
import math

from .twin import predict_deficit_mm


def _nonnegative(value: float, label: str) -> None:
    if not math.isfinite(value) or value < 0:
        raise ValueError(f"{label} must be finite and nonnegative")


@dataclass(frozen=True)
class WaterTwinState:
    date: date
    predicted_deficit_mm: float
    last_observed_date: date
    last_observed_deficit_mm: float
    observation_source: str
    updates: int = 0


def initialize_water_twin(day: date, measured_deficit_mm: float, source: str) -> WaterTwinState:
    _nonnegative(measured_deficit_mm, "Measured deficit")
    if not source.strip():
        raise ValueError("Measurement source is required")
    return WaterTwinState(day, measured_deficit_mm, day, measured_deficit_mm, source)


def advance_water_twin(state: WaterTwinState, day: date, crop_demand_mm: float,
                       gross_water_mm: float, *, demand_factor: float = 1.0,
                       water_factor: float = 1.0) -> WaterTwinState:
    if day != state.date + timedelta(days=1):
        raise ValueError("Water twin must advance exactly one day")
    for label, value in (("Crop demand", crop_demand_mm), ("Gross water", gross_water_mm),
                         ("Demand factor", demand_factor), ("Water factor", water_factor)):
        _nonnegative(value, label)
    prediction = predict_deficit_mm(state.predicted_deficit_mm, crop_demand_mm,
                                    gross_water_mm, demand_factor=demand_factor,
                                    water_factor=water_factor)
    return replace(state, date=day, predicted_deficit_mm=prediction)


def assimilate_water_twin(state: WaterTwinState, day: date, measured_deficit_mm: float,
                          source: str) -> WaterTwinState:
    if day != state.date:
        raise ValueError("Measurement date must match the current twin date")
    _nonnegative(measured_deficit_mm, "Measured deficit")
    if not source.strip():
        raise ValueError("Measurement source is required")
    return replace(state, predicted_deficit_mm=measured_deficit_mm,
                   last_observed_date=day, last_observed_deficit_mm=measured_deficit_mm,
                   observation_source=source, updates=state.updates + 1)
