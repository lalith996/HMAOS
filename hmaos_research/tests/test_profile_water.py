import copy
from datetime import date, datetime, timedelta
import json
from pathlib import Path
import unittest
import tempfile

import numpy as np
from hmaos.profile_water import mapped_properties, root_weights, layered_step, chunks, replay, profile_calendar
from openpyxl import Workbook

ROOT = Path(__file__).resolve().parents[1]


class ProfileWaterTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads((ROOT/'configs/profile_soil.json').read_text())
        self.soil = mapped_properties(self.config)
        self.candidates = [{'demand':1.,'drainage_per_day':.5,'roots':'uniform'}]

    def test_horizon_overlap_has_exact_thickness_and_rejects_gaps(self):
        fc,wp,sat = self.soil
        self.assertAlmostEqual(fc[2],10*(1*.280+19*.267))
        self.assertAlmostEqual(sum(fc),10*(41*.28+33*.267+38*.248+48*.244))
        bad = copy.deepcopy(self.config); bad['horizons'][1]['top_cm'] = 16
        with self.assertRaises(ValueError): mapped_properties(bad)
        self.assertTrue(np.all(wp<fc)); self.assertTrue(np.all(fc<sat))

    def test_calendar_uses_explicit_lysimeter_completion_not_field_start(self):
        with tempfile.TemporaryDirectory() as directory:
            w=Workbook();s=w.active
            s.append(['DATE','DOY','ACTION'])
            s.append([datetime(2013,5,22),142,'Started planting east field'])
            s.append([datetime(2013,5,23),143,'Finished planting field and hand planting lysimeters'])
            path=Path(directory)/'calendar.xlsx';w.save(path)
            planting,_=profile_calendar(path,2013)
            self.assertEqual(planting,date(2013,5,23))

    def test_root_weights_are_supported_only_in_assumed_root_zone(self):
        for kind in ('uniform','trapezoidal'):
            weights = root_weights(0,kind)
            self.assertAlmostEqual(sum(weights),1.)
            np.testing.assert_equal(weights[1:],0.)
            self.assertEqual(root_weights(100,kind)[-1],0.)

    def test_large_supply_conserves_water_and_does_not_instantly_clip_fc(self):
        fc,wp,sat = self.soil
        for inlet in (0,1):
            states = np.array([(fc+sat)/2])
            source = {'rain_mm':200.,'irrigation_mm':70.,'eto_mm':.4,'hours':1.}
            result,et,drain,error = layered_step(states,source,50,self.candidates,self.soil,inlet)
            self.assertLess(abs(error[0]),1e-9)
            self.assertAlmostEqual(result.sum(),states.sum()+270-et[0]-drain[0])
            self.assertTrue(np.all(result>=0)); self.assertTrue(np.all(result<=sat+1e-9))
            self.assertTrue(np.any(result>fc))
        zero = {'rain_mm':0.,'irrigation_mm':0.,'eto_mm':0.,'hours':1.}
        slow = [{'demand':1.,'drainage_per_day':0.,'roots':'uniform'}]
        result,*_ = layered_step(np.array([(fc+sat)/2]),zero,0,slow,self.soil,0)
        np.testing.assert_allclose(result[0],(fc+sat)/2)

    def test_partial_hour_aggregation_has_exact_bounds_and_rejects_missing(self):
        start = datetime(2020,5,1,8,15); end = datetime(2020,5,1,10,30)
        forcing = {start+timedelta(minutes=15*i):{'rain_mm':i,'irrigation_mm':0.,'eto_mm':.1} for i in range(1,10)}
        parts, missing = chunks(forcing,start,end)
        self.assertIsNone(missing)
        self.assertEqual(sum(r['rain_mm'] for r in parts),45.)
        self.assertEqual(sum(r['hours'] for r in parts),2.25)
        self.assertEqual(parts[-1]['end'],end)
        forcing[start+timedelta(minutes=30)]['rain_mm'] = None
        parts,missing = chunks(forcing,start,end)
        self.assertIsNone(parts); self.assertEqual(missing,(start+timedelta(minutes=30)).isoformat())

    def test_current_target_future_forcing_and_delayed_arrival(self):
        fc,_,_ = self.soil
        observations = [{'timestamp':f'2020-05-{d:02d}T08:30:00','arrival_timestamp':f'2020-05-{d+1:02d}T00:00:00',
            'layers_mm':fc.tolist(),'storage_mm':float(fc.sum())} for d in (1,3,8)]
        start=datetime(2020,5,1); forcing={start+timedelta(minutes=15*i):{'rain_mm':0.,'irrigation_mm':0.,'eto_mm':.03} for i in range(1,800)}
        args=(forcing,date(2020,5,1),self.candidates,self.soil)
        original,_ = replay(observations,*args)
        altered=copy.deepcopy(observations); altered[1]['layers_mm']=[0.]*8; altered[1]['storage_mm']=0.
        forcing[datetime(2020,5,3,8,45)]['rain_mm']=9999.
        changed,_ = replay(altered,*args)
        self.assertEqual(original[0]['predictions_mm'],changed[0]['predictions_mm'])
        self.assertEqual(original[0]['anchor_timestamp'],'2020-05-01T08:30:00')
        delayed,_ = replay(observations,*args,delay=4)
        self.assertEqual(len(delayed),1)
        self.assertEqual(delayed[0]['anchor_timestamp'],'2020-05-03T08:30:00')
        self.assertEqual(delayed[0]['anchor_arrival'],'2020-05-08T00:00:00')


if __name__ == '__main__': unittest.main()
