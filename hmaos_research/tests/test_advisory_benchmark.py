import unittest
from hmaos.advisory_benchmark import stable,has_pending,calibrate,recommend,recovery_workflow

class AdvisoryBenchmarkTest(unittest.TestCase):
    def case(self,vwc=.15,age=1,delay=0):
        return {'features':[vwc,age]+[0.]*12,'age_days':age,'delay':delay,'partition':'calibration','location':'A','target_vwc':vwc,'date':'2023-06-10','last_soil_on':'2023-06-09' if age==1 else '2023-06-06'}
    def test_boundary_is_not_stable_when_interval_touches_threshold_from_below(self):
        self.assertFalse(stable(.20,.05,.25));self.assertTrue(stable(.30,.05,.25))
    def test_missing_calibration_abstains(self):
        self.assertFalse(recommend(self.case(),'persistence','decision_stable',{}, {})['issued'])
    def test_current_or_future_record_cannot_be_recovered(self):
        self.assertFalse(has_pending(self.case(age=4),dict(self.case(),last_soil_on='2023-06-10')))
        self.assertFalse(has_pending(self.case(age=4),dict(self.case(),last_soil_on='2023-06-11')))
    def test_current_target_does_not_change_advice(self):
        cal={'persistence:delay_0':{'age_q90':.01}}
        c=self.case();a=recommend(c,'persistence','decision_stable',{},cal)
        c['target_vwc']=.9;self.assertEqual(a,recommend(c,'persistence','decision_stable',{},cal))
    def test_pending_past_recovery_uses_only_one_query(self):
        c=self.case(vwc=.24,age=4,delay=3);fresh=self.case(vwc=.15)
        cal={'persistence:delay_3':{'age_q90':.04},'persistence:delay_0':{'age_q90':.01}}
        a=recovery_workflow(c,fresh,{},cal);self.assertTrue(a['issued']);self.assertEqual(a['query_count'],1);self.assertTrue(a['recovered_issue'])
    def test_no_recovery_ablation(self):
        c=self.case(vwc=.24,age=4,delay=3);fresh=self.case(vwc=.15)
        cal={'persistence:delay_3':{'age_q90':.04},'persistence:delay_0':{'age_q90':.01}}
        a=recovery_workflow(c,fresh,{},cal,recovery=False);self.assertFalse(a['issued']);self.assertEqual(a['query_count'],0)
    def test_test_labels_are_never_used_to_calibrate(self):
        c=self.case();c['partition']='location_test';self.assertEqual(calibrate([c],{}),{})
    def test_age_only_comparator_gets_same_pending_record(self):
        c=self.case(vwc=.24,age=4,delay=3);fresh=self.case(vwc=.15)
        cal={'persistence:delay_3':{'age_q90':.04},'persistence:delay_0':{'age_q90':.01}}
        a=recovery_workflow(c,fresh,{},cal,gate='age_1');self.assertTrue(a['issued']);self.assertEqual(a['source_date'],fresh['last_soil_on'])
if __name__=='__main__':unittest.main()
