"""Evidence checks for recorded deficit observations and historical weather.

These checks establish a declared input contract, not agronomic safety.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date
import math


@dataclass(frozen=True)
class Observation:
    variable: str
    value: float | str | None
    unit: str
    observed_on: str
    available_on: str
    source_id: str


@dataclass(frozen=True)
class EvidencePacket:
    decision_on: str
    source_id: str
    profile_depth_mm: float
    observations: tuple[Observation, ...]


def assess_evidence(packet: EvidencePacket, schema: dict) -> dict:
    reasons = []
    try:
        decision_day = date.fromisoformat(packet.decision_on)
    except (ValueError, TypeError):
        return {"supported": False, "reasons": ["invalid_decision_date"]}
    if schema.get("source_id") != packet.source_id or schema.get("profile_depth_mm") != packet.profile_depth_mm:
        reasons.append("source_schema_mismatch")
    expected = {"deficit_mm": "mm", "rain_history_mm": "mm/day", "demand_history_mm": "mm/day"}
    supplied = {}
    for record in packet.observations:
        if record.variable not in expected or record.variable in supplied:
            reasons.append("unknown_or_duplicate_record")
            continue
        supplied[record.variable] = record
        if record.source_id != packet.source_id or not record.source_id:
            reasons.append("missing_or_mismatched_source")
        if record.unit != expected[record.variable]:
            reasons.append("wrong_unit")
        if isinstance(record.value, bool) or not isinstance(record.value, (int, float)) or not math.isfinite(record.value) or record.value < 0:
            reasons.append("missing_or_invalid_value")
        elif record.variable == "deficit_mm" and record.value > packet.profile_depth_mm:
            reasons.append("outside_profile_bound")
        try:
            observed = date.fromisoformat(record.observed_on)
            available = date.fromisoformat(record.available_on)
        except (ValueError, TypeError):
            reasons.append("invalid_observation_date")
            continue
        if observed >= decision_day or available > decision_day or available <= observed:
            reasons.append("unavailable_at_decision")
        if (decision_day - observed).days > 1:
            reasons.append("stale_observation")
    if supplied.keys() != expected.keys():
        reasons.append("missing_required_observation")
    return {"supported": not reasons, "reasons": sorted(set(reasons)),
            "evidence_scope": "declared retrospective input-sufficiency contract"}


def source_schema(catalog: list[dict], source_id: str, *, retrieval: bool,
                  shuffled: bool = False) -> dict:
    """Exact source lookup; static and retrieved arms possess identical knowledge."""
    by_id = {entry["source_id"]: entry for entry in catalog}
    if len(by_id) != len(catalog) or source_id not in by_id:
        raise ValueError("Catalog needs one trusted schema for each source")
    if shuffled:
        ordered = sorted(by_id)
        return by_id[ordered[(ordered.index(source_id) + 1) % len(ordered)]]
    if retrieval:
        return next(entry for entry in catalog if entry["source_id"] == source_id)
    return by_id[source_id]


def capped_request(packet: EvidencePacket, budget_mm: float) -> float:
    if not math.isfinite(budget_mm) or budget_mm < 0:
        raise ValueError("Nonnegative finite budget required")
    values = {record.variable: record.value for record in packet.observations}
    def finite(name):
        value = values.get(name)
        return max(0.0, value) if isinstance(value, (int, float)) and math.isfinite(value) else 0.0
    return min(budget_mm, max(0.0, finite("deficit_mm") - 40.0 - finite("rain_history_mm")))


def evidence_decision(packet: EvidencePacket, budget_mm: float, catalog: list[dict],
                      *, retrieval: bool = True, shuffled: bool = False) -> dict:
    # Retrieval precedes the gate and allocation. Corrupt schema can cause abstention.
    schema = source_schema(catalog, packet.source_id, retrieval=retrieval, shuffled=shuffled)
    gate = assess_evidence(packet, schema)
    return {"abstained": not gate["supported"],
            "action_mm": capped_request(packet, budget_mm) if gate["supported"] else 0.0,
            "reasons": gate["reasons"], "predecision_source_schema": schema["source_id"],
            "retrieval_enabled": retrieval, "input_packet": asdict(packet),
            "outcome_claim": "none; evidence sufficiency is not measured farming efficacy"}
