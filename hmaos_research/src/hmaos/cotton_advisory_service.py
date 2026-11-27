"""Label-free, read-only cotton proxy-alert service.

The evaluator owns current targets. This interface accepts only dated evidence
and explicitly received historical feedback. It never returns irrigation doses.
This engineering refactor does not create new scientific validation.
"""
from dataclasses import asdict, dataclass
from datetime import date, timedelta
import hashlib
import json
from math import isfinite, sqrt


@dataclass(frozen=True, slots=True)
class Observation:
    observed_on: str
    received_on: str
    depletion: float
    source: str


@dataclass(frozen=True, slots=True)
class ForcingDay:
    day: str
    received_on: str
    reference_et_mm: float
    rainfall_mm: float
    irrigation_mm: float
    source: str


@dataclass(frozen=True, slots=True)
class EvidencePacket:
    decision_date: str
    experiment: str
    plot: str
    observation: Observation | None
    forcing: tuple[ForcingDay, ...] | None
    profile_available_water_mm: float | None
    soil_source: str
    receipt_basis: str  # assumed_replay or recorded
    mode: str = "retrospective_proxy_alert"


@dataclass(frozen=True, slots=True)
class ReceivedFeedback:
    forecast_date: str
    received_on: str
    observed_depletion: float
    uncorrected_forecast: float
    experiment: str
    plot: str
    source: str


@dataclass(frozen=True, slots=True)
class FrozenModel:
    eto_coefficient: float
    water_coefficient: float
    flux_residuals: tuple[float, ...]
    observation_residuals: tuple[float, ...]
    model_source: str
    shrinkage: int = 10
    window_days: int = 45


def advise(packet: EvidencePacket, model: FrozenModel, *, method: str,
           feedback: tuple[ReceivedFeedback, ...] = ()) -> dict:
    """Explicit method selection; no best-on-test or automatic switching logic."""
    if method not in {"cost", "persistence", "flux", "flux_online"}:
        raise ValueError("Unknown advisory method")
    if packet.mode != "retrospective_proxy_alert":
        raise ValueError("This component is validated only as a retrospective proxy benchmark")
    if packet.receipt_basis not in {"assumed_replay", "recorded"}:
        raise ValueError("Receipt provenance must be explicit")
    now = date.fromisoformat(packet.decision_date)
    if (not model.model_source or model.shrinkage <= 0 or model.window_days < 10
            or not all(isfinite(x) for x in (model.eto_coefficient, model.water_coefficient,
                                            *model.flux_residuals, *model.observation_residuals))
            or not model.flux_residuals or not model.observation_residuals):
        raise ValueError("Invalid or unattributed model")
    if not packet.experiment or not packet.plot:
        raise ValueError("Experiment and plot identifiers required")
    # All received feedback is checked, even if a particular method ignores it.
    keys = set()
    for f in feedback:
        origin, received = date.fromisoformat(f.forecast_date), date.fromisoformat(f.received_on)
        key = (f.experiment, f.plot, f.forecast_date)
        if (f.experiment != packet.experiment or key in keys or not f.source
                or not isfinite(f.observed_depletion) or not isfinite(f.uncorrected_forecast)
                or received > now or received < origin+timedelta(days=10)):
            raise ValueError("Feedback is duplicated, cross-experiment, unreceived or invalid")
        keys.add(key)
    snapshot = {"packet": asdict(packet), "model": asdict(model), "method": method,
                "received_feedback": [asdict(f) for f in feedback]}
    digest = hashlib.sha256(json.dumps(snapshot, sort_keys=True, allow_nan=False).encode()).hexdigest()
    p = forecast = base_forecast = None
    bias = 0.0
    reason = "missing_history"
    obs = packet.observation
    if obs is not None:
        observed, received = date.fromisoformat(obs.observed_on), date.fromisoformat(obs.received_on)
        age = (now-observed).days
        if not obs.source or not isfinite(obs.depletion) or age < 10 or received < observed or received > now:
            raise ValueError("Routine observation is invalid or not yet available under the ten-day replay")
        forecast = base_forecast = obs.depletion
        residuals = model.observation_residuals
        if method in {"flux", "flux_online"}:
            if packet.forcing is None or packet.profile_available_water_mm is None:
                forecast = base_forecast = None
                reason = "missing_forcing_or_soil"
            else:
                taw = packet.profile_available_water_mm
                if not packet.soil_source or not isfinite(taw) or taw <= 0:
                    raise ValueError("Invalid or unattributed soil profile")
                expected = {(observed+timedelta(days=i)).isoformat() for i in range(1, age)}
                supplied = [x.day for x in packet.forcing]
                if len(supplied) != len(set(supplied)) or set(supplied) != expected:
                    raise ValueError("Forcing must cover every interior day exactly once")
                eto = water = 0.0
                for f in sorted(packet.forcing, key=lambda f: f.day):
                    day, received = date.fromisoformat(f.day), date.fromisoformat(f.received_on)
                    vals = (f.reference_et_mm, f.rainfall_mm, f.irrigation_mm)
                    if (not f.source or received < day or received > now
                            or not all(isfinite(x) and x >= 0 for x in vals)):
                        raise ValueError("Forcing is unreceived, unattributed or invalid")
                    eto += f.reference_et_mm
                    water += f.rainfall_mm+f.irrigation_mm
                base_forecast = obs.depletion+model.eto_coefficient*(eto/taw)+model.water_coefficient*(water/taw)
                forecast = base_forecast
                residuals = model.flux_residuals
                if method == "flux_online":
                    mature = [f for f in feedback if now-timedelta(days=model.window_days) <=
                              date.fromisoformat(f.forecast_date) <= now-timedelta(days=10)]
                    bias = sum(f.observed_depletion-f.uncorrected_forecast for f in mature)/(len(mature)+model.shrinkage)
                    forecast += bias
        if forecast is not None:
            cut = (.65-forecast)/sqrt(age)
            p = (1+sum(r >= cut for r in residuals))/(len(residuals)+2)
            reason = "probability_based_selection"
    if p is None:
        action = None
    elif method == "persistence":
        action = int(obs.depletion >= .65)
        reason = "last_available_observation"
    else:
        action = min(((2*(1-p),1),(4*p,0),(.6,None)),key=lambda x:(x[0],x[1] is None))[1]
        if action is None:
            reason = "expected_error_cost_exceeds_abstention_cost"
    return {"decision_id": digest, "method": method, "advice": action,
            "probability": p, "forecast": forecast, "uncorrected_forecast": base_forecast,
            "online_bias": bias, "reason": reason, "receipt_basis": packet.receipt_basis,
            "status": "retrospective_proxy_alert", "endpoint": "40–120 cm depletion >= 0.65",
            "outcome_claim": "No measured irrigation, yield, water-saving or profit effect",
            "action_type": "proxy_alert_only", "model_source": model.model_source}
