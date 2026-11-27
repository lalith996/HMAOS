"""Measured-depth cascade model; literature estimates are not tube hydraulics."""
from collections import Counter, defaultdict
from datetime import date, datetime, time, timedelta
from functools import lru_cache
import math

import numpy as np
from openpyxl import load_workbook
from .bushland_maize_sources import numeric, read_clock, calendar
from .crop_response import crop_coefficient
from .soil_water_repair import basal_coefficient
from .timed_water import floor_quarter

DEPTHS = tuple(range(10, 160, 20))


def profile_calendar(path, year):
    """2013 logs separate start/finish; lysimeters planted at finish event."""
    if year != 2013:
        return calendar(path,year)
    w = load_workbook(path,read_only=True,data_only=True)
    s = next(s for s in w if not s.title.startswith('Dic.'))
    dates=[];notes=[]
    for r in s.iter_rows(min_row=2,values_only=True):
        if not isinstance(r[0],datetime):continue
        text=' '.join(str(x) for x in r[2:] if x is not None)
        if text.lower().startswith('finished planting') and 'lysimeter' in text.lower(): dates.append(r[0].date())
        if any(k in text.lower() for k in ('drain','hand water','planting','instrument','radiation')):
            notes.append({'date':r[0].date().isoformat(),'text':text})
    w.close()
    if len(set(dates)) != 1:raise ValueError('Unique documented lysimeter planting completion required')
    return dates[0],notes


def mapped_properties(config, fc_shift=0.):
    """Overlap horizons and observation cells; require exact coverage."""
    arrays = {}
    for variable in ('field_capacity_vwc', 'wilting_vwc', 'saturation_vwc'):
        values = []
        for centre in DEPTHS:
            total = coverage = 0.
            for h in config['horizons']:
                length = max(0., min(centre+10, h['bottom_cm'])-max(centre-10, h['top_cm']))
                coverage += length; total += length*h[variable]
            if abs(coverage-20) > 1e-9:
                raise ValueError('Missing/overlapping horizon support')
            values.append(10*total + (200*fc_shift if variable == 'field_capacity_vwc' else 0))
        arrays[variable] = np.array(values)
    fc, wp, sat = (arrays[k] for k in ('field_capacity_vwc', 'wilting_vwc', 'saturation_vwc'))
    if not np.all((0 <= wp) & (wp < fc) & (fc < sat) & (sat < 200)):
        raise ValueError('Invalid literature soil bounds')
    return fc, wp, sat


def profiles(path, year, planting):
    """Raw eight-depth observed profiles; no source summary/model columns."""
    w = load_workbook(path, read_only=True, data_only=True)
    s = next(s for s in w if s.title.endswith('Soil VWC') and not s.title.startswith('Dic.'))
    if tuple(next(s.values)[:8]) != ('Year','DOY','Date','Time','Depth in cm','Tube no.','VWC','Location'):
        raise ValueError('Raw depth schema changed')
    grouped = defaultdict(dict); conflicts = set(); counts = Counter()
    for r in s.iter_rows(min_row=2, values_only=True):
        if not isinstance(r[2], datetime) or 'lys' not in str(r[7]).lower():
            continue
        depth, tube = numeric(r[4]), numeric(r[5])
        day = r[2].date()
        if depth not in DEPTHS or not planting <= day < date(year,11,1):
            continue
        if tube is None or tube != int(tube) or numeric(r[0]) != year:
            raise ValueError('Invalid year/tube')
        lys = str(r[7]).strip()[:2].upper()
        if lys not in ('NE','SE','NW','SW'):
            raise ValueError('Invalid location')
        key = (lys, int(tube), day, read_clock(r[3]))
        value = numeric(r[6]); value = value if value is not None and 0 <= value < 1 else None
        if depth in grouped[key]:
            if grouped[key][depth] != value: conflicts.add(key)
            else: counts['identical_duplicate_depth_rows'] += 1
        grouped[key][depth] = value
    w.close(); output = defaultdict(list)
    for key, values in sorted(grouped.items(), key=lambda item: str(item[0])):
        lys, tube, day, clock = key
        if clock is None: counts['missing_measurement_clock'] += 1; continue
        if key in conflicts: counts['conflicting_depth_values'] += 1; continue
        if set(values) != set(DEPTHS) or any(v is None for v in values.values()):
            counts['incomplete_or_invalid_eight_depth_profile'] += 1; continue
        layer_water = [200*values[d] for d in DEPTHS]
        output[(lys,tube)].append({'timestamp': datetime.combine(day,clock).isoformat(),
            'arrival_timestamp': datetime.combine(day+timedelta(days=1),time()).isoformat(),
            'layers_mm': layer_water, 'storage_mm': sum(layer_water)})
    return dict(output), {'candidate_profiles': len(grouped),
        'accepted_profiles': sum(map(len,output.values())), 'exclusions': dict(counts),
        'profile_depth_cm': 160, 'centres_cm': DEPTHS, 'thickness_mm': 200}


@lru_cache(maxsize=2000)
def root_weights(crop_day, kind):
    depth = min(140.,20.+2.*crop_day)
    if crop_day < 0 or kind not in ('uniform','trapezoidal'):
        raise ValueError('Invalid root assumption')
    def primitive(z):
        z = min(depth, max(0.,z)); transition = .4*depth
        if kind == 'uniform' or z <= transition: return z
        x = z-transition
        return transition+x-x*x/(2*(depth-transition))
    weights = np.array([primitive(d+10)-primitive(d-10) for d in DEPTHS])
    return weights/weights.sum()


def layered_step(states, source, crop_day, candidates, soil, irrigation_layer):
    """Vectorize candidates, conserving storage, input, ET and bottom outflow."""
    fc, wp, sat = soil
    dt = source['hours']/24
    if not 0 < dt <= 1/24 or irrigation_layer not in (0,1):
        raise ValueError('At most hourly steps with valid inlet required')
    if not all(math.isfinite(source[k]) and source[k] >= 0 for k in ('rain_mm','irrigation_mm','eto_mm')):
        raise ValueError('Finite nonnegative inputs required')
    states = np.array(states,dtype=float,copy=True)
    if states.shape != (len(candidates),8) or not np.all(np.isfinite(states)) or np.any(states < 0):
        raise ValueError('Eight finite nonnegative layers required')
    initial = states.sum(axis=1)
    demands = np.array([c['demand'] for c in candidates])
    rates = np.array([c['drainage_per_day'] for c in candidates])
    if not np.all(np.isfinite(demands)) or not np.all(np.isfinite(rates)) or np.any(demands < 0) or np.any(rates < 0):
        raise ValueError('Nonnegative finite model coefficients required')
    states[:,0] += source['rain_mm']; states[:,irrigation_layer] += source['irrigation_mm']
    bottom = np.zeros(len(candidates))
    # Saturation overflow and finite gravitational redistribution. The downstream
    # capacity limit permits above-FC water to remain in an upstream clay cell.
    for i in range(8):
        overflow = np.maximum(0., states[:,i]-sat[i]); states[:,i] -= overflow
        gravity = np.maximum(0.,states[:,i]-fc[i])*(-np.expm1(-rates*dt))
        if i < 7:
            states[:,i+1] += overflow
            gravity = np.minimum(gravity,np.maximum(0.,sat[i+1]-states[:,i+1]))
            states[:,i] -= gravity; states[:,i+1] += gravity
        else:
            states[:,i] -= gravity; bottom += overflow+gravity
    kc, kcb = crop_coefficient(crop_day), basal_coefficient(crop_day)
    evaporation = np.minimum(np.maximum(0.,states[:,0]-wp[0]),
                             source['eto_mm']*max(0.,kc-kcb)*demands)
    states[:,0] -= evaporation
    potential = source['eto_mm']*kcb*demands
    p = np.clip(.55+.04*(5-potential/dt),.1,.8)
    stress = np.clip((states-wp)/((fc-wp)*(1-p[:,None])),0.,1.)
    weights = np.array([root_weights(crop_day,c['roots']) for c in candidates])
    uptake = np.minimum(np.maximum(0.,states-wp), potential[:,None]*weights*stress)
    states -= uptake
    et = evaporation+uptake.sum(axis=1)
    residual = states.sum(axis=1)-(initial+source['rain_mm']+source['irrigation_mm']-et-bottom)
    return states, et, bottom, residual


def reservoir_step(states, source, crop_day, candidates, soil):
    fc, wp, sat = (float(s.sum()) for s in soil)
    dt = source['hours']/24
    states = states.copy(); initial = states.copy()
    states += source['rain_mm']+source['irrigation_mm']
    drain = np.maximum(0.,states-sat); states -= drain
    rates = np.array([c['drainage_per_day'] for c in candidates])
    gravity = np.maximum(0.,states-fc)*(-np.expm1(-rates*dt)); states -= gravity; drain += gravity
    potential = source['eto_mm']*crop_coefficient(crop_day)*np.array([c['demand'] for c in candidates])
    p = np.clip(.55+.04*(5-potential/dt),.1,.8)
    stress = np.clip((states-wp)/((fc-wp)*(1-p)),0.,1.)
    et = np.minimum(np.maximum(0.,states-wp),potential*stress); states -= et
    return states, et, drain, states-(initial+source['rain_mm']+source['irrigation_mm']-et-drain)


def chunks(forcing, anchor, issue):
    """At most one hour per step, sums complete quarter-hour inputs causally."""
    at = anchor+timedelta(minutes=15); output = []
    while at <= issue:
        start = at-timedelta(minutes=15)
        end = min(issue,start.replace(minute=0)+timedelta(hours=1))
        values = {'rain_mm':0.,'irrigation_mm':0.,'eto_mm':0.,'hours':(end-start).total_seconds()/3600,
                  'start':start,'end':end}
        while at <= end:
            source = forcing.get(at)
            if source is None or any(source.get(k) is None for k in ('rain_mm','irrigation_mm','eto_mm')):
                return None, at.isoformat()
            for k in ('rain_mm','irrigation_mm','eto_mm'): values[k] += source[k]
            at += timedelta(minutes=15)
        output.append(values)
    return output,None


def replay(observations, forcing, planting, candidates, soil, *, irrigation_layer=0,
           family='layered', delay=0, open_loop=False, clock_shift=0):
    if delay < 0 or family not in ('layered','reservoir'):
        raise ValueError('Invalid replay conditions')
    output=[]; excluded=[]; past=[]
    for target in sorted(observations,key=lambda r:r['timestamp']):
        stamp = datetime.fromisoformat(target['timestamp'])+timedelta(hours=clock_shift)
        issue = floor_quarter(stamp)
        eligible = [r for r in past if datetime.fromisoformat(r['arrival_timestamp'])+timedelta(days=delay) <= issue]
        if not eligible:
            excluded.append({'timestamp':stamp.isoformat(),'reason':'no_arrived_initial_observation'})
            past.append(target); continue
        anchor = eligible[0] if open_loop else eligible[-1]
        anchor_stamp = datetime.fromisoformat(anchor['timestamp'])+timedelta(hours=clock_shift)
        span, missing = chunks(forcing,floor_quarter(anchor_stamp),issue)
        if missing:
            excluded.append({'timestamp':stamp.isoformat(),'reason':'missing_numeric_forcing','first_missing':missing})
            past.append(target); continue
        if family == 'layered': states = np.tile(anchor['layers_mm'],(len(candidates),1))
        else: states = np.full(len(candidates),anchor['storage_mm'])
        et = np.zeros(len(candidates)); drainage = et.copy(); residual = et.copy()
        supply = demand = 0.
        for source in span:
            age = (source['start'].date()-planting).days
            if family == 'layered': result = layered_step(states,source,age,candidates,soil,irrigation_layer)
            else: result = reservoir_step(states,source,age,candidates,soil)
            states, e, d, error = result
            et += e; drainage += d; residual = np.maximum(residual,np.abs(error))
            supply += source['rain_mm']+source['irrigation_mm']
            demand += source['eto_mm']*crop_coefficient(age)
        prediction = states.sum(axis=1) if family == 'layered' else states
        output.append({'timestamp':stamp.isoformat(),'date':stamp.date().isoformat(),
            'cutoff':issue.isoformat(),'anchor_timestamp':anchor_stamp.isoformat(),
            'anchor_arrival':(datetime.fromisoformat(anchor['arrival_timestamp'])+timedelta(days=delay)).isoformat(),
            'observed_storage_mm':target['storage_mm'],'observed_layers_mm':target['layers_mm'],
            'predictions_mm':prediction.tolist(),'predicted_layers_mm':states.tolist() if family=='layered' else None,
            'persistence_mm':anchor['storage_mm'],'persistence_layers_mm':anchor['layers_mm'],
            'anchor_above_literature_saturation':bool(np.any(np.array(anchor['layers_mm'])>soil[2])),
            'supply_mm':supply,'potential_kc_eto_mm':demand,'et_mm':et.tolist(),'drainage_mm':drainage.tolist(),
            'max_residual_mm':residual.tolist(),'duration_hours':(issue-floor_quarter(anchor_stamp)).total_seconds()/3600})
        past.append(target)
    return output,excluded
