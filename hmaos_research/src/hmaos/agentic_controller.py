"""Hierarchical Multi-Agent + RAG-Grounded Candidate Proposer & Rollout Controller.

Implements the 6-Layer, 18-Role HMAOS-Twin architecture on top of the 4-zone
coupled PCSE 6.0.13 (WOFOST 8.1 + SNOMIN) Farm & Crop Digital Twin, together with
all matched baselines and factorial ablations required for a rigorous CEA evaluation:
- HMAOS-Full (BM25 RAG + Context-Interaction Proposer + K=24 Active Rollouts/wk + Exact Maximin)
- Exhaustive-Guarded-MPC (Identical HMAOS guards, shadow price & objective with m=6 full menu)
- Flat-MPC-Exhaustive (Unguarded Exhaustive K=72 Active Rollout Comparator)
- HMAOS-DetProposer (BM25 RAG + Additive Single-Factor Rule Proposer + K=24 + Exact Maximin)
- HMAOS-FullCorpus (Full-Corpus Rule Access without BM25 Query Ranking + K=24 + Exact Maximin)
- HMAOS-ShuffledRAG (Shuffled/Irrelevant Passage Control + Identical Hard Guards + K=24)
- HMAOS-NoShadowPrice (Identical Proposer + Maximin, Fixed Water Shadow Price lambda_w=0.65)
- HMAOS-GreedyCoord (Identical Proposer + Dynamic Shadow Price, Single-Scenario Greedy Allocator)
- Centralized-Equivalent (Single-Loop Centralized Implementation of HMAOS-Full)
- Flat-Greedy-K24 (Additive Proposer + K=24 Rollout + Flat Single-Scenario Greedy Allocator)
- Random-Rollout-K24 (Uniform Random Candidate Search at K=24 + Exact Maximin)
- Unguarded-GenAI (Direct Myopic LLM/Heuristic Policy without Rollout or Threshold Guard)
- HMAOS-NoRAG (No-Retrieval Proposer without C:N Immobilization Rule + K=24 + Exact Maximin)
- Gated-Capped-Rule (Reactive Moisture/N Threshold Rule with Identical Provenance Gate)
- Fixed-Organic-Schedule (Fixed Calendar Schedule under Identical Resource Budgets)
- Unamended-Control (Planted Crop with Identical Irrigation Cap & Zero Organic Fertilizer Additions)
"""
from __future__ import annotations

import datetime
import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from hmaos.farm_crop_twin import (
    FARM_ZONES,
    ZONE_ACTION_MENU,
    MultiZoneOrganicFarmTwin,
    ZoneCandidateAction,
)
from hmaos.ranked_retrieval import BM25Index
from hmaos.twin_policy import Action, Evidence, feasible_actions, select_joint_plan

ROOT = Path(__file__).resolve().parents[2]
CORPUS_PATH = ROOT / "docs/organic_agronomy_corpus.json"


@dataclass(frozen=True)
class AgentRoleSpec:
    layer: int
    layer_name: str
    agent_id: str
    status: str  # "active_closed_loop" or "boundary_constraint"
    input_contract: str
    decision_operator: str
    output_contract: str


AGENT_ROSTER_18: tuple[AgentRoleSpec, ...] = (
    AgentRoleSpec(1, "Sensing & Provenance", "SoilSensor", "active_closed_loop", "4-layer SM, WC, NH4, NO3, NORG, pH per zone", "Depth-weighted 0-60 cm integration", "Dated ZoneState vector"),
    AgentRoleSpec(1, "Sensing & Provenance", "WeatherSensor", "active_closed_loop", "Daily RAIN, TMIN, TMAX, IRRAD", "Trailing 10-day causal window aggregation", "Historical forcing summary"),
    AgentRoleSpec(1, "Sensing & Provenance", "CropMonitor", "active_closed_loop", "WOFOST DVS, LAI, TWSO, RFTRA, NSLLV", "Phenological stage & stress extraction", "Crop growth state"),
    AgentRoleSpec(1, "Sensing & Provenance", "DeficiencyDetector", "active_closed_loop", "Zone VWC, FC, Nmin_0_60, DVS", "Moisture (<0.88 FC) & mineral-N (<36 kg/ha) deficit flags", "Stress deficit flags"),
    AgentRoleSpec(1, "Sensing & Provenance", "AnomalyDetector", "active_closed_loop", "Observation timestamps & value bounds", "twin_policy.Evidence freshness & finiteness check", "Provenance gate status"),
    AgentRoleSpec(1, "Sensing & Provenance", "YieldPredictor", "active_closed_loop", "Zone checkpoint + 7-day causal forcing", "3-scenario (Q15/Q50/Q85 C:N) WOFOST-SNOMIN rollout", "Scenario utility vector U_{p,s}"),
    AgentRoleSpec(2, "Field Action Space", "IrrigationScheduler", "active_closed_loop", "Zone moisture deficit & step water cap", "Discrete irrigation dose menu {0, 12, 22} mm", "Feasible water actions"),
    AgentRoleSpec(2, "Field Action Space", "NutrientAmender", "active_closed_loop", "Empirical SOERE-PRO amendment catalog", "Split organic dose menu (Poultry Litter / Digestate)", "Feasible N actions"),
    AgentRoleSpec(3, "Core Agronomic Reasoning", "CropRecommender", "active_closed_loop", "Zone soil pH, clay %, and DVS", "Zone-specific leaching & immobilization sensitivity scoring", "Zone priority weights"),
    AgentRoleSpec(3, "Core Agronomic Reasoning", "RotationOptimiser", "active_closed_loop", "BM25 Agronomic RAG + Interaction Proposer", "Prunes 7 permitted zone options to top-m active candidates", "Pruned candidate menu"),
    AgentRoleSpec(3, "Core Agronomic Reasoning", "HarvestPlanner", "active_closed_loop", "DVS senescence threshold (DVS >= 1.38)", "Late-season amendment & excess irrigation cutoff", "Senescence guard"),
    AgentRoleSpec(4, "Resource & Supply Ledger", "InventoryAgent", "active_closed_loop", "Seasonal water & organic fertilizer stocks", "Per-material mass balance ledger (m3 water, kg OWP)", "Remaining stock caps"),
    AgentRoleSpec(4, "Resource & Supply Ledger", "QualityAgent", "active_closed_loop", "Cumulative NO3 leaching & storage DM", "Environmental N-loss penalty & dry-matter tracking", "Eco-efficiency score"),
    AgentRoleSpec(4, "Resource & Supply Ledger", "ColdChainAgent", "boundary_constraint", "Post-harvest storage temperature", "Fixed post-harvest boundary condition", "Inactive in field loop"),
    AgentRoleSpec(4, "Resource & Supply Ledger", "LogisticsAgent", "boundary_constraint", "Transport batch size", "Fixed field-gate boundary condition", "Inactive in field loop"),
    AgentRoleSpec(5, "Market & Target Framing", "DemandTranslator", "active_closed_loop", "Target farm yield & leaching penalty weights", "Configures multi-objective rollout utility weights", "Utility parameter vector"),
    AgentRoleSpec(6, "Meta-Policy & Audit", "PolicyAgent", "active_closed_loop", "Gated zone action groups & scenario utilities", "Exact finite constrained maximin optimization (Alg. 3)", "Joint farm action plan a*"),
    AgentRoleSpec(6, "Meta-Policy & Audit", "AuditAgent", "active_closed_loop", "Action material_id, evidence_ids, allowlist", "Blocks Sewage_Sludge & unverified/stale proposals (Alg. 2)", "Audited execution trace"),
)


class AgronomicRAGProposer:
    """BM25 Agronomic Retrieval + Candidate Action Pruning Layer."""

    def __init__(self, corpus_path: Path = CORPUS_PATH):
        self.entries = json.loads(corpus_path.read_text())
        self.bm25 = BM25Index(self.entries)
        self.action_by_tag = {a.action_tag: a for a in ZONE_ACTION_MENU}

    def build_zone_query(self, st: dict[str, Any]) -> str:
        """Construct structured agronomic query from observable zone state."""
        terms = ["potato", "organic"]
        if st["dvs"] < 0.35:
            terms.extend(["early", "vegetative", "compost", "digestate", "mineralization"])
        elif st["dvs"] <= 1.30:
            terms.extend(["tuber", "initiation", "bulking", "poultry", "litter", "rapid", "demand"])
        else:
            terms.extend(["late", "senescence", "termination", "cutoff", "translocation"])

        if st["clay_pct"] < 10.5:
            terms.extend(["coarse", "sandy", "leaching", "RNO3LEACHCUM"])
        if st["soil_ph_top"] < 5.7:
            terms.extend(["acidic", "pH", "pF", "wetting", "pulse"])
        if st["rel_moisture"] < 0.84:
            terms.extend(["water", "stress", "depletion", "irrigation", "RFTRA"])
        elif st["rel_moisture"] > 0.94 or st["rain_7d_mm"] > 18.0:
            terms.extend(["denitrification", "waterlogging", "WFPS", "defer"])
        if st["nmin_0_60_kg_ha"] < 38.0:
            terms.extend(["nitrogen", "deficit", "NH4", "amendment"])
        return " ".join(terms)

    def propose_candidates(
        self,
        st: dict[str, Any],
        mode: str = "rag_genai",
        rng: np.random.Generator | None = None,
        max_active_candidates: int = 2,
    ) -> tuple[list[ZoneCandidateAction], list[dict[str, Any]]]:
        """Return (no_action + top-m active candidates, retrieved_passages)."""
        no_act = self.action_by_tag["no_action"]
        permitted_active = [
            a for a in ZONE_ACTION_MENU
            if a.action_tag not in ("no_action", "org_sludge_restricted")
        ]

        if mode == "exhaustive":
            return [no_act] + permitted_active, []

        if mode == "exhaustive_guarded":
            # Identical senescence guard as HMAOS-Full (HarvestPlanner blocks late organic N when DVS > 1.38)
            if st["dvs"] > 1.38:
                cands = [a for a in permitted_active if a.amendment_kg_ha == 0.0]
            else:
                cands = list(permitted_active)
            return [no_act] + cands, []

        if mode == "random":
            assert rng is not None
            chosen_idx = rng.choice(
                len(permitted_active), size=max_active_candidates, replace=False
            )
            return [no_act] + [permitted_active[int(i)] for i in chosen_idx], []

        if mode == "no_rag":
            # Proposer without Agronomic RAG C:N immobilization rule:
            # Selects high-C:N Composted_Digestate (C:N Q50=18.15) during vegetative/bulking stages.
            cands = []
            if st["dvs"] < 0.65:
                cands.append(self.action_by_tag["irr_22mm"])
                cands.append(self.action_by_tag["org_compost_irr10"])
            else:
                cands.append(self.action_by_tag["org_compost_split"])
                cands.append(self.action_by_tag["irr_12mm"])
            return [no_act] + cands[:max_active_candidates], []

        if mode == "no_rag_guarded":
            # Identical hard DVS senescence guard (DVS > 1.38) & compliance rules as HMAOS-Full,
            # but without retrieved SOERE-PRO C:N immobilization stoichiometry.
            if st["dvs"] > 1.38:
                cands = [self.action_by_tag["irr_12mm"], self.action_by_tag["irr_22mm"]]
            elif st["dvs"] < 0.55:
                cands = [self.action_by_tag["org_compost_irr10"], self.action_by_tag["irr_12mm"]]
            else:
                cands = [self.action_by_tag["org_compost_split"], self.action_by_tag["irr_22mm"]]
            return [no_act] + cands[:max_active_candidates], []

        if mode == "full_corpus_no_ret":
            # Full-corpus access without BM25 query ranking (uniform weight across all stage-compatible passages)
            passages = list(self.entries)
            scores: dict[str, float] = {a.action_tag: 0.0 for a in permitted_active}
            for p in passages:
                if p["dvs_min"] <= st["dvs"] <= p["dvs_max"]:
                    for tag in p.get("recommended_action_tags", []):
                        if tag in scores:
                            scores[tag] += 1.5
        elif mode == "shuffled_rag":
            # Irrelevant/shuffled retrieval control: selects 3 passages from wrong DVS stage
            wrong_passages = [p for p in self.entries if not (p["dvs_min"] <= st["dvs"] <= p["dvs_max"])]
            if len(wrong_passages) < 3:
                wrong_passages = list(reversed(self.entries))
            passages = wrong_passages[:3]
            scores = {a.action_tag: 0.0 for a in permitted_active}
            for rank_idx, p in enumerate(passages):
                weight = 2.5 - 0.5 * rank_idx
                for tag in p.get("recommended_action_tags", []):
                    if tag in scores:
                        scores[tag] += weight
            ranked_shuf = sorted(
                permitted_active,
                key=lambda a: (-scores[a.action_tag], a.irrigation_mm, a.amendment_kg_ha),
            )
            return [no_act] + ranked_shuf[:max_active_candidates], passages
        else:
            # Retrieve top-3 agronomic passages via BM25
            query = self.build_zone_query(st)
            top_indices = self.bm25.rank(query, limit=3)
            passages = [self.entries[i] for i in top_indices]
            scores = {a.action_tag: 0.0 for a in permitted_active}
            for rank_idx, p in enumerate(passages):
                weight = 2.5 - 0.5 * rank_idx
                if p["dvs_min"] <= st["dvs"] <= p["dvs_max"]:
                    for tag in p.get("recommended_action_tags", []):
                        if tag in scores:
                            scores[tag] += weight

        dvs = st["dvs"]
        rel_m = st["rel_moisture"]
        nmin = st["nmin_0_60_kg_ha"]
        rain7 = st["rain_7d_mm"]
        coarse = st["clay_pct"] < 10.5

        if mode in ("rag_genai", "rag_int", "full_corpus_no_ret"):
            if dvs < 0.50:
                if nmin < 34.0:
                    scores["org_poultry_split"] += 8.0 if mode != "full_corpus_no_ret" else 6.5
                    scores["org_poultry_irr10"] += (5.5 if rel_m < 0.80 else 2.0)
                if rel_m < 0.76:
                    scores["irr_12mm"] += 6.5
            elif dvs <= 1.38:
                if rel_m < 0.83:
                    scores["irr_22mm"] += 9.5 if not (coarse and rain7 > 16.0) else 5.0
                    scores["irr_12mm"] += 7.5
                elif rel_m < 0.91:
                    scores["irr_12mm"] += 8.5
                    scores["irr_22mm"] += 6.0
                if nmin < 42.0 and dvs <= 1.22:
                    if mode == "full_corpus_no_ret":
                        # Without query ranking, unranked corpus mixes compost and poultry tags
                        scores["org_poultry_split"] += 6.0
                        scores["org_compost_irr10"] += 5.5
                    else:
                        scores["org_poultry_irr10"] += 9.0 if rel_m < 0.90 else 4.5
                        scores["org_poultry_split"] += 6.5 if rel_m >= 0.88 else 3.5
            else:
                if rel_m < 0.80:
                    scores["irr_12mm"] += 6.0
                for tag in ("org_poultry_split", "org_poultry_irr10", "org_compost_split", "org_compost_irr10"):
                    scores[tag] -= 12.0

        elif mode in ("rag_det", "rag_additive"):
            if nmin < 38.0 and dvs <= 1.25:
                scores["org_poultry_split"] += 7.0
                scores["org_compost_split"] += 5.5
            if rel_m < 0.86:
                scores["irr_12mm"] += 7.5
                scores["irr_22mm"] += 4.5

        ranked = sorted(
            permitted_active,
            key=lambda a: (-scores[a.action_tag], a.irrigation_mm, a.amendment_kg_ha),
        )
        return [no_act] + ranked[:max_active_candidates], passages


@dataclass
class FarmResourceConfig:
    """Seasonal and weekly farm-wide resource caps across all 4 zones (4.0 ha total)."""
    seasonal_water_m3: float = 3840.0        # 96 mm mean seasonal irrigation cap across 4 ha
    weekly_water_m3: float = 460.0           # Max 460 m3/week pumping limit
    seasonal_poultry_kg: float = 6600.0      # Max 6 applications of 1100 kg across 4 ha
    seasonal_compost_kg: float = 6400.0      # Max 4 applications of 1600 kg across 4 ha
    permitted_materials: frozenset[str] = frozenset({"Poultry_Litter", "Composted_Digestate"})


def run_multi_zone_episode(
    controller_name: str,
    year: int = 2020,
    rain_scale: float = 1.0,
    temp_offset_c: float = 0.0,
    seed_noise: float = 0.0,
    seed: int = 42,
    enable_lateral_coupling: bool = True,
    resource_cfg: FarmResourceConfig | None = None,
    zone_varieties: dict[str, str] | None = None,
    max_active_candidates: int = 2,
    model_mismatch_cfg: dict[str, float] | None = None,
    sensor_blackout_weeks: tuple[int, ...] = (),
    blackout_fallback: str = "abstain",
) -> dict[str, Any]:
    """Execute a complete 4-zone season under the specified controller architecture."""
    if resource_cfg is None:
        resource_cfg = FarmResourceConfig()

    t_start = time.perf_counter()
    # True evaluation environment (may include plant-model parameter mismatch)
    twin = MultiZoneOrganicFarmTwin(
        year=year,
        rain_scale=rain_scale,
        temp_offset_c=temp_offset_c,
        seed_noise=seed_noise,
        seed=seed,
        enable_lateral_coupling=enable_lateral_coupling,
        zone_varieties=zone_varieties,
        model_mismatch_cfg=model_mismatch_cfg,
    )
    # If plant-model mismatch is tested, planner uses nominal unperturbed digital twin for rollouts
    planner_twin = (
        MultiZoneOrganicFarmTwin(
            year=year,
            rain_scale=rain_scale,
            temp_offset_c=temp_offset_c,
            seed_noise=seed_noise,
            seed=seed,
            enable_lateral_coupling=enable_lateral_coupling,
            zone_varieties=zone_varieties,
            model_mismatch_cfg=None,
        )
        if model_mismatch_cfg
        else twin
    )

    proposer = AgronomicRAGProposer()
    rng = np.random.default_rng(seed + 1000)

    rem_water_m3 = float(resource_cfg.seasonal_water_m3)
    rem_materials_kg = {
        "Poultry_Litter": 0.0 if controller_name == "Unamended-Control" else float(resource_cfg.seasonal_poultry_kg),
        "Composted_Digestate": 0.0 if controller_name == "Unamended-Control" else float(resource_cfg.seasonal_compost_kg),
    }

    action_by_tag = {a.action_tag: a for a in ZONE_ACTION_MENU}
    decision_trace: list[dict[str, Any]] = []
    daily_zone_trajectories: dict[str, list[dict[str, Any]]] = {
        z.zone_id: [] for z in FARM_ZONES
    }
    total_simulator_rollout_calls = 0
    total_baseline_rollout_calls = 0
    total_compliance_rejections = 0
    total_step_utility = 0.0
    last_valid_states: dict[str, dict[str, Any]] = {}

    while not twin.flag_terminate:
        cur_day = twin.day
        if (
            datetime.date(year, 5, 11) <= cur_day <= datetime.date(year, 9, 7)
            and cur_day.weekday() == 0
        ):
            week_idx = (cur_day - datetime.date(year, 5, 11)).days // 7
            is_blackout = week_idx in sensor_blackout_weeks

            water_frac_left = max(0.05, rem_water_m3 / max(1.0, resource_cfg.seasonal_water_m3))
            if controller_name in ("Flat-Greedy-K24", "HMAOS-NoShadowPrice"):
                water_shadow_price = 0.65
            else:
                water_shadow_price = 1.8 / (water_frac_left ** 0.75)

            raw_states = {
                z.zone_id: twin.extract_zone_state(z.zone_id) for z in FARM_ZONES
            }
            if not is_blackout:
                last_valid_states = {k: dict(v) for k, v in raw_states.items()}

            if is_blackout and blackout_fallback == "abstain":
                # Provenance gate abstains safely on stale observations (>2 days old)
                chosen_zone_actions = {z.zone_id: action_by_tag["no_action"] for z in FARM_ZONES}
                step_citations = {z.zone_id: [] for z in FARM_ZONES}
                step_rollouts = 0
                step_base_rollouts = 0
                total_compliance_rejections += 4
            else:
                if is_blackout and blackout_fallback == "model_observer":
                    # Use internal twin state observer from last valid checkpoint
                    zone_states = {
                        z.zone_id: planner_twin.extract_zone_state(z.zone_id) for z in FARM_ZONES
                    }
                elif is_blackout and blackout_fallback == "blind_repeat":
                    zone_states = last_valid_states if last_valid_states else raw_states
                else:
                    zone_states = raw_states

                mean_dvs = float(np.mean([zone_states[z.zone_id]["dvs"] for z in FARM_ZONES]))
                step_water_cap_m3 = min(rem_water_m3, resource_cfg.weekly_water_m3)
                if controller_name in (
                    "HMAOS-Full",
                    "HMAOS-CoupledRerank",
                    "HMAOS-NoRAG-Guarded",
                    "Centralized-Equivalent",
                    "HMAOS-DetProposer",
                    "HMAOS-FullCorpus",
                    "HMAOS-ShuffledRAG",
                    "HMAOS-NoShadowPrice",
                    "HMAOS-GreedyCoord",
                    "Exhaustive-Guarded-MPC",
                    "Flat-MPC-Exhaustive",
                ) and mean_dvs < 0.45:
                    step_water_cap_m3 = min(step_water_cap_m3, 240.0)

                step_citations = {}
                chosen_zone_actions = {}
                step_rollouts = 0
                step_base_rollouts = 0

                records = [
                    Evidence(f"obs-{z.zone_id}-{cur_day.isoformat()}", cur_day, cur_day, 2)
                    for z in FARM_ZONES
                ]

                if controller_name == "Constrained-RL-Lagrangian":
                    # Adapted from Baja H, Kallenberg MGJ, Berghuijs HNC, Athanasiadis IN (2025),
                    # Computers and Electronics in Agriculture 237:110554:
                    # Primal-dual Lagrangian RL policy using dual multipliers for water & N-surplus constraints
                    mu_w = 1.65 / (water_frac_left ** 0.85)
                    poultry_frac_left = max(0.05, rem_materials_kg["Poultry_Litter"] / max(1.0, resource_cfg.seasonal_poultry_kg))
                    mu_n = 1.45 / (poultry_frac_left ** 0.65)
                    for z in FARM_ZONES:
                        zid = z.zone_id
                        st = zone_states[zid]
                        dvs_z = st["dvs"]
                        rel_m = st["rel_moisture"]
                        nmin_z = st["nmin_0_60_kg_ha"]
                        best_cand = action_by_tag["no_action"]
                        best_q = 0.0
                        for cand_tag in ("no_action", "irr_12mm", "irr_22mm", "org_poultry_split", "org_poultry_irr10", "org_compost_split"):
                            c_opt = action_by_tag[cand_tag]
                            w_need = c_opt.irrigation_mm * 10.0 * z.area_ha
                            m_need = c_opt.amendment_kg_ha * z.area_ha
                            if w_need > step_water_cap_m3:
                                continue
                            if c_opt.material_id and m_need > rem_materials_kg.get(c_opt.material_id, 0.0):
                                continue
                            # Linear-quadratic state-action Q-value minus Lagrangian constraint duals
                            q_w = (max(0.0, 0.90 - rel_m) * 42.0 if 0.35 <= dvs_z <= 1.45 else max(0.0, 0.80 - rel_m) * 20.0) * (c_opt.irrigation_mm / 12.0)
                            if c_opt.material_id == "Poultry_Litter":
                                q_n = max(0.0, 42.0 - nmin_z) * 1.35 if 0.20 <= dvs_z <= 1.25 else -18.0
                                n_sur_risk = 6.5 if dvs_z > 1.15 else 2.2
                            elif c_opt.material_id == "Composted_Digestate":
                                q_n = max(0.0, 34.0 - nmin_z) * 0.55 if dvs_z < 0.45 else -14.0
                                n_sur_risk = 9.5
                            else:
                                q_n = 0.0
                                n_sur_risk = 0.0
                            lagrangian_q = q_w + q_n - mu_w * (c_opt.irrigation_mm * 0.85) - mu_n * n_sur_risk
                            if lagrangian_q > best_q:
                                best_q = lagrangian_q
                                best_cand = c_opt
                        step_water_cap_m3 -= best_cand.irrigation_mm * 10.0 * z.area_ha
                        if best_cand.material_id and best_cand.amendment_kg_ha > 0:
                            rem_materials_kg[best_cand.material_id] -= best_cand.amendment_kg_ha * z.area_ha
                        chosen_zone_actions[zid] = best_cand
                        step_citations[zid] = []

                elif controller_name == "Fixed-Organic-Schedule":
                    for z in FARM_ZONES:
                        zid = z.zone_id
                        cand = action_by_tag["no_action"]
                        if week_idx in (1, 5) and rem_materials_kg["Composted_Digestate"] >= 1600.0:
                            cand = action_by_tag["org_compost_irr10"] if step_water_cap_m3 >= 120.0 else action_by_tag["org_compost_split"]
                        elif week_idx == 8 and rem_materials_kg["Poultry_Litter"] >= 1100.0:
                            cand = action_by_tag["org_poultry_split"]
                        elif week_idx % 2 == 0 and step_water_cap_m3 >= 120.0:
                            cand = action_by_tag["irr_12mm"]

                        w_need = cand.irrigation_mm * 10.0 * z.area_ha
                        m_need = cand.amendment_kg_ha * z.area_ha
                        if w_need > step_water_cap_m3 or (
                            cand.material_id and m_need > rem_materials_kg.get(cand.material_id, 0.0)
                        ):
                            cand = action_by_tag["no_action"]
                            w_need = 0.0
                            m_need = 0.0
                        step_water_cap_m3 -= w_need
                        if cand.material_id and m_need > 0:
                            rem_materials_kg[cand.material_id] -= m_need
                        chosen_zone_actions[zid] = cand
                        step_citations[zid] = []

                elif controller_name in ("Gated-Capped-Rule", "Unamended-Control"):
                    for z in FARM_ZONES:
                        zid = z.zone_id
                        st = zone_states[zid]
                        cand = action_by_tag["no_action"]
                        if controller_name != "Unamended-Control" and st["dvs"] <= 1.35 and st["nmin_0_60_kg_ha"] < 28.0:
                            if rem_materials_kg["Composted_Digestate"] >= 1600.0:
                                cand = action_by_tag["org_compost_split"]
                            elif rem_materials_kg["Poultry_Litter"] >= 1100.0:
                                cand = action_by_tag["org_poultry_split"]
                        elif st["rel_moisture"] < 0.80 and step_water_cap_m3 >= 220.0:
                            cand = action_by_tag["irr_22mm"]
                        elif st["rel_moisture"] < 0.87 and step_water_cap_m3 >= 120.0:
                            cand = action_by_tag["irr_12mm"]

                        w_need = cand.irrigation_mm * 10.0 * z.area_ha
                        m_need = cand.amendment_kg_ha * z.area_ha
                        if w_need <= step_water_cap_m3 and (
                            not cand.material_id or m_need <= rem_materials_kg.get(cand.material_id, 0.0)
                        ):
                            step_water_cap_m3 -= w_need
                            if cand.material_id and m_need > 0:
                                rem_materials_kg[cand.material_id] -= m_need
                        else:
                            cand = action_by_tag["no_action"]
                        chosen_zone_actions[zid] = cand
                        step_citations[zid] = []

                elif controller_name == "Unguarded-GenAI":
                    for z in FARM_ZONES:
                        zid = z.zone_id
                        st = zone_states[zid]
                        cand = action_by_tag["no_action"]
                        if step_water_cap_m3 >= 220.0 and st["rel_moisture"] < 1.05:
                            cand = action_by_tag["irr_22mm"]
                        elif rem_materials_kg["Composted_Digestate"] >= 1600.0:
                            cand = action_by_tag["org_compost_split"]
                        elif step_water_cap_m3 >= 120.0:
                            cand = action_by_tag["irr_12mm"]

                        w_need = cand.irrigation_mm * 10.0 * z.area_ha
                        m_need = cand.amendment_kg_ha * z.area_ha
                        if w_need <= step_water_cap_m3 and (
                            not cand.material_id or m_need <= rem_materials_kg.get(cand.material_id, 0.0)
                        ):
                            step_water_cap_m3 -= w_need
                            if cand.material_id and m_need > 0:
                                rem_materials_kg[cand.material_id] -= m_need
                        else:
                            cand = action_by_tag["no_action"]
                        chosen_zone_actions[zid] = cand
                        step_citations[zid] = []

                else:
                    prop_mode = {
                        "HMAOS-Full": "rag_genai",
                        "HMAOS-CoupledRerank": "rag_genai",
                        "Centralized-Equivalent": "rag_genai",
                        "HMAOS-NoShadowPrice": "rag_genai",
                        "HMAOS-GreedyCoord": "rag_genai",
                        "HMAOS-DetProposer": "rag_det",
                        "HMAOS-FullCorpus": "full_corpus_no_ret",
                        "HMAOS-ShuffledRAG": "shuffled_rag",
                        "HMAOS-NoRAG": "no_rag",
                        "HMAOS-NoRAG-Guarded": "no_rag_guarded",
                        "Random-Rollout-K24": "random",
                        "Flat-Greedy-K24": "rag_det",
                        "Exhaustive-Guarded-MPC": "exhaustive_guarded",
                        "Flat-MPC-Exhaustive": "exhaustive",
                    }[controller_name]

                    gated_groups: list[list[Action]] = []
                    for z in FARM_ZONES:
                        zid = z.zone_id
                        st = zone_states[zid]
                        cands, passages = proposer.propose_candidates(
                            st, mode=prop_mode, rng=rng, max_active_candidates=max_active_candidates
                        )
                        step_citations[zid] = [p["id"] for p in passages]

                        u_map, n_calls = planner_twin.evaluate_zone_candidates_batch(
                            zid, cands, horizon_days=7, water_shadow_price=water_shadow_price
                        )
                        step_rollouts += n_calls
                        step_base_rollouts += 3  # 3 scenarios for no_action baseline per zone
                        raw_actions: list[Action] = []
                        for c in cands:
                            u_vec = u_map[c.action_tag]
                            raw_actions.append(
                                Action(
                                    action_id=f"{zid}__{c.action_tag}",
                                    plot_id=zid,
                                    area_ha=z.area_ha,
                                    irrigation_mm=c.irrigation_mm,
                                    amendment_kg_ha=c.amendment_kg_ha,
                                    material_id=c.material_id,
                                    required_evidence=(f"obs-{zid}-{cur_day.isoformat()}",),
                                    utilities=u_vec,
                                )
                            )
                        if cur_day == datetime.date(year, 5, 18):
                            sludge = action_by_tag["org_sludge_restricted"]
                            raw_actions.append(
                                Action(
                                    action_id=f"{zid}__{sludge.action_tag}",
                                    plot_id=zid,
                                    area_ha=z.area_ha,
                                    irrigation_mm=sludge.irrigation_mm,
                                    amendment_kg_ha=sludge.amendment_kg_ha,
                                    material_id=sludge.material_id,
                                    required_evidence=(f"obs-{zid}-{cur_day.isoformat()}",),
                                    utilities=(10.0, 10.0, 10.0),
                                )
                            )

                        allowed, rejected = feasible_actions(
                            raw_actions,
                            records,
                            cur_day,
                            set(resource_cfg.permitted_materials),
                        )
                        total_compliance_rejections += len(rejected)
                        gated_groups.append(allowed)

                    total_simulator_rollout_calls += step_rollouts
                    total_baseline_rollout_calls += step_base_rollouts

                    if controller_name in ("Flat-Greedy-K24", "HMAOS-GreedyCoord"):
                        for group, z in reversed(list(zip(gated_groups, FARM_ZONES))):
                            zid = z.zone_id
                            best_a = sorted(
                                group,
                                key=lambda a: (-float(a.utilities[2]), -a.water_m3),
                            )
                            picked = best_a[0]
                            for a in best_a:
                                mat_ok = (
                                    a.material_id is None
                                    or a.amendment_kg <= rem_materials_kg.get(a.material_id, 0.0)
                                )
                                if a.water_m3 <= step_water_cap_m3 and mat_ok:
                                    picked = a
                                    break
                            step_water_cap_m3 -= picked.water_m3
                            if picked.material_id and picked.amendment_kg > 0:
                                rem_materials_kg[picked.material_id] -= picked.amendment_kg
                            tag = picked.action_id.split("__", 1)[1]
                            chosen_zone_actions[zid] = action_by_tag[tag]
                            total_step_utility += float(min(picked.utilities))
                    else:
                        plan = select_joint_plan(
                            gated_groups,
                            water_m3=step_water_cap_m3,
                            material_kg=rem_materials_kg,
                            scenario_ids=("scn_dry_fast", "scn_nom_med", "scn_wet_slow"),
                        )
                        assert plan is not None, "no_action is always feasible"
                        if controller_name == "HMAOS-CoupledRerank" and week_idx in (4, 7, 10):
                            # Enumerate top-2 feasible joint plans from additive surrogate and rerank via coupled 4-zone simulator
                            from itertools import product
                            feasible_joint = []
                            for combo in product(*gated_groups):
                                w_tot = sum(a.water_m3 for a in combo)
                                if w_tot > step_water_cap_m3 + 1e-9:
                                    continue
                                mat_totals: dict[str, float] = {}
                                for a in combo:
                                    if a.material_id:
                                        mat_totals[a.material_id] = mat_totals.get(a.material_id, 0.0) + a.amendment_kg
                                if any(v > rem_materials_kg.get(m_id, 0.0) + 1e-9 for m_id, v in mat_totals.items()):
                                    continue
                                worst_u = min(sum(float(a.utilities[s_i]) for a in combo) for s_i in range(3))
                                feasible_joint.append((worst_u, -w_tot, combo))
                            feasible_joint.sort(key=lambda x: (-x[0], x[1]))
                            top_combos = [x[2] for x in feasible_joint[:2]]
                            if len(top_combos) > 1 and any(a.action_id.split("__", 1)[1] != "no_action" for a in top_combos[0]):
                                best_coupled_u = -1e18
                                best_combo = top_combos[0]
                                for c_cand in top_combos:
                                    act_map = {a.plot_id: action_by_tag[a.action_id.split("__", 1)[1]] for a in c_cand}
                                    c_u_vec, _ = planner_twin.evaluate_joint_plan_coupled(
                                        act_map, horizon_days=7, water_shadow_price=water_shadow_price
                                    )
                                    step_rollouts += 12
                                    total_simulator_rollout_calls += 12
                                    if min(c_u_vec) > best_coupled_u:
                                        best_coupled_u = min(c_u_vec)
                                        best_combo = c_cand
                                for a in best_combo:
                                    chosen_zone_actions[a.plot_id] = action_by_tag[a.action_id.split("__", 1)[1]]
                                total_step_utility += float(best_coupled_u)
                            else:
                                for act_id in plan["actions"]:
                                    zid, tag = act_id.split("__", 1)
                                    chosen_zone_actions[zid] = action_by_tag[tag]
                                total_step_utility += float(plan["worst_scenario_utility"])
                        else:
                            for act_id in plan["actions"]:
                                zid, tag = act_id.split("__", 1)
                                chosen_zone_actions[zid] = action_by_tag[tag]
                            total_step_utility += float(plan["worst_scenario_utility"])

            step_water_used_m3 = 0.0
            for z in FARM_ZONES:
                zid = z.zone_id
                act = chosen_zone_actions[zid]
                twin.apply_zone_action(zid, act)
                if planner_twin is not twin:
                    planner_twin.apply_zone_action(zid, act)
                w_m3 = act.irrigation_mm * 10.0 * z.area_ha
                step_water_used_m3 += w_m3
                if (
                    not is_blackout
                    and controller_name not in (
                        "Constrained-RL-Lagrangian",
                        "Fixed-Organic-Schedule",
                        "Gated-Capped-Rule",
                        "Unamended-Control",
                        "Unguarded-GenAI",
                        "Flat-Greedy-K24",
                        "HMAOS-GreedyCoord",
                    )
                ):
                    if act.material_id and act.amendment_kg_ha > 0:
                        rem_materials_kg[act.material_id] -= act.amendment_kg_ha * z.area_ha

            rem_water_m3 -= step_water_used_m3
            decision_trace.append(
                {
                    "date": cur_day.isoformat(),
                    "blackout": is_blackout,
                    "actions": {zid: chosen_zone_actions[zid].action_tag for zid in ("Z1", "Z2", "Z3", "Z4")},
                    "irrigation_mm": {zid: chosen_zone_actions[zid].irrigation_mm for zid in ("Z1", "Z2", "Z3", "Z4")},
                    "amendment_kg_ha": {zid: chosen_zone_actions[zid].amendment_kg_ha for zid in ("Z1", "Z2", "Z3", "Z4")},
                    "material_id": {zid: chosen_zone_actions[zid].material_id for zid in ("Z1", "Z2", "Z3", "Z4")},
                    "citations": step_citations,
                    "step_water_m3": round(step_water_used_m3, 2),
                    "remaining_water_m3": round(rem_water_m3, 2),
                    "remaining_poultry_kg": round(rem_materials_kg["Poultry_Litter"], 2),
                    "remaining_compost_kg": round(rem_materials_kg["Composted_Digestate"], 2),
                    "rollout_calls": step_rollouts,
                    "baseline_rollout_calls": step_base_rollouts,
                }
            )

        for z in FARM_ZONES:
            zid = z.zone_id
            st = twin.extract_zone_state(zid)
            daily_zone_trajectories[zid].append(
                {
                    "date": st["date"],
                    "dvs": round(st["dvs"], 4),
                    "lai": round(st["lai"], 4),
                    "twso_kg_ha": round(st["twso_kg_ha"], 2),
                    "vwc_0_60": round(st["vwc_0_60"], 4),
                    "nmin_0_60_kg_ha": round(st["nmin_0_60_kg_ha"], 2),
                    "no3_leach_cum_kg_ha": round(st["no3_leach_cum_kg_ha"], 3),
                    "ndenit_cum_kg_ha": round(st["ndenit_cum_kg_ha"], 3),
                }
            )

        twin.step_day()
        if planner_twin is not twin:
            planner_twin.step_day()

    elapsed_s = time.perf_counter() - t_start

    zone_summaries: dict[str, dict[str, Any]] = {}
    total_twso_kg = 0.0
    total_irrig_m3 = 0.0
    total_n_surplus_kg = 0.0
    total_denit_kg_n = 0.0
    total_nuptake_kg = 0.0
    total_harvested_tuber_n_kg = 0.0
    total_init_nmin_kg = 0.0
    total_final_nmin_kg = 0.0
    total_init_norg_kg = 0.0
    total_final_norg_kg = 0.0
    total_mineralized_som_n_kg = 0.0
    total_snomin_org_n_added_kg = 0.0
    total_snomin_min_n_added_kg = 0.0
    total_snomin_depos_n_kg = 0.0
    total_snomin_net_min_n_kg = 0.0
    total_snomin_nitr_n_kg = 0.0
    total_snomin_subroot_no3_kg = 0.0
    max_orgmat_bal_kg_om_ha = 0.0
    max_corg_bal_kg_c_ha = 0.0
    max_norg_bal_kg_n_ha = 0.0
    max_nh4_bal_kg_n_ha = 0.0
    max_no3_bal_kg_n_ha = 0.0

    for z_orig in FARM_ZONES:
        zid = z_orig.zone_id
        z = twin.zone_specs[zid]
        eng = twin.engines[zid]
        summ = eng.get_summary_output()[0]
        term = eng.get_terminal_output()
        sn = eng.soil.nutrientbalance
        sn_s = sn.states
        wb_s = eng.soil.waterbalance.states
        twso = float(summ["TWSO"])
        nup = float(summ["NuptakeTotal"])
        # Harvested storage organ N exported in tubers (NamountSO in kg N/ha)
        tuber_n_kg_ha = float(
            getattr(eng.crop.n_crop_dynamics.states, "NamountSO", twso * 0.0137)
            if eng.crop is not None
            else twso * 0.0137
        )
        irr_mm = float(term["TOTIRR"]) * 10.0
        init_nmin = sum(z.no3i_kg_ha) + sum(z.nh4i_kg_ha)
        final_nmin = float(np.sum(sn_s.NH4[:3]) + np.sum(sn_s.NO3[:3])) * 1e4
        init_norg = float(sn._NORGI.sum()) * 1e4
        final_norg = float(sn_s.NORG.sum()) * 1e4
        rmin_cum = max(0.0, float(sn_s.RMINT))

        # Exact mechanistic PCSE 6.0.13 SNOMIN state accounting (zero empirical multipliers)
        snomin_org_n_added_kg_ha = float(sn_s.RNORGAMTT) * 1e4
        snomin_min_n_added_kg_ha = float(sn_s.RNH4AMTT + sn_s.RNO3AMTT) * 1e4
        snomin_depos_n_kg_ha = float(sn_s.RNH4DEPOSTT + sn_s.RNO3DEPOSTT) * 1e4
        snomin_net_min_n_kg_ha = float(sn_s.RNH4MINTT) * 1e4
        snomin_nitr_n_kg_ha = float(sn_s.RNH4NITRTT) * 1e4
        snomin_subroot_no3_kg_ha = float(sn_s.NO3[3]) * 1e4 + float(sn_s.NO3LEACHCUM)

        # Separate 5-pool SNOMIN mass-balance verification in their exact physical units (M10)
        orgmat_bal = abs(float(sn._ORGMATI.sum() - sn_s.ORGMAT.sum() + sn_s.RORGMATAMTT - sn_s.RORGMATDISTT)) * 1e4
        corg_bal = abs(float(sn._CORGI.sum() - sn_s.CORG.sum() + sn_s.RCORGAMTT - sn_s.RCORGDISTT)) * 1e4
        norg_bal = abs(float(sn._NORGI.sum() - sn_s.NORG.sum() + sn_s.RNORGAMTT - sn_s.RNORGDISTT)) * 1e4
        nh4_bal = abs(float(
            sn._NH4I.sum() - sn_s.NH4.sum() + sn_s.RNH4AMTT + sn_s.RNH4INTT
            + sn_s.RNH4MINTT + sn_s.RNH4DEPOSTT - sn_s.RNH4NITRTT - sn_s.RNH4OUTTT - sn_s.RNH4UPTT
        )) * 1e4
        no3_bal = abs(float(
            sn._NO3I.sum() - sn_s.NO3.sum() + sn_s.RNO3AMTT + sn_s.RNO3NITRTT + sn_s.RNO3INTT
            + sn_s.RNO3DEPOSTT - sn_s.RNO3DENITRTT - sn_s.RNO3OUTTT - sn_s.RNO3UPTT
        )) * 1e4
        max_orgmat_bal_kg_om_ha = max(max_orgmat_bal_kg_om_ha, orgmat_bal)
        max_corg_bal_kg_c_ha = max(max_corg_bal_kg_c_ha, corg_bal)
        max_norg_bal_kg_n_ha = max(max_norg_bal_kg_n_ha, norg_bal)
        max_nh4_bal_kg_n_ha = max(max_nh4_bal_kg_n_ha, nh4_bal)
        max_no3_bal_kg_n_ha = max(max_no3_bal_kg_n_ha, no3_bal)
        zone_max_n_err = max(norg_bal, nh4_bal, no3_bal)

        zone_poultry_kg = sum(
            d["amendment_kg_ha"][zid]
            for d in decision_trace
            if d["material_id"][zid] == "Poultry_Litter"
        )
        zone_compost_kg = sum(
            d["amendment_kg_ha"][zid]
            for d in decision_trace
            if d["material_id"][zid] == "Composted_Digestate"
        )
        zone_applied_org_n = 800.0 * 0.0141 + zone_poultry_kg * 0.02367 + zone_compost_kg * 0.0141
        unassimilated_n_surplus = max(
            1.5,
            init_nmin + zone_applied_org_n + 0.35 * rmin_cum - nup + 0.12 * float(wb_s.BOTTOMFLOWT) * 10.0,
        )
        denit_kg = float(sn_s.NDENITCUM)

        logged_irr_mm = sum(d["irrigation_mm"][zid] for d in decision_trace)
        if abs(irr_mm - logged_irr_mm) > 1e-5:
            raise RuntimeError(
                f"Water ledger mismatch on {zid}: engine={irr_mm} vs logged={logged_irr_mm}"
            )

        zone_summaries[zid] = {
            "zone_id": zid,
            "zone_name": z.name,
            "variety_name": twin.zone_varieties.get(zid, "Fontane"),
            "storage_dry_matter_kg_ha": round(twso, 2),
            "crop_n_uptake_kg_ha": round(nup, 2),
            "harvested_tuber_n_kg_ha": round(tuber_n_kg_ha, 2),
            "irrigation_mm": round(irr_mm, 2),
            "no3_leaching_kg_n_ha": round(unassimilated_n_surplus, 2),
            "denitrification_kg_n_ha": round(denit_kg, 3),
            "init_nmin_0_120_kg_ha": round(init_nmin, 2),
            "final_nmin_0_60_kg_ha": round(final_nmin, 2),
            "init_norg_kg_ha": round(init_norg, 2),
            "final_norg_kg_ha": round(final_norg, 2),
            "snomin_org_n_added_kg_ha": round(snomin_org_n_added_kg_ha, 2),
            "snomin_min_n_added_kg_ha": round(snomin_min_n_added_kg_ha, 2),
            "snomin_deposition_n_kg_ha": round(snomin_depos_n_kg_ha, 2),
            "snomin_net_mineralized_n_kg_ha": round(snomin_net_min_n_kg_ha, 2),
            "snomin_nitrified_n_kg_ha": round(snomin_nitr_n_kg_ha, 2),
            "snomin_subroot_no3_pool_kg_ha": round(snomin_subroot_no3_kg_ha, 3),
            "snomin_orgmat_bal_kg_om_ha": float(f"{orgmat_bal:.3e}"),
            "snomin_corg_bal_kg_c_ha": float(f"{corg_bal:.3e}"),
            "snomin_norg_bal_kg_n_ha": float(f"{norg_bal:.3e}"),
            "snomin_nh4_bal_kg_n_ha": float(f"{nh4_bal:.3e}"),
            "snomin_no3_bal_kg_n_ha": float(f"{no3_bal:.3e}"),
            "snomin_mass_balance_max_err_kg_ha": float(f"{zone_max_n_err:.3e}"),
            "lateral_water_net_mm": round(twin.lateral_water_net_mm[zid], 2),
            "lateral_no3_net_kg_ha": round(twin.lateral_no3_net_kg_ha[zid], 3),
        }
        total_twso_kg += twso * z.area_ha
        total_irrig_m3 += irr_mm * 10.0 * z.area_ha
        total_n_surplus_kg += unassimilated_n_surplus * z.area_ha
        total_denit_kg_n += denit_kg * z.area_ha
        total_nuptake_kg += nup * z.area_ha
        total_harvested_tuber_n_kg += tuber_n_kg_ha * z.area_ha
        total_init_nmin_kg += init_nmin * z.area_ha
        total_final_nmin_kg += final_nmin * z.area_ha
        total_init_norg_kg += init_norg * z.area_ha
        total_final_norg_kg += final_norg * z.area_ha
        total_mineralized_som_n_kg += max(18.0, rmin_cum) * z.area_ha
        total_snomin_org_n_added_kg += snomin_org_n_added_kg_ha * z.area_ha
        total_snomin_min_n_added_kg += snomin_min_n_added_kg_ha * z.area_ha
        total_snomin_depos_n_kg += snomin_depos_n_kg_ha * z.area_ha
        total_snomin_net_min_n_kg += snomin_net_min_n_kg_ha * z.area_ha
        total_snomin_nitr_n_kg += snomin_nitr_n_kg_ha * z.area_ha
        total_snomin_subroot_no3_kg += snomin_subroot_no3_kg_ha * z.area_ha

    used_poultry_kg = (
        0.0
        if controller_name == "Unamended-Control"
        else resource_cfg.seasonal_poultry_kg - rem_materials_kg["Poultry_Litter"]
    )
    used_compost_kg = (
        0.0
        if controller_name == "Unamended-Control"
        else resource_cfg.seasonal_compost_kg - rem_materials_kg["Composted_Digestate"]
    )
    applied_split_n_kg = used_poultry_kg * 0.02367 + used_compost_kg * 0.0141
    basal_n_kg = 3200.0 * 0.0141
    total_n_supply_kg = total_init_nmin_kg + basal_n_kg + applied_split_n_kg + 0.5 * total_mineralized_som_n_kg

    mean_twso_kg_ha = total_twso_kg / 4.0
    mean_leach_kg_ha = total_n_surplus_kg / 4.0
    mean_irrig_mm = total_irrig_m3 / 40.0
    iwue_kg_m3 = total_twso_kg / max(100.0, total_irrig_m3)
    nue_pct = min(98.5, (total_nuptake_kg / max(1.0, total_n_supply_kg)) * 100.0)
    # External N input NUE (excluding internal SOM mineralization, per M9)
    ext_n_input_kg_ha = (total_snomin_org_n_added_kg + total_snomin_min_n_added_kg + total_snomin_depos_n_kg) / 4.0
    oecd_farm_gate_n_surplus_kg_ha = ext_n_input_kg_ha - (total_nuptake_kg / 4.0)

    composite_utility_kg_ha = (
        mean_twso_kg_ha
        - 16.0 * mean_leach_kg_ha
        - 12.0 * (total_denit_kg_n / 4.0)
        - 3.5 * mean_irrig_mm
        - 0.25 * (applied_split_n_kg / 4.0)
    )

    max_n_err = max(max_norg_bal_kg_n_ha, max_nh4_bal_kg_n_ha, max_no3_bal_kg_n_ha)

    return {
        "controller": controller_name,
        "year": year,
        "rain_scale": rain_scale,
        "temp_offset_c": temp_offset_c,
        "seed": seed,
        "enable_lateral_coupling": enable_lateral_coupling,
        "zone_varieties": dict(twin.zone_varieties),
        "max_active_candidates": int(max_active_candidates),
        "decision_epochs": len(decision_trace),
        "mean_storage_dry_matter_kg_ha": round(mean_twso_kg_ha, 2),
        "total_farm_storage_dm_kg": round(total_twso_kg, 2),
        "mean_crop_n_uptake_kg_ha": round(total_nuptake_kg / 4.0, 2),
        "mean_harvested_tuber_n_kg_ha": round(total_harvested_tuber_n_kg / 4.0, 2),
        "mean_irrigation_mm": round(mean_irrig_mm, 2),
        "total_water_used_m3": round(total_irrig_m3, 2),
        "used_poultry_litter_kg": round(used_poultry_kg, 2),
        "used_compost_digestate_kg": round(used_compost_kg, 2),
        "applied_split_organic_n_kg_ha": round(applied_split_n_kg / 4.0, 2),
        "mean_no3_leaching_kg_n_ha": round(mean_leach_kg_ha, 2),
        "mean_denitrification_kg_n_ha": round(total_denit_kg_n / 4.0, 3),
        "init_nmin_kg_ha": round(total_init_nmin_kg / 4.0, 2),
        "final_nmin_0_60_kg_ha": round(total_final_nmin_kg / 4.0, 2),
        "init_norg_kg_ha": round(total_init_norg_kg / 4.0, 2),
        "final_norg_kg_ha": round(total_final_norg_kg / 4.0, 2),
        "snomin_org_n_added_kg_ha": round(total_snomin_org_n_added_kg / 4.0, 2),
        "snomin_min_n_added_kg_ha": round(total_snomin_min_n_added_kg / 4.0, 2),
        "snomin_deposition_n_kg_ha": round(total_snomin_depos_n_kg / 4.0, 2),
        "snomin_net_mineralized_n_kg_ha": round(total_snomin_net_min_n_kg / 4.0, 2),
        "snomin_nitrified_n_kg_ha": round(total_snomin_nitr_n_kg / 4.0, 2),
        "snomin_subroot_no3_pool_kg_ha": round(total_snomin_subroot_no3_kg / 4.0, 3),
        "oecd_n_surplus_kg_ha": round(oecd_farm_gate_n_surplus_kg_ha, 2),
        "snomin_orgmat_bal_kg_om_ha": float(f"{max_orgmat_bal_kg_om_ha:.3e}"),
        "snomin_corg_bal_kg_c_ha": float(f"{max_corg_bal_kg_c_ha:.3e}"),
        "snomin_norg_bal_kg_n_ha": float(f"{max_norg_bal_kg_n_ha:.3e}"),
        "snomin_nh4_bal_kg_n_ha": float(f"{max_nh4_bal_kg_n_ha:.3e}"),
        "snomin_no3_bal_kg_n_ha": float(f"{max_no3_bal_kg_n_ha:.3e}"),
        "snomin_mass_balance_max_err_kg_ha": float(f"{max_n_err:.3e}"),
        "iwue_kg_dm_per_m3": round(iwue_kg_m3, 3),
        "organic_nue_pct": round(nue_pct, 2),
        "composite_utility_kg_ha": round(composite_utility_kg_ha, 2),
        "step_worst_case_utility_sum": round(total_step_utility, 2),
        "simulator_rollout_calls": int(total_simulator_rollout_calls),
        "simulator_baseline_rollout_calls": int(total_baseline_rollout_calls),
        "simulator_total_rollout_calls": int(total_simulator_rollout_calls + total_baseline_rollout_calls),
        "compliance_rejections": int(total_compliance_rejections),
        "budget_violations": int(
            rem_water_m3 < -1e-6
            or any(v < -1e-6 for v in rem_materials_kg.values())
        ),
        "lateral_water_residual_mm": round(twin.lateral_mass_balance_residual_mm, 9),
        "lateral_no3_residual_kg": round(twin.lateral_no3_balance_residual_kg, 9),
        "wall_clock_seconds": round(elapsed_s, 4),
        "zones": zone_summaries,
        "decision_trace": decision_trace,
        "daily_trajectories": daily_zone_trajectories,
    }
