"""Explicitly simulated plot/grid state. Parameters require local calibration before use."""

from __future__ import annotations

from dataclasses import dataclass, replace
import math
from typing import Iterable


@dataclass(frozen=True)
class Cell:
    row: int
    col: int
    moisture_mm: float
    capacity_mm: float
    nitrate_mg_kg: float
    available_p_mg_kg: float
    exchangeable_k_cmol_kg: float
    ph: float
    organic_c_g_kg: float
    crop: str | None = None
    harvested_kg: float = 0.0

    def validate(self) -> None:
        numbers = (self.moisture_mm, self.capacity_mm, self.nitrate_mg_kg,
                   self.available_p_mg_kg, self.exchangeable_k_cmol_kg,
                   self.ph, self.organic_c_g_kg, self.harvested_kg)
        if not all(math.isfinite(value) for value in numbers):
            raise ValueError("Cell values must be finite")
        if self.row < 0 or self.col < 0 or self.capacity_mm <= 0:
            raise ValueError("Invalid cell geometry/capacity")
        if not 0 <= self.moisture_mm <= self.capacity_mm:
            raise ValueError("Moisture must be within [0, capacity]")
        if not 0 <= self.ph <= 14:
            raise ValueError("pH must be within [0, 14]")
        if min(self.nitrate_mg_kg, self.available_p_mg_kg,
               self.exchangeable_k_cmol_kg, self.organic_c_g_kg) < 0:
            raise ValueError("Concentrations must be nonnegative")


@dataclass(frozen=True)
class Weather:
    rain_mm: float
    mean_temp_c: float
    reference_et_mm: float
    provenance: str


@dataclass(frozen=True)
class Action:
    cell: tuple[int, int]
    irrigation_mm: float = 0.0
    organic_amendment_kg: float = 0.0
    amendment_label: str | None = None
    crop: str | None = None


@dataclass(frozen=True)
class StepResult:
    cells: tuple[Cell, ...]
    applied_irrigation_mm: float
    rain_mm: float
    evapotranspiration_mm: float
    drainage_mm: float
    water_residual_mm: float
    note: str = "simulated counterfactual; nutrient and crop effects are not field validated"


def predict_deficit_mm(start_deficit_mm: float, crop_demand_mm: float,
                       gross_water_mm: float, *, demand_factor: float = 1.0,
                       water_factor: float = 1.0) -> float:
    """One-step nonnegative root-zone water-deficit balance in millimetres."""
    if min(start_deficit_mm, crop_demand_mm, gross_water_mm, demand_factor, water_factor) < 0:
        raise ValueError("Water-balance inputs and coefficients must be nonnegative")
    return max(0.0, start_deficit_mm + demand_factor * crop_demand_mm
               - water_factor * gross_water_mm)


def step(cells: Iterable[Cell], weather: Weather, actions: Iterable[Action],
         *, lateral_fraction: float = 0.0) -> StepResult:
    """Daily water balance. Nutrient effects of amendments are intentionally absent.

    Each cell is a separate unit. Water residual should be ~0. Rain/ET come from
    the supplied source or clearly labelled scenario. No harvest is generated.
    """
    state = {(cell.row, cell.col): cell for cell in cells}
    if not state or not 0 <= lateral_fraction <= 0.25:
        raise ValueError("At least one cell and lateral_fraction in [0, .25] required")
    if not math.isfinite(lateral_fraction):
        raise ValueError("Lateral fraction must be finite")
    for cell in state.values():
        cell.validate()
    if not all(math.isfinite(value) and value >= 0 for value in
               (weather.rain_mm, weather.reference_et_mm)) or not math.isfinite(weather.mean_temp_c):
        raise ValueError("Negative rain/ET")
    action_by_cell: dict[tuple[int, int], Action] = {}
    for action in actions:
        if action.cell not in state or action.cell in action_by_cell:
            raise ValueError("Unknown cell or duplicate action")
        if action.irrigation_mm < 0 or action.organic_amendment_kg < 0:
            raise ValueError("Negative resource request")
        if action.organic_amendment_kg and not action.amendment_label:
            raise ValueError("Organic amendment must be named")
        action_by_cell[action.cell] = action
    initial = sum(cell.moisture_mm for cell in state.values())
    irrigation = 0.0
    et = 0.0
    drainage = 0.0
    next_state = {}
    for key, cell in state.items():
        action = action_by_cell.get(key, Action(key))
        irrigation += action.irrigation_mm
        supply = cell.moisture_mm + weather.rain_mm + action.irrigation_mm
        actual_et = min(supply, weather.reference_et_mm)
        et += actual_et
        remaining = supply - actual_et
        overflow = max(0.0, remaining - cell.capacity_mm)
        drainage += overflow
        next_state[key] = replace(cell, moisture_mm=remaining - overflow,
                                  crop=action.crop or cell.crop)
    if lateral_fraction:
        # Conservative pairwise exchange between orthogonally adjacent cells.
        delta = {key: 0.0 for key in next_state}
        for (row, col), cell in next_state.items():
            for neighbor in ((row + 1, col), (row, col + 1)):
                if neighbor in next_state:
                    other = next_state[neighbor]
                    flow = lateral_fraction * (cell.moisture_mm - other.moisture_mm)
                    delta[(row, col)] -= flow
                    delta[neighbor] += flow
        for key, amount in delta.items():
            old = next_state[key]
            adjusted = old.moisture_mm + amount
            excess = max(0.0, adjusted - old.capacity_mm)
            drainage += excess
            next_state[key] = replace(old, moisture_mm=max(0.0, adjusted - excess))
    ending = sum(cell.moisture_mm for cell in next_state.values())
    residual = ending - (initial + len(state) * weather.rain_mm + irrigation - et - drainage)
    return StepResult(tuple(sorted(next_state.values(), key=lambda x: (x.row, x.col))),
                      irrigation, len(state) * weather.rain_mm, et, drainage, residual)
