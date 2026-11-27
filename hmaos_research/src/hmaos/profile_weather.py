"""Pressure-aware archive adapter with a declared FAO altitude approximation."""
from collections import Counter
from datetime import datetime
import math
from openpyxl import load_workbook
from .bushland_maize_sources import numeric
from .reference_et import hourly_eto


def altitude_pressure(elevation_m):
    if not math.isfinite(elevation_m) or not 0 <= elevation_m < 9000:
        raise ValueError('Documented terrestrial elevation required')
    return 101.3*((293-.0065*elevation_m)/293)**5.26


def station_weather(path,year):
    w=load_workbook(path,read_only=True,data_only=True)
    matches=[s for s in w if s.title in (f'{year} 15-min weather',f'{year} 15-minute weather')]
    if len(matches)!=1:raise ValueError('Unique documented quarter-hour weather sheet required')
    s=matches[0];header=next(s.values)
    columns=[header.index(k) for k in ('Solar irradiance in W/m2','RH in %','Air temperature in °C','Wind speed in m/s','Air pressure in kPa')]
    pressure=altitude_pressure(1170.);out={};counts=Counter();cloud=.75;last=None
    for r in s.iter_rows(min_row=2,values_only=True):
        end=r[0]
        if not isinstance(end,datetime):continue
        if last is not None and end<=last:raise ValueError('Unsorted/duplicate weather interval')
        last=end
        values=[numeric(r[c]) for c in columns]
        if values[-1] is None:
            values[-1]=pressure;counts['altitude_approximated_pressure_intervals']+=1
        else:counts['recorded_pressure_intervals']+=1
        if any(v is None for v in values):
            out[end]=None;counts['missing_other_weather_intervals']+=1;continue
        if values[0]<0:counts['negative_solar_clipped']+=1;values[0]=0.
        try:result=hourly_eto(end,*values,cloud_ratio=cloud)
        except ValueError:
            out[end]=None;counts['invalid_weather_intervals']+=1;continue
        cloud=result['next_cloud_ratio'];out[end]=result['eto_mm'];counts['valid_station_intervals']+=1
    w.close()
    return out,{**dict(counts),'altitude_pressure_kpa':pressure,'elevation_m':1170,
        'estimated_pressure_is_measured':False,'pressure_method':'FAO56 equation 7 only when pressure missing'}
