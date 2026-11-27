"""Six-layer, 18-role roster with explicit data requirements and a safe coordinator."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any

from .twin import Action, Cell, Weather


@dataclass(frozen=True)
class AgentSpec:
    name: str
    layer: str
    required_inputs: tuple[str, ...]
    operational: bool


AGENTS = (
    AgentSpec("SoilSensor", "sensing", ("soil",), True),
    AgentSpec("WeatherSensor", "sensing", ("weather",), True),
    AgentSpec("CropMonitor", "sensing", ("crop",), True),
    AgentSpec("YieldPredictor", "sensing", ("trained_yield_model",), False),
    AgentSpec("DeficiencyDetector", "sensing", ("soil", "local_thresholds"), False),
    AgentSpec("AnomalyDetector", "sensing", ("sensor_time_series",), False),
    AgentSpec("IrrigationScheduler", "field", ("soil", "weather", "irrigation_budget"), True),
    AgentSpec("NutrientAmender", "field", ("soil", "certified_inventory", "local_calibration"), False),
    AgentSpec("CropRecommender", "core", ("soil", "local_crop_catalogue"), False),
    AgentSpec("HarvestPlanner", "core", ("crop", "maturity_observation"), False),
    AgentSpec("RotationOptimiser", "core", ("crop_history", "local_rotation_constraints"), False),
    AgentSpec("InventoryAgent", "supply", ("inventory",), False),
    AgentSpec("ColdChainAgent", "supply", ("storage_temperature", "produce_batches"), False),
    AgentSpec("LogisticsAgent", "supply", ("routes", "orders"), False),
    AgentSpec("QualityAgent", "supply", ("certification_records",), False),
    AgentSpec("DemandTranslator", "market", ("orders",), False),
    AgentSpec("PolicyAgent", "meta", ("policy_objectives", "constraints"), True),
    AgentSpec("AuditAgent", "meta", ("action_log", "organic_allowlist"), True),
)

ORGANIC_ALLOWLIST = frozenset({"compost", "poultry_litter", "digestate"})


def roster_status(available: set[str]) -> list[dict[str, Any]]:
    return [{"name": spec.name, "layer": spec.layer, "operational": spec.operational,
             "available": spec.operational and set(spec.required_inputs) <= available,
             "missing_inputs": sorted(set(spec.required_inputs) - available)} for spec in AGENTS]


def irrigation_proposals(cells: tuple[Cell, ...], weather: Weather,
                         target_fraction: float = 0.6) -> list[Action]:
    """Simple transparent proposal; target is a scenario assumption, not a fitted optimum."""
    if not 0 <= target_fraction <= 1:
        raise ValueError("Invalid moisture target")
    return [Action((cell.row, cell.col),
                   irrigation_mm=max(0.0, target_fraction * cell.capacity_mm
                                     - cell.moisture_mm - weather.rain_mm))
            for cell in cells]


def coordinate(proposals: list[Action], *, irrigation_budget_mm: float,
               organic_budget_kg: float = 0.0) -> tuple[list[Action], dict]:
    """Apply resource caps and reject uncertified amendment names before execution."""
    if not all(math.isfinite(value) and value >= 0 for value in
               (irrigation_budget_mm, organic_budget_kg)):
        raise ValueError("Budgets must be finite and nonnegative")
    if len({action.cell for action in proposals}) != len(proposals):
        raise ValueError("Duplicate spatial action")
    if any(not math.isfinite(value) or value < 0 for action in proposals
           for value in (action.irrigation_mm, action.organic_amendment_kg)):
        raise ValueError("Resource requests must be finite and nonnegative")
    if any(action.organic_amendment_kg and action.amendment_label not in ORGANIC_ALLOWLIST
           for action in proposals):
        raise ValueError("Amendment absent from project allowlist; local certification still required")
    total_water = sum(action.irrigation_mm for action in proposals)
    total_organic = sum(action.organic_amendment_kg for action in proposals)
    water_scale = min(1.0, irrigation_budget_mm / total_water) if total_water else 1.0
    organic_scale = min(1.0, organic_budget_kg / total_organic) if total_organic else 1.0
    approved = [Action(action.cell, action.irrigation_mm * water_scale,
                       action.organic_amendment_kg * organic_scale,
                       action.amendment_label, action.crop) for action in proposals]
    audit = {"requested_water_mm": total_water, "approved_water_mm": sum(a.irrigation_mm for a in approved),
             "water_budget_mm": irrigation_budget_mm, "requested_organic_kg": total_organic,
             "approved_organic_kg": sum(a.organic_amendment_kg for a in approved),
             "organic_budget_kg": organic_budget_kg, "status": "simulated_decision"}
    return approved, audit
