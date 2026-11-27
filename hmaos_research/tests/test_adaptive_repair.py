from copy import deepcopy
from datetime import date,timedelta
import unittest

from hmaos.adaptive_prediction import replay,quantile
from hmaos.joint_allocation import allocate,worst_unmet
from hmaos.repair_architecture import joint_policy


class AdaptiveRepairTests(unittest.TestCase):
    def group(self):
        # Deterministic artificial data are used exclusively to test leakage.
        return {"series_id":"test","source_doi":"test-only","days":[
            {"date":(date(2020,1,1)+timedelta(days=i)).isoformat(),
             "target_vwc":.20+i*.001,"evaluated":i>=10} for i in range(90)]}

    def test_future_mutation_cannot_change_earlier_decisions(self):
        group=self.group()
        changed=deepcopy(group)
        for r in changed['days'][55:]:r['target_vwc']=.9
        first=replay(group,3)
        second=replay(changed,3)
        boundary=group['days'][55]['date']
        for a,b in zip(first,second):
            if a['date']<boundary:
                for key in ('predictions','intervals','weights','decisions','feedback_count'):
                    self.assertEqual(a[key],b[key])
            if a['latest_feedback_date']:
                self.assertLessEqual(a['latest_feedback_date'],a['information_cutoff'])

    def test_context_does_not_spend_evaluation_budget(self):
        group=self.group()
        for r in group['days']:r['target_vwc']=.1
        for r in group['days'][:60]:r['evaluated']=False
        rows=replay(group)
        self.assertEqual(rows[0]['decisions']['persistence']['remaining_mm'],342.)

    def test_unbounded_quantile_and_warmup(self):
        self.assertIsNone(quantile([.1]*20,.01))
        rows=replay(self.group(),3)
        for row in rows:
            if row['feedback_count']<20:
                self.assertEqual(row['predictions']['mixture'],row['predictions']['persistence'])
                self.assertFalse(row['decisions']['mixture']['issued'])

    def test_joint_allocation_caps_and_objective(self):
        for requests,caps,budget in (([10.,100.],[10.,10.],15.),([5.,20.,40.],[3.,8.,8.],12.),
                                     ([0.,0.],[8.,8.],4.),([3.,4.],[8.,8.],100.)):
            joint=allocate(requests,caps,budget)
            self.assertLessEqual(sum(joint),budget+1e-9)
            for water,request,cap in zip(joint,requests,caps):
                self.assertGreaterEqual(water,0.)
                self.assertLessEqual(water,min(cap,request)+1e-9)
            for method in ('sequential','proportional'):
                self.assertLessEqual(worst_unmet(requests,joint),worst_unmet(requests,allocate(requests,caps,budget,method))+1e-9)
        self.assertAlmostEqual(worst_unmet([10.,100.],allocate([10.,100.],[10.,10.],15.)),.9)

    def test_invalid_allocations_rejected(self):
        for args in (([1.],[],2.),([float('nan')],[1.],2.),([1.],[1.],-1.)):
            with self.assertRaises(ValueError):allocate(*args)

    def test_new_policy_runs_through_hmaos_coordinator(self):
        approved,audit=joint_policy([10.,100.],[10.,10.],15.)
        self.assertLessEqual(sum(approved),15.)
        self.assertEqual(audit['evidence_status'],'illustrative_permissions_only')
        self.assertFalse(audit['farm_outcome_validated'])
        self.assertAlmostEqual(worst_unmet([10.,100.],approved),.9)
