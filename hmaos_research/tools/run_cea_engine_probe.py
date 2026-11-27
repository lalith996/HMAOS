"""Run the upstream WOFOST SNOMIN example and action-response checks.

Demonstration only: example inputs have no independently verified organic-field
calibration. This is NOT an efficacy experiment or an untouched validation.
"""
from pathlib import Path
import sys,json,math,copy,time,hashlib
B=Path(__file__).resolve().parents[1];D=B/'data/raw/cea_twin_20261026/pcse_example';O=B/'output/cea_twin_20261026';O.mkdir(parents=True,exist_ok=True)
import numpy as np
from pcse.input import YAMLCropDataProvider,YAMLAgroManagementReader,ExcelWeatherDataProvider,WOFOST81SiteDataProvider_SNOMIN
from pcse.base import ParameterProvider
from pcse.models import Wofost81_NWLP_MLWB_SNOMIN

def soil():
 # Parameter values from the pinned upstream notebook, not measurements of a new farm.
 thickness=[25.,15.,20.,60.];cn=[17.,25.,25.,25.];som=[.05,.02,.01,0.];rho=[1.375,1.576,1.633,1.672];ph=[4.8,4.5,4.5,4.7]
 alpha=[.02164487,.01608317,.01608317,.01598691];ks=[83.24163508,22.76175599,22.76175599,22.32215442];lam=[7.20207718,2.43966226,2.43966226,2.8679672];ns=[1.34877009,1.52441823,1.52441823,2.16275113];tr=[.02,.02,.02,.01];ts=[.43387803,.3870639,.3870639,.36584689]
 pfs=[-1.,1.,1.3,1.7,2.,2.3,2.4,2.7,3.,3.3,3.7,4.,4.2,6.];layers=[]
 for i in range(4):
  sm=[];cond=[]
  for pf in pfs:
   ah=alpha[i]*10**pf;m=1-1/ns[i];h1=(1+ah**ns[i])**m;h2=ah**(ns[i]-1)
   sm.extend([pf,round(tr[i]+(ts[i]-tr[i])/(1+ah**ns[i])**m,4)])
   cond.extend([pf,round(math.log10(ks[i]*(h1-h2)**2/(1+ah**ns[i])**(m*(lam[i]+2))),4)])
  layers.append(dict(Thickness=thickness[i],CNRatioSOMI=cn[i],CRAIRC=.09,FSOMI=som[i],RHOD=rho[i],Soil_pH=ph[i],SMfromPF=sm,CONDfromPF=cond))
 sub=copy.deepcopy(layers[-1]);sub['CONDfromPF']=layers[-2]['CONDfromPF'] # preserve exact upstream example convention
 return dict(RDMSOL=sum(thickness),SoilProfileDescription=dict(PFWiltingPoint=4.2,PFFieldCapacity=2.,SurfaceConductivity=75.,GroundWater=False,SoilLayers=layers,SubSoilType=sub))

def factory(mode='upstream',notinf=1.):
 crop=YAMLCropDataProvider(fpath=str(D/'input/crop'))
 site=WOFOST81SiteDataProvider_SNOMIN(A0SOM=24.,CNRatioBio=9.,CO2=400.,FASDIS=.5,IFUNRN=0,KDENIT_REF=.06,KNIT_REF=1.,KSORP=.0005,MRCDIS=.001,NH4ConcR=1.,NH4I=[5.,0.,0.,0.],NO3ConcR=4.,NO3I=[30.,0.,0.,0.],NOTINF=notinf,WFPS_CRIT=.8,SMLIM=.31,SSI=0.,SSMAX=0.,WAV=30.)
 agro=YAMLAgroManagementReader(str(D/'input/agro/example_agro.yaml'))
 if mode!='upstream':
  for campaign in agro:
   for start,v in campaign.items():
    if not v:continue
    v['TimedEvents']=[e for e in v.get('TimedEvents',[]) if e['event_signal']=='irrigate' and mode!='organic_closed_loop']
    if mode in ('organic_probe','organic_closed_loop'):
     import datetime
     v['TimedEvents'].append(dict(event_signal='apply_n_snomin',name='Constructed organic amendment software probe',comment='Assumed properties; not a field treatment',events_table=[{datetime.date(2020,4,20):dict(amount=5000.,application_depth=25.,cnratio=15.,initial_age=2.,f_NH4N=.002,f_NO3N=0.,f_orgmat=.3)}]))
 return Wofost81_NWLP_MLWB_SNOMIN(ParameterProvider(sitedata=site,soildata=soil(),cropdata=crop),ExcelWeatherDataProvider(str(D/'input/weather/example_weather.xlsx')),agro)

def clean(x):
 if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
 if isinstance(x,(list,tuple,np.ndarray)):return [clean(v) for v in x]
 if hasattr(x,'isoformat'):return x.isoformat()
 if isinstance(x,np.generic):return x.item()
 return x

def main():
 import pcse
 report=dict(status='engineering_demonstration_only',engine='Wofost81_NWLP_MLWB_SNOMIN',pcse_version=pcse.__version__,field_validated=False,organic_certification=False,scenarios={})
 for mode in ['upstream','no_amendment','organic_probe']:
  start=time.perf_counter();m=factory(mode);m.run_till_terminate();daily=clean(m.get_output());summary=clean(m.get_summary_output());terminal=clean(m.get_terminal_output())
  (O/(mode+'_daily.json')).write_text(json.dumps(daily,indent=2,allow_nan=False))
  report['scenarios'][mode]=dict(days=len(daily),summary=summary,terminal=terminal,seconds=time.perf_counter()-start)
  print(mode,len(daily),summary,flush=True)
 report['source_sha256']={str(p.relative_to(B)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),D/'input/agro/example_agro.yaml',D/'input/crop/potato.yaml',D/'input/weather/example_weather.xlsx']}
 (O/'engine_probe.json').write_text(json.dumps(report,indent=2,allow_nan=False))
if __name__=='__main__':main()
