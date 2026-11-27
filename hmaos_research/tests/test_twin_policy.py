import unittest
from datetime import date
from dataclasses import replace
from hmaos.twin_policy import Action, Evidence, feasible_actions, select_joint_plan, validate_proposal, irrigation_menu

DAY=date(2020,6,1)
E=Evidence('soil',DAY,DAY,2)
A=Action('A-water','A',2,10,0,None,('soil',),(5,4))

class TwinPolicyTests(unittest.TestCase):
    def test_units_and_joint_cap(self):
        b=replace(A,action_id='B-water',plot_id='B',area_ha=1,utilities=(3,3))
        zero=lambda a:replace(a,action_id=a.plot_id+'-none',irrigation_mm=0,utilities=(0,0))
        plan=select_joint_plan([[zero(A),A],[zero(b),b]],200,{},('s1','s2'))
        self.assertEqual(plan['actions'],('A-water','B-none'))
        self.assertEqual(plan['water_m3'],200) # 2 ha x 10 mm x 10
        self.assertIsNone(select_joint_plan([[A],[b]],299,{},('s1','s2')))

    def test_missing_future_stale_records(self):
        for record in [replace(E,available_on=date(2020,6,2)),replace(E,observed_on=date(2020,5,20)),replace(E,record_id='other')]:
            self.assertEqual(feasible_actions([A],[record],DAY,set())[0],[])
        self.assertEqual(feasible_actions([A],[E],DAY,set())[0],[A])

    def test_materials_not_fungible(self):
        a=replace(A,amendment_kg_ha=100,material_id='compost')
        self.assertEqual(feasible_actions([a],[E],DAY,{'manure'})[0],[])
        self.assertIsNone(select_joint_plan([[a]],200,{'manure':1000},('s1','s2')))
        self.assertEqual(select_joint_plan([[a]],200,{'compost':200},('s1','s2'))['material_kg'],{'compost':200})

    def test_bad_numbers_and_scenario_alignment(self):
        for value in [float('nan'),float('inf'),-1,True]:
            with self.assertRaises(ValueError):
                replace(A,irrigation_mm=value).check()
        with self.assertRaises(ValueError):
            select_joint_plan([[A]],200,{},('one',))
        with self.assertRaises(ValueError):
            select_joint_plan([[A]],200,{},('one','one'))

    def test_robust_choice_and_order_invariance(self):
        risky=replace(A,action_id='risky',utilities=(100,-1))
        self.assertEqual(select_joint_plan([[A,risky]],200,{},('s1','s2'))['actions'],('A-water',))
        self.assertEqual(select_joint_plan([[risky,A]],200,{},('s1','s2'))['actions'],('A-water',))

    def test_schema_and_fabricated_citations(self):
        valid={'action_id':'A-water','evidence_ids':['soil']}
        self.assertEqual(validate_proposal(valid,[A]),A)
        for proposal in [{**valid,'tool':'shell'}, {**valid,'action_id':'invented'},
                         {**valid,'evidence_ids':['invented']},{**valid,'evidence_ids':['soil','soil']},
                         {**valid,'evidence_ids':[]}]:
            with self.assertRaises(ValueError):validate_proposal(proposal,[A])

    def test_empty_plot_abstains_and_no_area_changes(self):
        self.assertIsNone(select_joint_plan([[A],[]],200,{},('s1','s2')))
        with self.assertRaises(ValueError):
            select_joint_plan([[A,replace(A,action_id='other',area_ha=3)]],200,{},('s1','s2'))

    def test_threshold_guard_and_boundary(self):
        zero=replace(A,action_id='none',irrigation_mm=0)
        self.assertEqual(irrigation_menu([A,zero],.24,.24),[zero])
        self.assertEqual(irrigation_menu([A,zero],.239,.24),[A,zero])
        for invalid in [float('nan'),True,1.1,-.01]:
            with self.assertRaises(ValueError):irrigation_menu([A],invalid,.24)

if __name__=='__main__':unittest.main()
