"""Generate report metrics and figures exclusively from saved artifacts."""
from pathlib import Path
import json,csv,hashlib,re
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import FancyBboxPatch,Rectangle
from datetime import date
B=Path(__file__).resolve().parents[1];O=B/'output/cea_twin_20261026';F=O/'figures';F.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':210})
COL=['#176B73','#C77830','#4B4C90'];LABEL={'upstream':'Upstream schedule','no_amendment':'No added amendment','organic_probe':'Constructed organic input','capped_rule':'Capped rule','local_genai':'GenAI before repair','local_genai_guarded':'GenAI with threshold guard'}
engine=json.loads((O/'engine_probe.json').read_text());audit=json.loads((O/'iowa_input_audit.json').read_text());llm=json.loads((O/'local_genai_probe.json').read_text());loop=json.loads((O/'closed_loop_demo.json').read_text());guard=json.loads((O/'closed_loop_guarded_development.json').read_text())
loops={**loop['arms'],**guard['arms']}
metrics={'scope':'engineering and development evidence only; no independent agronomic validation', 'engine':[], 'closed_loop':[], 'input_audit':{k:audit[k] for k in ['recorded_operations','excel_year_conflicts','single_date_interpretations','unresolved_strings','systems']}, 'local_genai_fixtures':[], 'sources':{}}
for name,r in engine['scenarios'].items():
 s=r['summary'][0];t=r['terminal'];metrics['engine'].append(dict(scenario=name,days=r['days'],storage_dry_matter_kg_ha=s['TWSO'],crop_n_uptake_kg_ha=s['NuptakeTotal'],transpiration_mm=s['CTRAT']*10,irrigation_mm=t['TOTIRR']*10,rainfall_mm=t['RAINT']*10,runoff_mm=t['TSR']*10))
for name,r in loops.items():
 violations=sum((t['executed_action']=='irrigate_20_mm') != (t['snapshot']['soil_profile_0_60cm_vwc']<.24 and t['snapshot']['remaining_irrigation_mm']>=20) for t in r['trace'])
 wet=sum(t['irrigation_mm']>0 and t['snapshot']['soil_profile_0_60cm_vwc']>=.24 for t in r['trace'])
 metrics['closed_loop'].append(dict(arm=name,decisions=r['decisions'],storage_dry_matter_kg_ha=r['summary'][0]['TWSO'],irrigation_mm=r['delivered_irrigation_mm'],rejected_proposals=r['rejected_proposals'],threshold_contract_disagreements=violations,above_threshold_irrigations=wet,ledger_reconciles=r['ledger_reconciles'],seconds=r['seconds']))
for r in llm['cases']:
 metrics['local_genai_fixtures'].append({k:r[k] for k in ['name','proposal','guard_accepted','rejection','seconds']})
tests=(O/'test_suite.log').read_text();m=re.search(r'Ran (\d+) tests in ([\d.]+)s',tests);metrics['tests']=dict(count=int(m[1]),seconds=float(m[2]),passed=tests.rstrip().endswith('OK'))
legacy=list(csv.DictReader((B/'output/sat_flux_20261022/tables/reserved_metrics.csv').open()))
metrics['legacy_results']=[r for r in legacy if r['method'] in ['flux_online_10_45','persistence','request_on_abstain','request_if_abstain','cost']]
# Every old run retains its exact original source snapshot after the repair.
archive={hashlib.sha256(p.read_bytes()).hexdigest():str(p.relative_to(B)) for p in [O/'closed_loop_v1_source.py',O/'twin_policy_v1_source.py']}
metrics['source_resolution']=[]
for name in ['engine_probe.json','local_genai_probe.json','closed_loop_demo.json','closed_loop_guarded_development.json']:
 r=json.loads((O/name).read_text())
 for path,expected in r.get('source_sha256',{}).items():
  current=hashlib.sha256((B/path).read_bytes()).hexdigest()
  resolved=path if current==expected else archive.get(expected)
  if resolved is None:raise RuntimeError('Unresolved source version: '+path+' in '+name)
  metrics['source_resolution'].append(dict(run=name,source=path,sha256=expected,resolved_as=resolved))
for p in [O/'engine_probe.json',O/'iowa_input_audit.json',O/'local_genai_probe.json',O/'closed_loop_demo.json',O/'closed_loop_guarded_development.json',O/'test_suite.log',B/'output/sat_flux_20261022/tables/reserved_metrics.csv']:
 metrics['sources'][str(p.relative_to(B))]=hashlib.sha256(p.read_bytes()).hexdigest()
(O/'verified_results.json').write_text(json.dumps(metrics,indent=2))
for key in ['engine','closed_loop']:
 rows=metrics[key]
 with (O/(key+'_results.csv')).open('w') as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)

def save(fig,name):
 fig.savefig(F/(name+'.png'),bbox_inches='tight');fig.savefig(F/(name+'.svg'),bbox_inches='tight');plt.close(fig)

def box(ax,x,y,w,h,text,planned=False):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.015',edgecolor='#4B4C50',facecolor='#F2F5F5' if not planned else '#FAF4EB',linestyle='--' if planned else '-',linewidth=1.3))
 ax.text(x+w/2,y+h/2,text,ha='center',va='center',fontsize=10)

def arrow(ax,x,y,xx,yy):
 ax.annotate('',xy=(xx,yy),xytext=(x,y),arrowprops=dict(arrowstyle='->',color='#364A50',lw=1.3))

fig,ax=plt.subplots(figsize=(10,6.2));ax.set(xlim=(0,10),ylim=(0,6));ax.axis('off')
box(ax,.15,4.65,2.55,1.05,'Pinned inputs\nWeather • crop • soil\nDemo properties only')
box(ax,3.35,4.65,3.1,1.05,'WOFOST 8.1 + SNOMIN\nCrop and layered soil\nDaily simulation')
box(ax,7.1,4.65,2.7,1.05,'Dated state snapshot\nSimulated observations\nNo future weather exposed')
arrow(ax,2.7,5.17,3.35,5.17);arrow(ax,6.45,5.17,7.1,5.17)
box(ax,7.1,2.7,2.7,1.1,'Decision alternatives\nCapped rule or local Qwen\n17 weekly opportunities')
box(ax,3.35,2.7,3.1,1.1,'Action guard and ledger\nIDs • evidence age • budgets\nOptional threshold guard')
box(ax,.15,2.7,2.55,1.1,'Simulation action\nmm converted to cm\nLedger checked at harvest')
arrow(ax,8.45,4.65,8.45,3.8);arrow(ax,7.1,3.25,6.45,3.25);arrow(ax,3.35,3.25,2.7,3.25)
arrow(ax,1.42,3.8,4.1,4.65)
box(ax,.15,.4,3.0,1.3,'Implemented separately\nExact joint maximin selector\nSoftware tests only')
box(ax,3.5,.4,3.0,1.3,'Required before efficacy tests\nCalibrated crop and soil\nIndependent uncertainty',True)
box(ax,6.85,.4,2.95,1.3,'Proposed integration\nRetrieved evidence + GenAI\nBudgeted candidate search',True)
ax.text(5,2.12,'Solid boxes: exercised components       Dashed boxes: unvalidated or proposed',ha='center',fontsize=10)
save(fig,'01_architecture')

fig,ax=plt.subplots(figsize=(9,5));ax.set(xlim=(0,9),ylim=(125,-18));ax.axis('off')
bounds=[0,25,40,60,120];colors=['#D7BE91','#CCAD80','#B49672','#9F866B']
for i,(a,b) in enumerate(zip(bounds,bounds[1:])):
 ax.add_patch(Rectangle((1,a),2,b-a,color=colors[i],ec='white'));ax.text(2,(a+b)/2,f'Layer {i+1}\n{a}–{b} cm',ha='center',va='center',fontsize=10)
 ax.text(3.3,(a+b)/2,f"SOM = {[5,2,1,0][i]}%    bulk density = {[1.375,1.576,1.633,1.672][i]:.3f} g cm⁻³",va='center',fontsize=10)
ax.annotate('',xy=(.65,60),xytext=(.65,0),arrowprops={'arrowstyle':'<->','color':'#176B73','lw':2})
ax.text(.2,30,'Final root depth 60 cm',rotation=90,ha='center',va='center',fontsize=10)
ax.text(4.6,-10,'Example soil profile used by the engine',ha='center',weight='bold')
ax.text(4.6,130,'Upstream demonstration values • Not measurements of the Iowa site',ha='center',fontsize=10)
save(fig,'02_soil_profile')

fig,axs=plt.subplots(2,2,figsize=(10,6.6),sharex=True)
for name,color in zip(['upstream','no_amendment','organic_probe'],COL):
 rows=json.loads((O/(name+'_daily.json')).read_text());dates=[date.fromisoformat(r['day']) for r in rows]
 for ax,var,label,scale in zip(axs.flat,['LAI','WSO','NuptakeTotal','CTRAT'],['Leaf area index','Storage dry matter (Mg ha⁻¹)','Crop N uptake (kg ha⁻¹)','Cumulative transpiration (mm)'],[1,.001,1,10]):
  ax.plot(dates,[r[var]*scale if r[var] is not None else np.nan for r in rows],label=LABEL[name],color=color,lw=1.8);ax.set_ylabel(label);ax.grid(alpha=.2)
  ax.xaxis.set_major_formatter(mdates.DateFormatter('%b'))
fig.legend(*axs[0,0].get_legend_handles_labels(),loc='lower center',ncol=3,fontsize=9);fig.subplots_adjust(bottom=.15,hspace=.22,wspace=.25)
save(fig,'03_engine_dynamics')

fig,axs=plt.subplots(3,1,figsize=(10,7),sharex=True)
for (name,r),color in zip(loops.items(),COL):
 rows=json.loads((O/(name+'_closed_loop_daily.json')).read_text());ds=[date.fromisoformat(r['day']) for r in rows]
 sm=[sum(x*w for x,w in zip(r['SM'][:3],[25,15,20]))/60 for r in rows]
 axs[0].plot(ds,sm,label=LABEL[name],color=color,lw=1.6)
 trace=r['trace'];dd=[date.fromisoformat(t['rate_date']) for t in trace];cum=np.cumsum([t['irrigation_mm'] for t in trace]);axs[1].step(dd,cum,where='post',color=color,lw=1.7)
 axs[2].plot(ds,[x['WSO']/1000 if x['WSO'] is not None else np.nan for x in rows],color=color,lw=1.6)
axs[0].axhline(.24,color='#777777',ls=':',label='Declared threshold 0.24')
axs[0].set_ylabel('0–60 cm water content\n(m³ m⁻³)');axs[1].set_ylabel('Cumulative applied\nirrigation (mm)');axs[2].set_ylabel('Storage dry matter\n(Mg ha⁻¹)')
for ax in axs:ax.grid(alpha=.2);ax.xaxis.set_major_formatter(mdates.DateFormatter('%b'))
fig.legend(*axs[0].get_legend_handles_labels(),loc='lower center',ncol=2,fontsize=9);fig.subplots_adjust(bottom=.14,hspace=.18)
save(fig,'04_closed_loop')

fig,axs=plt.subplots(1,2,figsize=(10,4),gridspec_kw={'width_ratios':[1.5,1]})
names=list(audit['systems']);vals=list(audit['systems'].values());axs[0].barh(names[::-1],vals[::-1],color=COL[0]);axs[0].set_xlabel('Recorded operation cells')
for i,v in enumerate(vals[::-1]):axs[0].text(v+.8,i,str(v),va='center')
axs[0].set_xlim(0,max(vals)+10)
axs[1].bar(['Header year +\nmonth and day','Unresolved\nstring'],[audit['single_date_interpretations'],audit['unresolved_strings']],color=[COL[0],COL[1]]);axs[1].set_ylabel('Operation cells')
for i,v in enumerate([audit['single_date_interpretations'],audit['unresolved_strings']]):axs[1].text(i,v+3,str(v),ha='center')
axs[1].set_ylim(0,165);fig.tight_layout();save(fig,'05_input_audit')

fig,axs=plt.subplots(1,2,figsize=(10,4),sharey=True)
for ax,exp in zip(axs,['2023_F013B4_CO_IRATE','2023_F013B4_CO_TILL']):
 rr=[next(r for r in legacy if r['experiment']==exp and r['method']==m) for m in ['flux_online_10_45','cost','persistence']]
 ax.bar(['Frozen\ncandidate','Cost policy','Persistence'],[float(r['loss_per_decision']) for r in rr],color=[COL[1],COL[0],COL[2]])
 for i,r in enumerate(rr):ax.text(i,float(r['loss_per_decision'])+.006,f"{float(r['loss_per_decision']):.3f}",ha='center')
 ax.set_title(exp.split('_')[-1]+' • 2023');ax.set_ylim(0,.25);ax.set_ylabel('Frozen composite loss per decision');ax.grid(axis='y',alpha=.2)
fig.tight_layout();save(fig,'06_legacy_negative_results')

fig,ax=plt.subplots(figsize=(10,4.8));ax.set(xlim=(0,10),ylim=(0,5));ax.axis('off')
steps=[('1  Input feasibility','Dates • units • profiles\nManagement and crop mapping'),('2  Model validation','Development calibration\nHeld-out measured trajectories'),('3  Freeze method','Metrics • baselines • budgets\nDisjoint site-season identifiers'),('4  Evaluate once','Paired policies • ablations\nFailures and clustered uncertainty')]
for i,(title,body) in enumerate(steps):
 y=3.7-i*1.08;box(ax,1,y,8,.82,title+'\n'+body,planned=i>0)
 if i<3:arrow(ax,5,y,5,y-.24)
ax.text(5,.05,'Current stage: input feasibility and engineering • No fresh target outcomes opened',ha='center',fontsize=10)
save(fig,'07_validation_gates')

# Record figure inputs; rendered results are never manually substituted.
manifest={'metrics_file':'verified_results.json','figures':[p.name for p in sorted(F.glob('*.png'))], 'generation_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
(O/'figure_manifest.json').write_text(json.dumps(manifest,indent=2));print(json.dumps(metrics['closed_loop'],indent=2));print('Figures:',len(manifest['figures']))
