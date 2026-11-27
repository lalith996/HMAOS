"""Unit and integration tests for the Multi-Zone Farm & Crop Digital Twin and Agentic Controller."""
from __future__ import annotations

import datetime
import unittest

from hmaos.agentic_controller import (
    AGENT_ROSTER_18,
    AgronomicRAGProposer,
    FarmResourceConfig,
    run_multi_zone_episode,
)
from hmaos.farm_crop_twin import (
    FARM_ZONES,
    HETEROGENEOUS_CULTIVAR_PLAN,
    ZONE_ACTION_MENU,
    MultiZoneOrganicFarmTwin,
    load_empirical_amendment_catalog,
    restore_engine_checkpoint,
    save_engine_checkpoint,
)


class TestMultiZoneFarmCropTwin(unittest.TestCase):
    def test_empirical_amendment_catalog_from_soere_lab_data(self):
        catalog = load_empirical_amendment_catalog()
        self.assertIn("Poultry_Litter", catalog)
        self.assertIn("Composted_Digestate", catalog)
        self.assertIn("Sewage_Sludge", catalog)
        pl = catalog["Poultry_Litter"]
        dg = catalog["Composted_Digestate"]
        ss = catalog["Sewage_Sludge"]
        self.assertTrue(pl.certified_organic)
        self.assertTrue(dg.certified_organic)
        self.assertFalse(ss.certified_organic)
        self.assertEqual(pl.n_samples, 15)
        self.assertEqual(dg.n_samples, 9)
        self.assertEqual(ss.n_samples, 16)
        self.assertAlmostEqual(pl.cn_q50, 10.38, places=2)
        self.assertAlmostEqual(dg.cn_q50, 18.15, places=2)
        self.assertAlmostEqual(ss.cn_q50, 10.44, places=2)

    def test_bit_for_bit_checkpoint_and_restore(self):
        twin1 = MultiZoneOrganicFarmTwin(year=2020, rain_scale=0.80, seed=42)
        twin2 = MultiZoneOrganicFarmTwin(year=2020, rain_scale=0.80, seed=42)
        for _ in range(55):
            twin1.step_day()
            twin2.step_day()

        eng1 = twin1.engines["Z1"]
        ckpt = save_engine_checkpoint(eng1)
        act_irr = next(a for a in ZONE_ACTION_MENU if a.action_tag == "org_poultry_irr10")
        twin1.apply_zone_action("Z1", act_irr)
        for _ in range(14):
            eng1.run(1)
        restore_engine_checkpoint(eng1, ckpt)

        for _ in range(30):
            twin1.step_day()
            twin2.step_day()

        for z in ("Z1", "Z2", "Z3", "Z4"):
            st1 = twin1.extract_zone_state(z)
            st2 = twin2.extract_zone_state(z)
            self.assertAlmostEqual(st1["twso_kg_ha"], st2["twso_kg_ha"], places=9)
            self.assertAlmostEqual(st1["vwc_0_60"], st2["vwc_0_60"], places=9)
            self.assertAlmostEqual(st1["nmin_0_60_kg_ha"], st2["nmin_0_60_kg_ha"], places=9)

    def test_lateral_catena_mass_conservation_and_order_invariance(self):
        twin_fwd = MultiZoneOrganicFarmTwin(year=2020, rain_scale=1.1, enable_lateral_coupling=True, reverse_lateral_order=False)
        twin_rev = MultiZoneOrganicFarmTwin(year=2020, rain_scale=1.1, enable_lateral_coupling=True, reverse_lateral_order=True)
        for _ in range(70):
            twin_fwd.step_day()
            twin_rev.step_day()
        self.assertLess(twin_fwd.lateral_mass_balance_residual_mm, 1e-9)
        self.assertLess(twin_fwd.lateral_no3_balance_residual_kg, 1e-9)
        self.assertLessEqual(twin_fwd.lateral_water_net_mm["Z1"], 0.0)
        self.assertGreaterEqual(twin_fwd.lateral_water_net_mm["Z4"], 0.0)
        # Verify exact bit-for-bit order invariance (M2)
        for z in ("Z1", "Z2", "Z3", "Z4"):
            self.assertAlmostEqual(
                twin_fwd.lateral_water_net_mm[z],
                twin_rev.lateral_water_net_mm[z],
                places=12,
            )
            self.assertAlmostEqual(
                twin_fwd.extract_zone_state(z)["vwc_0_60"],
                twin_rev.extract_zone_state(z)["vwc_0_60"],
                places=12,
            )

    def test_unequal_zone_areas_mass_conservation(self):
        areas = {"Z1": 0.6, "Z2": 1.4, "Z3": 0.8, "Z4": 1.2}
        twin = MultiZoneOrganicFarmTwin(year=2020, rain_scale=1.2, zone_areas_ha=areas)
        for _ in range(65):
            twin.step_day()
        total_vol_m3 = sum(twin.lateral_water_net_mm[z] * 10.0 * areas[z] for z in areas)
        total_no3_kg = sum(twin.lateral_no3_net_kg_ha[z] * areas[z] for z in areas)
        self.assertAlmostEqual(total_vol_m3, 0.0, places=9)
        self.assertAlmostEqual(total_no3_kg, 0.0, places=9)

    def test_coupled_farm_rollout_checkpoint_invariance(self):
        twin = MultiZoneOrganicFarmTwin(year=2020, rain_scale=0.85, seed=42)
        for _ in range(50):
            twin.step_day()
        pre_states = {z: twin.extract_zone_state(z) for z in ("Z1", "Z2", "Z3", "Z4")}
        act_by_tag = {a.action_tag: a for a in ZONE_ACTION_MENU}
        joint_plan = {
            "Z1": act_by_tag["org_poultry_irr10"],
            "Z2": act_by_tag["irr_12mm"],
            "Z3": act_by_tag["org_poultry_split"],
            "Z4": act_by_tag["no_action"],
        }
        u_coupled, calls = twin.evaluate_joint_plan_coupled(joint_plan, horizon_days=7)
        self.assertEqual(len(u_coupled), 3)
        self.assertEqual(calls, 24)
        post_states = {z: twin.extract_zone_state(z) for z in ("Z1", "Z2", "Z3", "Z4")}
        for z in ("Z1", "Z2", "Z3", "Z4"):
            self.assertAlmostEqual(pre_states[z]["vwc_0_60"], post_states[z]["vwc_0_60"], places=12)
            self.assertAlmostEqual(pre_states[z]["nmin_0_60_kg_ha"], post_states[z]["nmin_0_60_kg_ha"], places=12)

    def test_agronomic_rag_proposer_and_agent_roster(self):
        self.assertEqual(len(AGENT_ROSTER_18), 18)
        proposer = AgronomicRAGProposer()
        sample_state = {
            "zone_id": "Z1",
            "dvs": 0.85,
            "rel_moisture": 0.78,
            "nmin_0_60_kg_ha": 28.0,
            "clay_pct": 8.1,
            "soil_ph_top": 5.15,
            "rain_7d_mm": 4.0,
        }
        cands, passages = proposer.propose_candidates(sample_state, mode="rag_genai", max_active_candidates=2)
        self.assertEqual(len(cands), 3)
        self.assertEqual(cands[0].action_tag, "no_action")
        self.assertEqual(len(passages), 3)
        tags = {c.action_tag for c in cands}
        self.assertTrue("irr_22mm" in tags or "org_poultry_irr10" in tags)

    def test_closed_loop_compliance_and_resource_ledgers(self):
        res = run_multi_zone_episode("HMAOS-Full", year=2020, rain_scale=0.75, temp_offset_c=0.5, seed=42)
        self.assertEqual(res["budget_violations"], 0)
        self.assertEqual(res["compliance_rejections"], 4)
        self.assertLess(res["lateral_water_residual_mm"], 1e-8)
        self.assertLess(res["lateral_no3_residual_kg"], 1e-8)
        self.assertGreater(res["mean_storage_dry_matter_kg_ha"], 9500.0)
        self.assertEqual(
            res["simulator_total_rollout_calls"],
            res["simulator_rollout_calls"] + res["simulator_baseline_rollout_calls"],
        )

    def test_five_pool_snomin_mass_balance_separate_units(self):
        res = run_multi_zone_episode("HMAOS-Full", year=2020, rain_scale=1.0, seed=42)
        self.assertLess(res["snomin_orgmat_bal_kg_om_ha"], 1e-4)
        self.assertLess(res["snomin_corg_bal_kg_c_ha"], 1e-4)
        self.assertLess(res["snomin_norg_bal_kg_n_ha"], 1e-4)
        self.assertLess(res["snomin_nh4_bal_kg_n_ha"], 1e-4)
        self.assertLess(res["snomin_no3_bal_kg_n_ha"], 1e-4)

    def test_centralized_equivalence_to_hierarchical_hmaos(self):
        res_h = run_multi_zone_episode("HMAOS-Full", year=2020, rain_scale=1.0, seed=42)
        res_c = run_multi_zone_episode("Centralized-Equivalent", year=2020, rain_scale=1.0, seed=42)
        self.assertAlmostEqual(res_h["mean_storage_dry_matter_kg_ha"], res_c["mean_storage_dry_matter_kg_ha"], places=9)
        self.assertAlmostEqual(res_h["composite_utility_kg_ha"], res_c["composite_utility_kg_ha"], places=9)

    def test_heterogeneous_multicultivar_farm_twin(self):
        res_h = run_multi_zone_episode(
            "HMAOS-Full",
            year=2020,
            rain_scale=0.75,
            temp_offset_c=0.5,
            seed=42,
            zone_varieties=HETEROGENEOUS_CULTIVAR_PLAN,
        )
        res_r = run_multi_zone_episode(
            "Gated-Capped-Rule",
            year=2020,
            rain_scale=0.75,
            temp_offset_c=0.5,
            seed=42,
            zone_varieties=HETEROGENEOUS_CULTIVAR_PLAN,
        )
        self.assertEqual(res_h["zone_varieties"], HETEROGENEOUS_CULTIVAR_PLAN)
        self.assertEqual(res_h["budget_violations"], 0)
        self.assertGreater(
            res_h["composite_utility_kg_ha"],
            res_r["composite_utility_kg_ha"] + 1500.0,
        )

    def test_candidate_pruning_width_scaling(self):
        r1 = run_multi_zone_episode("HMAOS-Full", year=2020, rain_scale=1.0, seed=42, max_active_candidates=1)
        r2 = run_multi_zone_episode("HMAOS-Full", year=2020, rain_scale=1.0, seed=42, max_active_candidates=2)
        r3 = run_multi_zone_episode("HMAOS-Full", year=2020, rain_scale=1.0, seed=42, max_active_candidates=3)
        self.assertGreater(r2["simulator_rollout_calls"], r1["simulator_rollout_calls"])
        self.assertGreater(r3["simulator_rollout_calls"], r2["simulator_rollout_calls"])
        self.assertGreaterEqual(r2["composite_utility_kg_ha"], r1["composite_utility_kg_ha"])

    def test_water_budget_sensitivity_zero_violations(self):
        tight_cfg = FarmResourceConfig(seasonal_water_m3=2400.0, weekly_water_m3=360.0)
        res = run_multi_zone_episode("HMAOS-Full", year=2020, rain_scale=0.75, seed=42, resource_cfg=tight_cfg)
        self.assertEqual(res["budget_violations"], 0)
        self.assertLessEqual(res["total_water_used_m3"], 2400.0 + 1e-6)

    def test_lirf_multiyear_and_constrained_rl_and_coupled_rerank(self):
        res_lirf = run_multi_zone_episode("HMAOS-Full", year=2012, rain_scale=1.0, seed=42)
        res_crl = run_multi_zone_episode("Constrained-RL-Lagrangian", year=2012, rain_scale=1.0, seed=42)
        res_ng = run_multi_zone_episode("HMAOS-NoRAG-Guarded", year=2020, rain_scale=1.0, seed=42)
        self.assertEqual(res_lirf["budget_violations"], 0)
        self.assertEqual(res_crl["budget_violations"], 0)
        self.assertEqual(res_ng["budget_violations"], 0)
        self.assertGreater(res_lirf["composite_utility_kg_ha"], res_crl["composite_utility_kg_ha"])


if __name__ == "__main__":
    unittest.main()
