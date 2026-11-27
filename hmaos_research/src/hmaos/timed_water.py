"""Timestamp-aligned reconstruction with frozen water-model coefficients.

This is a prespecified time-discretization extension, not a refit of the archived
daily model. The supplied daily-equivalent ET rate adjusts the stress threshold.
"""
from dataclasses import asdict
from datetime import date,datetime,timedelta
import math

from .crop_response import crop_coefficient
from .soil_water_repair import Parameters,basal_coefficient,step


def fractional_step(deficit,store,rain,irrigation,eto,crop_day,parameters,*,hours=0.25,kind='single',linear=None):
    if not 0 < hours <= 24:
        raise ValueError('A positive within-day duration is required')
    dt = hours/24
    if kind=='linear':
        return step(deficit,store,{'rain_mm':rain,'irrigation_mm':irrigation,'eto_mm':eto,'crop_day':crop_day},parameters,kind,linear)
    if kind not in ('single','dual') or crop_day<0:
        raise ValueError('Unknown family or negative crop age')
    if not all(math.isfinite(v) and v>=0 for v in (deficit,store,rain,irrigation,eto,*asdict(parameters).values())):
        raise ValueError('Finite nonnegative forcing/state required')
    p=parameters
    if p.capacity_mm<=0 or deficit>p.capacity_mm or not 0<p.rain_fraction<=1 or not 0<p.irrigation_efficiency<=1:
        raise ValueError('Invalid water bounds')
    supply=rain*p.rain_fraction+irrigation*p.irrigation_efficiency
    k=basal_coefficient(crop_day) if kind=='dual' else crop_coefficient(crop_day)
    potential=eto*k*p.demand_scale
    readily_fraction=min(.8,max(.1,.55+.04*(5-potential/dt)))
    stress=min(1.,max(0.,(p.capacity_mm-deficit)/(p.capacity_mm*(1-readily_fraction))))
    evaporation=0.
    if kind=='dual':
        cover=min(.8,max(0.,.8*(k-.15)))
        wet=1. if rain>0 else min(1.,.1*math.sqrt(irrigation))
        store=min(12.,store+min(supply,12*.75*(1-cover)*wet))
        evaporation=min(eto,store)
    else:
        store=0.
    actual=min(p.capacity_mm-deficit+supply,potential*stress+evaporation)
    evaporation=min(evaporation,actual)
    drainage=max(0.,supply-deficit-actual)
    final=deficit-supply+actual+drainage
    return {'deficit_mm':final,'evaporation_store_mm':max(0.,store-evaporation),
            'effective_supply_mm':supply,'unaccounted_gross_water_mm':rain+irrigation-supply,
            'actual_et_mm':actual,'soil_evaporation_mm':evaporation,
            'potential_transpiration_or_single_et_mm':potential,'stress_factor':stress,'drainage_mm':drainage,
            'mass_residual_mm':(p.capacity_mm-final)-((p.capacity_mm-deficit)+supply-actual-drainage)}


def floor_quarter(stamp):
    return stamp.replace(minute=(stamp.minute//15)*15,second=0,microsecond=0)


def replay_at_times(observations,forcing,planting,parameters,*,kind='single',linear=None,extra_delay=0,open_loop=False):
    """Current target never enters the state; missing intervals return exclusions."""
    if extra_delay<0:
        raise ValueError('Negative delay')
    results=[];excluded=[]
    past=[]
    for target in sorted(observations,key=lambda r:r['timestamp']):
        stamp=datetime.fromisoformat(target['timestamp'])
        issue=floor_quarter(stamp)
        eligible=[r for r in past if datetime.fromisoformat(r['arrival_timestamp'])+timedelta(days=extra_delay)<=issue]
        if not eligible:
            excluded.append({'timestamp':target['timestamp'],'reason':'no_arrived_initial_observation'})
            past.append(target)
            continue
        anchor=eligible[0] if open_loop else eligible[-1]
        start=floor_quarter(datetime.fromisoformat(anchor['timestamp']))
        raw=anchor['observed_deficit_mm']
        deficit=min(parameters.capacity_mm,raw);store=0.
        at=start+timedelta(minutes=15)
        supply=et=drainage=0.;max_residual=0.;intervals=0
        failure=None
        while at<=issue:
            source=forcing.get(at)
            if source is None or any(source.get(k) is None for k in ('rain_mm','irrigation_mm','eto_mm')):
                failure={'timestamp':target['timestamp'],'reason':'missing_numeric_forcing','first_missing_interval_end':at.isoformat()}
                break
            result=fractional_step(deficit,store,source['rain_mm'],source['irrigation_mm'],source['eto_mm'],
                ((at-timedelta(minutes=15)).date()-planting).days,parameters,kind=kind,linear=linear)
            deficit=result['deficit_mm'];store=result['evaporation_store_mm']
            supply+=result['effective_supply_mm'];et+=result['actual_et_mm'];drainage+=result['drainage_mm']
            max_residual=max(max_residual,abs(result['mass_residual_mm']));intervals+=1
            at+=timedelta(minutes=15)
        if failure:
            excluded.append(failure)
        else:
            results.append({'timestamp':target['timestamp'],'date':stamp.date().isoformat(),
                'prediction_timestamp':issue.isoformat(),'observation_timestamp':anchor['timestamp'],
                'observation_arrival_timestamp':(datetime.fromisoformat(anchor['arrival_timestamp'])+timedelta(days=extra_delay)).isoformat(),
                'target_alignment_offset_minutes':(stamp-issue).total_seconds()/60,
                'anchor_alignment_offset_minutes':(datetime.fromisoformat(anchor['timestamp'])-start).total_seconds()/60,
                'weather_and_management_cutoff':issue.isoformat(),'observation_age_hours':(stamp-datetime.fromisoformat(anchor['timestamp'])).total_seconds()/3600,
                'observed_deficit_mm':target['observed_deficit_mm'],'prediction_mm':deficit,'persistence_mm':raw,
                'above_capacity_initialization':raw>parameters.capacity_mm,'forcing_intervals':intervals,
                'cumulative_effective_supply_mm':supply,'cumulative_model_et_mm':et,'cumulative_model_drainage_mm':drainage,
                'max_mass_residual_mm':max_residual,'surface_store_at_anchor_assumed_mm':0.})
        past.append(target)
    return results,excluded
