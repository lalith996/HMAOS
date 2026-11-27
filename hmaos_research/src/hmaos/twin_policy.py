"""Finite-action planning and evidence checks for a simulation prototype.

These are general software components, not a validated agronomic policy. Scenario
utilities must come from an independently specified prediction/evaluation design.
"""
from dataclasses import dataclass
from datetime import date
from itertools import product
import math


def _number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    return float(value)


@dataclass(frozen=True)
class Evidence:
    record_id: str
    observed_on: date
    available_on: date
    max_age_days: int

    def usable(self, day):
        return (isinstance(self.max_age_days, int) and not isinstance(self.max_age_days, bool)
                and self.max_age_days >= 0
                and self.observed_on <= self.available_on <= day
                and 0 <= (day - self.observed_on).days <= self.max_age_days)


@dataclass(frozen=True)
class Action:
    action_id: str
    plot_id: str
    area_ha: float
    irrigation_mm: float
    amendment_kg_ha: float
    material_id: str | None
    required_evidence: tuple[str, ...]
    # Coherent scenario IDs are supplied separately to the planner.
    utilities: tuple[float, ...]

    @property
    def water_m3(self):
        return self.area_ha * self.irrigation_mm * 10.0

    @property
    def amendment_kg(self):
        return self.area_ha * self.amendment_kg_ha

    def check(self):
        for name in ('area_ha', 'irrigation_mm', 'amendment_kg_ha'):
            v = _number(getattr(self, name), name)
            if v < 0 or (name == 'area_ha' and v == 0):
                raise ValueError(f"invalid {name}")
        if not self.action_id or not self.plot_id or not self.required_evidence:
            raise ValueError('action, plot and evidence identifiers are required')
        if len(set(self.required_evidence)) != len(self.required_evidence):
            raise ValueError('duplicate evidence identifiers')
        if self.amendment_kg_ha > 0 and not self.material_id:
            raise ValueError('amendment requires a material identifier')
        if not self.utilities:
            raise ValueError('missing scenario utilities')
        for value in self.utilities:
            _number(value, 'utility')


def feasible_actions(actions, records, day, permitted_materials):
    """Filter action-linked evidence. Does not verify passage entailment or law."""
    if len({r.record_id for r in records}) != len(records):
        raise ValueError('duplicate record identifiers')
    lookup = {r.record_id: r for r in records}
    allowed, rejected = [], {}
    if len({a.action_id for a in actions}) != len(actions):
        raise ValueError('duplicate action identifiers')
    for action in actions:
        action.check()
        reason = None
        if action.amendment_kg_ha > 0 and action.material_id not in permitted_materials:
            reason = 'material_not_in_configured_allowlist'
        elif any(e not in lookup or not lookup[e].usable(day) for e in action.required_evidence):
            reason = 'missing_stale_or_unavailable_evidence'
        if reason:
            rejected[action.action_id] = reason
        else:
            allowed.append(action)
    return allowed, rejected


def select_joint_plan(groups, water_m3, material_kg, scenario_ids, max_combinations=100000):
    """Exact maximin enumeration over aligned scenario utilities; no novelty claim.

    Each group is one plot's already-gated alternatives. Constraints apply jointly.
    Material stocks are per material, never interchangeable. Returns None if no
    joint plan is feasible, including when a plot has no supported option.
    """
    if _number(water_m3, 'water budget') < 0:
        raise ValueError('negative water budget')
    for stock in material_kg.values():
        if _number(stock, 'material stock') < 0:
            raise ValueError('negative material stock')
    if not scenario_ids or len(set(scenario_ids)) != len(scenario_ids):
        raise ValueError('scenario identifiers must be nonempty and unique')
    if not groups or any(not group for group in groups):
        return None
    if math.prod(len(g) for g in groups) > max_combinations:
        raise ValueError('enumeration limit exceeded; do not silently approximate')
    plots, ids = set(), set()
    for group in groups:
        if len({a.plot_id for a in group}) != 1 or group[0].plot_id in plots:
            raise ValueError('each plot must have exactly one action group')
        if len({a.area_ha for a in group}) != 1:
            raise ValueError('plot area differs between alternatives')
        plots.add(group[0].plot_id)
        for a in group:
            a.check()
            if a.action_id in ids or len(a.utilities) != len(scenario_ids):
                raise ValueError('duplicate action or inconsistent scenario count')
            ids.add(a.action_id)
    best = None
    for plan in product(*groups):
        water = math.fsum(a.water_m3 for a in plan)
        stocks = {m: math.fsum(a.amendment_kg for a in plan if a.material_id == m)
                  for m in {a.material_id for a in plan if a.amendment_kg > 0}}
        if water > water_m3 or any(v > material_kg.get(m, 0) for m, v in stocks.items()):
            continue
        scores = tuple(math.fsum(a.utilities[j] for a in plan) for j in range(len(scenario_ids)))
        # Deterministic ties prefer lower water, then material, then lexical IDs.
        key = (-min(scores), water, math.fsum(stocks.values()), tuple(sorted(a.action_id for a in plan)))
        if best is None or key < best[0]:
            best = (key, dict(actions=tuple(sorted(a.action_id for a in plan)),
                              worst_scenario_utility=min(scores), scenario_utilities=scores,
                              water_m3=water, material_kg=stocks))
    return best[1] if best else None


def validate_proposal(proposal, allowed_actions):
    """Require exact schema and action-linked evidence; no arbitrary tool calls."""
    if not isinstance(proposal, dict) or set(proposal) != {'action_id', 'evidence_ids'}:
        raise ValueError('proposal schema mismatch')
    if not isinstance(proposal['action_id'], str):
        raise ValueError('invalid action identifier')
    citations = proposal['evidence_ids']
    if (not isinstance(citations, list) or any(not isinstance(x, str) for x in citations)
            or len(citations) != len(set(citations))):
        raise ValueError('invalid evidence list')
    lookup = {a.action_id: a for a in allowed_actions}
    if len(lookup) != len(allowed_actions):
        raise ValueError('duplicate action identifiers')
    if proposal['action_id'] not in lookup:
        raise ValueError('action not allowed')
    action = lookup[proposal['action_id']]
    if set(citations) != set(action.required_evidence):
        raise ValueError('evidence does not match the action contract')
    return action


def irrigation_menu(actions, profile_vwc, threshold_vwc):
    """Enforce a declared threshold contract, not an agronomic universal rule.

    This guard does not validate the measurement or calibrate the threshold.
    Evidence-date checks and farm-wide budget checks must still be applied.
    """
    vwc = _number(profile_vwc, 'profile water content')
    threshold = _number(threshold_vwc, 'water-content threshold')
    if not 0 <= vwc <= 1 or not 0 <= threshold <= 1:
        raise ValueError('volumetric water fractions must lie in [0,1]')
    return [a for a in actions if a.irrigation_mm == 0 or vwc < threshold]
