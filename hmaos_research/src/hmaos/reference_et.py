"""FAO-56 hourly short-grass Penman-Monteith evaluated over 15-minute periods.

No coefficient is fitted to soil-water outcomes. Night cloudiness uses the last
available daylight ratio, never future daylight. Negative reference ET is zero.
"""
from datetime import timedelta
import math


def vapor_pressure(t):
    return .6108*math.exp(17.27*t/(t+237.3))


def hourly_eto(end,solar_w_m2,rh_percent,temp_c,wind_m_s,pressure_kpa,*,cloud_ratio=.75,latitude=35.186714,longitude_west=102.094189,elevation=1170.,hours=.25,time_meridian_west=90.):
    if not 0<hours<=1:
        raise ValueError('Subhourly or hourly interval required')
    if not all(math.isfinite(x) for x in (solar_w_m2,rh_percent,temp_c,wind_m_s,pressure_kpa)):
        raise ValueError('Finite observed station forcing required')
    if solar_w_m2<0 or not 0<=rh_percent<=100 or not -80<temp_c<60 or wind_m_s<0 or not 40<pressure_kpa<120:
        raise ValueError('Invalid station forcing')
    start=end-timedelta(hours=hours);middle=start+timedelta(hours=hours/2)
    j=middle.timetuple().tm_yday
    latitude=math.radians(latitude)
    dr=1+.033*math.cos(2*math.pi*j/365)
    decl=.409*math.sin(2*math.pi*j/365-1.39)
    sunset=math.acos(max(-1.,min(1.,-math.tan(latitude)*math.tan(decl))))
    b=2*math.pi*(j-81)/364
    seasonal=.1645*math.sin(2*b)-.1255*math.cos(b)-.025*math.sin(b)
    hour=middle.hour+middle.minute/60+middle.second/3600
    omega=math.pi/12*(hour+.06667*(time_meridian_west-longitude_west)+seasonal-12)
    left=max(-sunset,min(sunset,omega-math.pi*hours/24))
    right=max(-sunset,min(sunset,omega+math.pi*hours/24))
    ra=max(0.,12*60/math.pi*.0820*dr*((right-left)*math.sin(latitude)*math.sin(decl)
                                  +math.cos(latitude)*math.cos(decl)*(math.sin(right)-math.sin(left))))
    clear=(.75+2e-5*elevation)*ra
    solar=solar_w_m2*3600*hours/1e6
    ratio=min(1.,max(.3,solar/clear)) if clear>.12*hours else cloud_ratio
    es=vapor_pressure(temp_c);ea=es*rh_percent/100
    delta=4098*es/(temp_c+237.3)**2;gamma=.000665*pressure_kpa
    longwave=4.903e-9/24*hours*(temp_c+273.16)**4*(.34-.14*math.sqrt(ea))*(1.35*ratio-.35)
    net=.77*solar-longwave
    heat=(.1 if ra>0 else .5)*net
    eto=(.408*delta*(net-heat)+gamma*37*hours/(temp_c+273)*wind_m_s*(es-ea))/(delta+gamma*(1+.34*wind_m_s))
    return {'eto_mm':max(0.,eto),'cloud_ratio':ratio,'solar_mj_m2':solar,
            'net_radiation_mj_m2':net,'extraterrestrial_mj_m2':ra,
            'next_cloud_ratio':ratio if clear>.12*hours and sunset-.79<=omega<=sunset-.52 else cloud_ratio}
