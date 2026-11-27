"""Metadata and independent hydraulic-input inspection; never read VWC targets."""
from collections import Counter, defaultdict
from datetime import date, datetime
import math
import re
from openpyxl import load_workbook


def finite(value):
    return (not isinstance(value, bool) and isinstance(value, (int, float))
            and math.isfinite(value))


def covered(intervals, bottom):
    """Do complete independent soil horizons cover the proposed target depth?"""
    end=0.
    for top,lower in sorted(intervals):
        if top>end+1e-9:return False
        end=max(end,lower)
        if end>=bottom:return True
    return False


def corncap_hydraulic_metadata(path, required_bottom_cm=160):
    workbook=load_workbook(path,read_only=True,data_only=True)
    groups=defaultdict(set);counts=defaultdict(Counter);parameters=[]
    try:
        # Only the independent hydraulic-property sheet is iterated.
        sheet=workbook['Soil'];header=next(sheet.values)
        names=('uniqueid','plotid','depth','year','sampledate','SOIL01','SOIL31','SOIL32')
        positions=[header.index(k) for k in names]
        for row in sheet.iter_rows(min_row=2,values_only=True):
            site,plot,depth,year,sampled,bulk,fc,wp=(row[i] for i in positions)
            if not isinstance(year,(int,float)) or not isinstance(site,str):continue
            counts[site]['parameter_rows']+=1
            if not all(finite(v) for v in (bulk,fc,wp)):
                counts[site]['missing_independent_hydraulic_inputs']+=1;continue
            # Mineral particle density is a declared estimate, not measured SAT.
            sat=1-bulk/2.65
            if not 0<=wp<fc<sat<1:
                counts[site]['invalid_or_inconsistent_hydraulic_bounds']+=1;continue
            edges=re.findall(r'\d+(?:\.\d+)?',str(depth))
            if len(edges)!=2 or not float(edges[0])<float(edges[1]):
                counts[site]['unresolved_depth_support']+=1;continue
            top,bottom=map(float,edges);key=(site,str(plot),int(year))
            groups[key].add((top,bottom));counts[site]['valid_parameter_rows']+=1
            parameters.append({'site':site,'plot':str(plot),'year':int(year),
                'sampledate':sampled.isoformat() if isinstance(sampled,(date,datetime)) else str(sampled),
                'top_cm':top,'bottom_cm':bottom,'field_capacity_vwc_at_33kpa':fc,
                'wilting_vwc_at_1500kpa':wp,'bulk_density_g_cm3':bulk,
                'estimated_porosity_vwc':sat,'porosity_is_measured_saturation':False})
    finally:workbook.close()
    sites={}
    for site in sorted(counts):
        profiles={k:v for k,v in groups.items() if k[0]==site}
        complete=sum(covered(v,required_bottom_cm) for v in profiles.values())
        sites[site]={**dict(counts[site]),'plot_years_with_valid_horizons':len(profiles),
            'plot_years_supported_to_required_depth':complete,
            'plot_years_supported_to_60cm':sum(covered(v,60) for v in profiles.values()),
            'deepest_valid_parameter_cm':max((b for v in profiles.values() for _,b in v),default=None),
            'primary_depth_eligible':bool(complete)}
    return {'status':'independent_parameter_metadata_only','required_profile_bottom_cm':required_bottom_cm,
            'numeric_sensor_vwc_targets_read':False,'measured_et_or_harvest_targets_read':False,
            'sat_method':'estimated porosity = 1 - measured bulk density / assumed mineral particle density 2.65 g/cm3',
            'sites':sites,'parameter_records':parameters}
