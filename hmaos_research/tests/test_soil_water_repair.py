from copy import deepcopy
from datetime import date,timedelta
import unittest
from hmaos.soil_water_repair import Parameters, step, reconstruct


class SoilWaterRepairTests(unittest.TestCase):
    def days(self):
        return [{'date':(date(2020,6,1)+timedelta(days=i)).isoformat(),'crop_day':80+i,
                 'rain_mm':0.,'irrigation_mm':0.,'eto_mm':5.,'observed_deficit_mm':40.+i if i%3==0 else None}
                for i in range(15)]

    def test_flux_balance_extremes_and_drainage_after_et(self):
        p = Parameters()
        for deficit in (0.,30.,199.,200.):
            for water in (0.,20.,1000.):
                for kind in ('dual','single','linear'):
                    r=step(deficit,4.,{'crop_day':90,'rain_mm':water,'irrigation_mm':4.,'eto_mm':30.},p,kind,
                           {'demand_factor':1.,'water_factor':.8})
                    self.assertAlmostEqual(r['mass_residual_mm'],0.,places=10)
                    self.assertGreaterEqual(r['deficit_mm'],-1e-12)
                    self.assertLessEqual(r['deficit_mm'],200.+1e-12)
        r=step(0.,0.,{'crop_day':90,'rain_mm':50.,'irrigation_mm':0.,'eto_mm':5.},p,'single')
        self.assertAlmostEqual(r['deficit_mm'],0.)
        self.assertAlmostEqual(r['drainage_mm'],44.)

    def test_current_and_future_target_changes_do_not_change_prediction(self):
        days=self.days();original=reconstruct(days,Parameters())
        changed=deepcopy(days)
        for i,r in enumerate(changed):
            if i>=6 and r['observed_deficit_mm'] is not None:r['observed_deficit_mm']+=60
        altered=reconstruct(changed,Parameters())
        self.assertEqual([r['prediction_mm'] for r in original if r['date']<='2020-06-07'],
                         [r['prediction_mm'] for r in altered if r['date']<='2020-06-07'])
        self.assertNotEqual(original[-1]['prediction_mm'],altered[-1]['prediction_mm'])

    def test_delayed_target_is_unavailable_until_release(self):
        rows=reconstruct(self.days(),Parameters(),extra_delay=3)
        self.assertEqual(rows[0]['date'],'2020-06-05')
        for r in rows:
            self.assertLess(r['observation_date'],r['date'])
            self.assertLessEqual(r['observation_arrival_date'],r['date'])
            self.assertGreaterEqual(r['observation_age_days'],4)

    def test_open_loop_ignores_all_later_observations(self):
        days=self.days();changed=deepcopy(days)
        for r in changed[1:]:
            if r['observed_deficit_mm'] is not None:r['observed_deficit_mm']+=100
        a=reconstruct(days,Parameters(),open_loop=True);b=reconstruct(changed,Parameters(),open_loop=True)
        self.assertEqual([r['prediction_mm'] for r in a],[r['prediction_mm'] for r in b])
        self.assertTrue(all(r['observation_date']=='2020-06-01' for r in a))

    def test_methods_share_observation_release_and_reject_invalid_calendar(self):
        traces=[reconstruct(self.days(),Parameters(),kind=k,linear={'demand_factor':.8,'water_factor':.9})
                for k in ('dual','single','linear')]
        for rows in traces[1:]:
            self.assertEqual([(r['date'],r['observation_date']) for r in traces[0]],
                             [(r['date'],r['observation_date']) for r in rows])
        with self.assertRaises(ValueError):reconstruct(self.days()[::2],Parameters())
        with self.assertRaises(ValueError):reconstruct(self.days(),Parameters(),extra_delay=-1)


if __name__=='__main__':unittest.main()
