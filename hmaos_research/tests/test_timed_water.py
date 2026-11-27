from copy import deepcopy
from datetime import date,datetime,timedelta
import unittest
from hmaos.soil_water_repair import Parameters,step
from hmaos.timed_water import fractional_step,floor_quarter,replay_at_times
from hmaos.reference_et import hourly_eto


class TimedWaterTests(unittest.TestCase):
    def test_reference_et_matches_fao_example_19(self):
        # Published FAO-56 hourly example: Senegal, 1 October, 14–15h, ETo 0.63.
        r=hourly_eto(datetime(2001,10,1,15),2.450/3600*1e6,52,38,3.3,101.2,
                     latitude=16.22,longitude_west=16.25,elevation=8,hours=1,time_meridian_west=15)
        self.assertAlmostEqual(r['eto_mm'],.63,delta=.01)
        self.assertAlmostEqual(r['extraterrestrial_mj_m2'],3.543,delta=.02)

    def test_daily_limit_and_fractional_mass_balance(self):
        p=Parameters(150,.8,.8,.8)
        for kind in ('single','dual','linear'):
            linear={'demand_factor':.8,'water_factor':.9}
            old=step(80,3,{'rain_mm':20,'irrigation_mm':8,'eto_mm':5,'crop_day':90},p,kind,linear)
            new=fractional_step(80,3,20,8,5,90,p,hours=24,kind=kind,linear=linear)
            for k,v in old.items():self.assertAlmostEqual(v,new[k],places=10)
            for state in (0,149,150):
                r=fractional_step(state,3,100,8,.5,90,p,kind=kind,linear=linear)
                self.assertAlmostEqual(r['mass_residual_mm'],0,places=10)
                self.assertGreaterEqual(r['deficit_mm'],-1e-10)
                self.assertLessEqual(r['deficit_mm'],150+1e-10)

    def fixtures(self):
        start=datetime(2020,6,1)
        f={start+timedelta(minutes=15*i):{'rain_mm':0.,'irrigation_mm':0.,'eto_mm':.05} for i in range(1,700)}
        obs=[{'timestamp':f'2020-06-0{d}T08:07:00','arrival_timestamp':f'2020-06-0{d+1}T00:00:00',
              'observed_deficit_mm':40.+d} for d in (1,3,5)]
        return obs,f

    def test_current_target_and_future_forcing_cannot_change_prediction(self):
        obs,f=self.fixtures();a,_=replay_at_times(obs,f,date(2020,5,1),Parameters())
        altered=deepcopy(obs);altered[1]['observed_deficit_mm']+=60
        future=deepcopy(f)
        for stamp in future:
            if stamp>datetime(2020,6,3,8):future[stamp]['irrigation_mm']=100
        b,_=replay_at_times(altered,future,date(2020,5,1),Parameters())
        self.assertEqual(a[0]['prediction_mm'],b[0]['prediction_mm'])
        self.assertEqual(a[0]['weather_and_management_cutoff'],'2020-06-03T08:00:00')
        self.assertLess(a[0]['observation_timestamp'],a[0]['timestamp'])

    def test_missing_interval_never_becomes_zero(self):
        obs,f=self.fixtures();f[datetime(2020,6,2,12)]={'rain_mm':None,'irrigation_mm':0.,'eto_mm':.05}
        rows,excluded=replay_at_times(obs,f,date(2020,5,1),Parameters())
        self.assertTrue(any(r['reason']=='missing_numeric_forcing' for r in excluded))
        self.assertFalse(any(r['timestamp']==obs[1]['timestamp'] for r in rows))

    def test_delay_and_open_loop_use_only_arrived_observations(self):
        obs,f=self.fixtures();rows,_=replay_at_times(obs,f,date(2020,5,1),Parameters(),extra_delay=3)
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]['observation_timestamp'],obs[0]['timestamp'])
        rows,_=replay_at_times(obs,f,date(2020,5,1),Parameters(),open_loop=True)
        self.assertTrue(all(r['observation_timestamp']==obs[0]['timestamp'] for r in rows))


if __name__=='__main__':unittest.main()
