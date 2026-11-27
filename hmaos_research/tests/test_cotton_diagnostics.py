import unittest
from unittest.mock import patch
from datetime import date,timedelta
from hmaos.cotton_decision import make_cases
from hmaos.cotton_diagnostics import cases_at_delay,calibration,retrospective_risk_envelope,flux_at_delay

class DiagnosticTest(unittest.TestCase):
 def records(self):
  return [dict(experiment='E',plot='p',site='S',date=(date(2023,5,1)+timedelta(days=i)).isoformat(),depletion=.4) for i in range(30)]
 def test_default_delay_exactly_matches_frozen_cases(self):
  self.assertEqual(cases_at_delay(self.records(),10),make_cases(self.records()))
 def test_probability_boundaries_and_missing_denominators(self):
  rows=[dict(case={'target':y},decision={'probability':p}) for p,y in [(0,0),(1,1),(None,1),(.5,0)]]
  c=calibration(rows);self.assertEqual(c['available'],3);self.assertEqual(c['missing'],1)
  self.assertEqual(c['bins'][0]['n'],1);self.assertEqual(c['bins'][-1]['n'],1)
  self.assertAlmostEqual(c['brier'],.25/3)
 def test_risk_envelope_keeps_equal_confidence_cases_together(self):
  rows=[dict(case={'target':y},decision={'probability':.1}) for y in (0,1)]
  c=retrospective_risk_envelope(rows,limits=(.1,.5))
  self.assertEqual(c['points'][0]['issued'],0);self.assertEqual(c['points'][1]['issued'],2)
 def test_current_target_cannot_change_same_day_forecast(self):
  a=cases_at_delay(self.records(),3);b=[{**r,'target':1.5 if r['date']>='2023-05-20' else r['target']} for r in a]
  model={'residuals':[-.1,0,.1]*50}
  def prediction(c,*args):
   return {'forecast':.4,'probability':.1,'used_date':c['last_date']} if c['last_date'] else {'forecast':None,'probability':None,'used_date':None}
  with patch('hmaos.cotton_diagnostics.predict',side_effect=prediction):
   x=flux_at_delay(a,'unused',model,3,True);y=flux_at_delay(b,'unused',model,3,True)
  for u,v in zip(x,y):
   if u['case']['date']<'2023-05-23':self.assertEqual(u['decision'],v['decision'])

if __name__=='__main__':unittest.main()
