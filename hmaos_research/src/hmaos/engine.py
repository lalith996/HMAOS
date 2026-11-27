"""Traceable decision path through the active HMAOS agent subset."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date
import hashlib
import json
import math
from pathlib import Path

from .agents import coordinate, irrigation_proposals, roster_status
from .retrieval import explain_decision, retrieve
from .twin import Cell, Weather, step


@dataclass(frozen=True)
class DecisionInputs:
    cells: tuple[Cell, ...]
    weather: Weather
    irrigation_budget_mm: float
    moisture_source: str
    capacity_source: str
    mode: str = "scenario"
    et_source: str = "assumed"
    decision_date: str | None = None
    field_evidence: tuple["FieldEvidence", ...] = ()


@dataclass(frozen=True)
class FieldEvidence:
    variable: str
    value: float
    unit: str
    observed_on: str
    source_id: str
    cell: tuple[int, int] | None = None


def _verify_field_evidence(inputs: DecisionInputs) -> None:
    if not inputs.decision_date:
        raise ValueError("Field advisory requires a dated decision and recorded evidence")
    try:
        decision_day = date.fromisoformat(inputs.decision_date)
    except ValueError as exc:
        raise ValueError("Invalid decision date") from exc
    expected = {}
    for cell in inputs.cells:
        expected[("moisture", (cell.row, cell.col))] = (cell.moisture_mm, "mm", 1)
        expected[("capacity", (cell.row, cell.col))] = (cell.capacity_mm, "mm", 365)
    expected[("reference_et", None)] = (inputs.weather.reference_et_mm, "mm/day", 1)
    supplied = {}
    for item in inputs.field_evidence:
        key = (item.variable, item.cell)
        if key not in expected or key in supplied or not item.source_id.strip():
            raise ValueError("Unknown, duplicate or unattributed field evidence")
        value, unit, maximum_age = expected[key]
        try:
            age = (decision_day - date.fromisoformat(item.observed_on)).days
        except ValueError as exc:
            raise ValueError("Invalid evidence date") from exc
        if not 0 <= age <= maximum_age or item.unit != unit or not math.isfinite(item.value) or not math.isclose(item.value, value, abs_tol=1e-6):
            raise ValueError("Field evidence is stale, mismatched or has an invalid unit")
        supplied[key] = item
    if supplied.keys() != expected.keys():
        raise ValueError("Field advisory requires dated moisture, capacity and ET records")


def run_decision(inputs: DecisionInputs, evidence_path: Path) -> dict:
    """Return recommendations and audit; never actuate a valve or claim crop gain.

    A field advisory requires actual measured moisture and calibrated capacity.
    Scenario mode accepts assumptions but labels every output as simulated.
    """
    if inputs.mode not in {"scenario", "field_advisory"}:
        raise ValueError("mode must be scenario or field_advisory")
    if not inputs.cells or len({(c.row, c.col) for c in inputs.cells}) != len(inputs.cells):
        raise ValueError("At least one unique spatial unit is required")
    if (not inputs.weather.provenance or
            not all(math.isfinite(value) for value in
                    (inputs.weather.rain_mm, inputs.weather.reference_et_mm,
                     inputs.weather.mean_temp_c)) or
            inputs.weather.rain_mm < 0 or inputs.weather.reference_et_mm < 0):
        raise ValueError("Weather needs source provenance and nonnegative rain/ET")
    for cell in inputs.cells:
        cell.validate()
    if inputs.mode == "field_advisory":
        if (inputs.moisture_source != "measured_on_farm" or
                inputs.capacity_source != "locally_calibrated" or
                inputs.et_source not in {"local_reference_et", "validated_weather_model"}):
            raise ValueError("Field advisory requires measured on-farm water, locally calibrated capacity and validated ET")
        _verify_field_evidence(inputs)
    predecision_evidence = retrieve("irrigation weather soil evidence", evidence_path)
    proposals = irrigation_proposals(inputs.cells, inputs.weather)
    approved, audit = coordinate(proposals, irrigation_budget_mm=inputs.irrigation_budget_mm)
    action_dicts = [asdict(action) for action in approved]
    cited = [explain_decision({"irrigation": action}, evidence_path) for action in action_dicts]
    active_inputs = {"weather", "irrigation_budget", "policy_objectives",
                     "constraints", "action_log", "organic_allowlist"}
    if inputs.moisture_source == "measured_on_farm" and inputs.capacity_source == "locally_calibrated":
        active_inputs.add("soil")
    if all(cell.crop is not None for cell in inputs.cells):
        active_inputs.add("crop")
    snapshot = {"mode": inputs.mode, "cells": [asdict(cell) for cell in inputs.cells],
                "weather": asdict(inputs.weather), "irrigation_budget_mm": inputs.irrigation_budget_mm,
                "moisture_source": inputs.moisture_source, "capacity_source": inputs.capacity_source,
                "et_source": inputs.et_source, "decision_date": inputs.decision_date,
                "field_evidence": [asdict(item) for item in inputs.field_evidence]}
    decision_id = hashlib.sha256(json.dumps(snapshot, sort_keys=True).encode()).hexdigest()[:20]
    result = {"decision_id": decision_id,
              "status": "simulated_counterfactual" if inputs.mode == "scenario" else "human_review_advisory",
              "input_snapshot": snapshot, "agent_roster": roster_status(active_inputs),
              "scenario_executed_roles": ["IrrigationScheduler", "PolicyAgent", "AuditAgent"]
                                         if inputs.mode == "scenario" else [],
              "proposals": [asdict(action) for action in proposals], "approved_actions": action_dicts,
              "coordination_audit": audit, "source_explanations": cited,
              "predecision_evidence": predecision_evidence,
              "retrieval_action_scope": "bibliographic context only; source-schema decisions use run_observation_decision",
              "outcome_claim": "none; no measured intervention outcome is linked to this decision"}
    if inputs.mode == "scenario":
        evolved = step(inputs.cells, inputs.weather, approved)
        result["simulated_state"] = {"cells": [asdict(cell) for cell in evolved.cells],
                                     "water_residual_mm": evolved.water_residual_mm,
                                     "note": evolved.note}
    return result


def run_observation_decision(packet, irrigation_budget_mm: float, source_catalog: list[dict],
                             *, retrieval: bool = True, shuffled: bool = False) -> dict:
    """Source-schema retrieval precedes sufficiency checks and irrigation allocation.

    Archived observation replay is not live field advice or crop-outcome validation.
    """
    from .evidence_gate import evidence_decision
    result = evidence_decision(packet, irrigation_budget_mm, source_catalog,
                               retrieval=retrieval, shuffled=shuffled)
    result["executed_roles"] = ["IrrigationScheduler", "PolicyAgent", "AuditAgent"]
    result["status"] = "archived_observation_evidence_replay"
    return result
