"""Build the IPA manuscript data, tables, figures and reference audits from saved evidence.
Run with the research environment. No raw reserved labels are opened.
"""
from pathlib import Path
import json, re, hashlib, csv, textwrap, subprocess
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/ipa_manuscript'; FIG=OUT/'figures'; FIG.mkdir(parents=True,exist_ok=True)
FILES={}; CLAIMS=[]
def read(rel):
 p=ROOT/rel; FILES[rel]=hashlib.sha256(p.read_bytes()).hexdigest();return json.loads(p.read_text())
E=read('results/evidence_replay/report.json'); B=read('results/selective_advice/report.json'); C=read('results/online_reliability/report.json')
W=read('results/soil_water_repair/report.json'); T=read('results/bushland_maize/report.json'); R=read('results/external_retrieval/report.json')
P=read('results/profile_water/report.json'); M=read('results/replacement_site/report.json'); Y=read('results/crop_repair/report.json'); A=read('results/adaptive_repair/external_report.json')
CASES=read('results/external_retrieval/case_scores.json')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.titlesize':12,'axes.labelsize':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none','savefig.facecolor':'white'})
BLUE='#236b8e'; GREEN='#26856f'; RED='#b9534c'; GOLD='#c7942e'; GREY='#7d8793'; LIGHT='#eef3f7'
TABLES={}; FIGURES={}
def fmt(x,n=2):return 'Undefined' if x is None else f'{x:,.{n}f}'
def percent(x,n=2):return fmt(100*x,n)
def table(k,title,headers,rows,note,source):
 TABLES[str(k)]={'title':title,'headers':headers,'rows':[[str(x) for x in row] for row in rows],'note':note,'source':source}
 for i,row in enumerate(rows):
  for j,v in enumerate(row):CLAIMS.append({'artifact':f'Table {k}','row':i+1,'column':headers[j],'value':str(v),'source':source})
def save(k,fig,caption,source):
 fig.savefig(FIG/f'Figure_{k}.png',dpi=300,bbox_inches='tight');fig.savefig(FIG/f'Figure_{k}.svg',bbox_inches='tight');plt.close(fig)
 FIGURES[str(k)]={'path':str((FIG/f'Figure_{k}.png').relative_to(OUT)),'caption':caption,'source':source}
def box(ax,x,y,w,h,label,color=LIGHT,fontsize=10):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.015',facecolor=color,edgecolor='#b3c1cc',linewidth=1))
 ax.text(x+w/2,y+h/2,label,ha='center',va='center',fontsize=fontsize,wrap=True)
def arrow(ax,x1,y1,x2,y2):ax.annotate('',xy=(x2,y2),xytext=(x1,y1),arrowprops={'arrowstyle':'->','color':GREY,'lw':1.7})
# Tables: source-derived metric values and explicit methodological assumptions.
table(1,'Public source archives and measurement support',['Archive / identifier','Records used','Support and unit','Evaluation role'],[
 ['Colorado maize / 10.15482/USDA.ADC/1254006; 1439968','2009–2013 selected experiments','Treatment/plot; deficit mm, yield kg ha⁻¹','Contract, conditional water/crop tests'],
 ['Colorado sunflower / 10.15482/USDA.ADC/28586066.v2','2014–2016','Treatment-series water balance; mm','Contract replay'],
 ['Bushland / 10.15482/USDA.ADC/1526332; 1528081','Sunflower 2009/2011; maize 2016/2018','Lysimeter/tube; depth profiles, mm','Contract and failed legacy transfer'],
 ['Flanders / 10.48804/FQAAAM','2021–2023','15-cm daily VWC; m³ m⁻³','Development, calibration and held-out prediction'],
 ['Cook Farm / 10.15482/USDA.ADC/1349683','2014/2015; April–October','30-cm channel; one farm, 42 locations','External online reliability'],
 ['Processing tomato / 10.5281/zenodo.17598316','2023','20-cm sensors; seven points, one farm','Auxiliary predictive/allocation diagnostics'],
 ['Corn CAP / 10.15482/USDA.ADC/1411953','2011–2015 source metadata','Plot-year soil hydraulics and support','Replacement eligibility; numeric targets unread'],
 ['AgriAdviceQA / 10.3233/FAIA260518','100 questions; 98 eligible','Author-reference ID; chunk positions','External retrieval benchmark']],
 'DOI suffixes in abbreviated cells share their printed DOI prefix. Public records do not constitute HMAOS intervention data.', 'source_records/*.json; results/*/report.json')
import sys
sys.path.insert(0,str(ROOT/'src'))
from hmaos.agents import AGENTS
table(2,'Six-layer role roster and research status',['Layer','Role','Configured status','Required evidence'],[(s.layer,s.name,'Operational flag' if s.operational else 'Unavailable',', '.join(s.required_inputs)) for s in AGENTS],
 'Six configured roles; flags do not establish independent execution or validation. Required inputs are implementation contracts.','src/hmaos/agents.py::AGENTS')
table(3,'Metric definitions and denominators',['Measure','Definition','Denominator / unit','Interpretation limit'],[
 ['Advice coverage','Issued / all evaluation cases','All dates; fraction','Zero-water advice counts; abstention distinct'],
 ['Contract-supported issuance','Issued and satisfies contract','Case count','Software admissibility, not agronomic correctness'],
 ['Prediction risk','Count(|prediction−target| > 0.03) / scored issued','Issued with measured target; fraction','Undefined without scored issuance'],
 ['MAE / RMSE','Mean absolute / root mean squared target error','Matched targets; VWC or mm','Conditional on source and measurement support'],
 ['Empirical interval coverage','Measured target within forecast interval','Matched interval targets; fraction','No distribution-free guarantee claimed'],
 ['Cap violations','Approved/requested quantity exceeds defined permission','Decision count','Permissions are not delivered-water savings'],
 ['Author-document Hit@k','Reference parent ID appears in first k chunks','98 eligible questions; fraction','Chunk ranks; one non-exhaustive source ID'],
 ['Reciprocal rank @5','1/r for first reference-ID chunk r ≤ 5; else 0','98 eligible questions; mean','Not answer faithfulness or farm relevance']],
 'Intervals use the dependence unit documented for each experiment.','docs/*_PROTOCOL.md; results/external_retrieval/report.json')
table(4,'Evaluation sequence and evidence consumption',['Component','Fitting / selection','Evaluation','Current evidence status'],[
 ['Contract replay','Declared input rules','52 source series / 7,360 cases','Inspected; conformance study'],
 ['Belgian prediction','Non-Herent 2021; calibration 2022','Non-Herent 2023; Herent 2021–2023','Inspected; consumed for revisions'],
 ['Cook online gates','Fixed rule; causal arrived errors','2014/2015 external archive','Inspected; one farm, prequential adaptation'],
 ['Single reservoir','Colorado 2011–2013','Colorado 2009/2010 then Texas 2016/2018','Inspected; transfer failure retained'],
 ['160-cm profile model','Consumed Texas 2016/2018','2013; 1994 preflight','No eligible accuracy; 1994 VWC uninspected'],
 ['Replacement hydraulics','Source metadata only','Corn CAP depth/timing requirements','Numeric candidate outcomes uninspected'],
 ['External retrieval','Fixed corpus, tokens and parameters','98 author-linked questions','Frozen before labels; now consumed']],
 'Internal repository freezes are traceability records, not external preregistration. Source/code SHA-256 values are included in the bundle.','results/*/freeze_manifest.json; results/replacement_site/report.json')
names={'hmaos':'HMAOS','same_rule_same_gate':'Same rule + same gate','capped_rule_without_gate':'Capped rule, no gate','fixed_schedule':'Fixed schedule'}
table(5,'Contract replay with matched resource permissions',['Method','Issued / coverage %','Supported','Abstained','Unsupported','Cap violations'],[[names[k],f"{v['supported_decisions']+v['unsupported_decisions']:,} / {percent(v['advice_coverage'])}",v['supported_decisions'],v['correct_abstentions'],v['unsupported_decisions'],v['cap_violations']] for k,v in E['summary'].items() if k in names],
 '7,360 cases; 1,453 contract-sufficient and 5,907 insufficient. Both gated paths have zero unwarranted abstentions. HMAOS equals the equally gated rule.','results/evidence_replay/report.json#/summary')
table(6,'Contract sufficiency by site, crop and year',['Site / crop-year','Cases','Sufficient','Coverage %'],[[k.replace(':',' / '),v['hmaos']['cases'],v['hmaos']['sufficient_cases'],percent(v['hmaos']['advice_coverage'])] for k,v in E['by_site_year'].items()],
 'A source series is not an independent farm. Texas demand uses previous measured lysimeter ET.','results/evidence_replay/report.json#/by_site_year')
bm=B['results']['all_test:delay_0']['methods'];method_names={'age_1':'Age ≤1 day','age_3':'Age ≤3 days','age_7':'Age ≤7 days','age_calibrated':'Age-bin calibrated','combined':'Combined gate','hmaos_combined':'HMAOS combined','no_gate':'No gate','uncertainty_only':'Uncertainty only'}
table(7,'Belgian nominal selective issuance on held-out partitions',['Policy','Issued','Scored','All-date coverage %','Risk %','MAE VWC'],[[method_names[k],v['issued'],v['scored_issued'],percent(v['coverage_all_dates']),fmt(None if v['risk'] is None else 100*v['risk']),fmt(v['mae_vwc'],5)] for k,v in bm.items()],
 '1,697 dates; 891 measured targets. Risk event >0.03 m³ m⁻³; policy errors have different selected denominators. Zero issuance has undefined risk. Ridge/persistence/trend comparison uses 877 matched targets.','results/selective_advice/report.json#/results/all_test:delay_0/methods')
onames={'no_gate':'No gate','age_1':'Age ≤1 day','online_error':'Online error','online_age':'Online age','online_age_bin':'Online age-bin','hmaos_online_age':'HMAOS online age'}
table(8,'Cook Farm nominal quality-rule sensitivity',['Quality / policy','Issued','Scored','All-date coverage %','Risk %'],[[f'{quality} / {label}',data[k]['issued'],data[k]['scored_issued'],percent(data[k]['coverage_all_dates']),percent(data[k]['risk'])] for quality,data in [('Primary',C['results']['delay_0']),('Advisory',C['advisory_sensitivity_results']['delay_0'])] for k,label in onames.items()],
 '17,976 dates. Primary retains 173 targets; advisory retains 15,150. Both interpretations remain visible. Zero observed risk among 29 primary HMAOS targets is not population zero risk.','results/online_reliability/report.json#/results/delay_0; /advisory_sensitivity_results/delay_0')
water_names={'single_fitted':'Selected single','persistence':'Persistence','dual':'Dual coefficient','linear_fitted':'Fitted linear','single_default':'Default single'}
table(9,'Nominal soil-water error for every comparator',['Site / year','Method','Targets','MAE mm','RMSE mm','Bias mm'],[[f'{site} {year}',label,v['targets'],fmt(v['mae_mm'],3),fmt(v['rmse_mm'],3),fmt(v['bias_mm'],3)] for site,d in [('Colorado',W),('Texas legacy',T)] for year,r in d['results'].items() for method,label in water_names.items() for v in [r['nominal']['methods'][method]]],
 'Colorado conditional end-of-day reconstruction and Texas legacy 105-cm operator; no comparison to the new 160-cm model. Rows from the same farm are dependent.','results/soil_water_repair/report.json#/results; results/bushland_maize/report.json#/results')
table(10,'Colorado paired nominal comparisons against selected model',['Year / comparator','Relative MAE change %','Baseline−selected interval mm','Criterion met'],[[f'{year} / {water_names[k]}',percent(v['relative_mae_improvement']), ' to '.join(fmt(z,3) for z in v['baseline_minus_selected_95pct_calendar_block_interval_mm']),str(v['criterion_met'])] for year,r in W['results'].items() for k,v in r['nominal']['comparisons'].items()],
 'Positive change favours selected. Criterion requires ≥10% gain plus a positive lower paired 95% calendar-block bound against every comparator in both years; not achieved.','results/soil_water_repair/report.json#/results/*/nominal/comparisons')
metric_keys=list(R['methods']['bm25']);metric_names=['Hit@1','Hit@3','Hit@5','RR@5']
table(11,'External author-reference retrieval with paired cluster intervals',['Measure','Substring','BM25','Difference','95% difference interval'],[[label,fmt(R['methods']['hmaos_substring'][k],4),fmt(R['methods']['bm25'][k],4),fmt(R['methods']['bm25'][k]-R['methods']['hmaos_substring'][k],4),' to '.join(fmt(z,4) for z in R['bm25_minus_hmaos_cluster_bootstrap_intervals'][k])] for k,label in zip(metric_keys,metric_names)],
 '98 questions / 72 author-document clusters. Chunk ranks; single author-source labels; 2,000 paired cluster draws. Fractions and RR are unitless. No generated-answer or action evaluation.','results/external_retrieval/report.json#/methods; /bm25_minus_hmaos_cluster_bootstrap_intervals')
table(12,'Profile and replacement-data eligibility outcomes',['Candidate','Required support','Observed eligibility','Accuracy status'],[
 ['Bushland 2013','Complete dated 160-cm profiles and full forcing','Pressure absent from required weather input; 0 predictions','No estimate'],
 ['Bushland 1994','Usable observation clock before target inspection','No usable soil-time values in preflight','Numeric VWC unread; no estimate'],
 ['Corn CAP / 30 identifiers','Complete independent 0–160-cm hydraulics','0 eligible site profiles','Metadata-only; numeric outcomes unread'],
 ['Corn CAP shallow alternative','Complete 0–60-cm hydraulic plot-year group','9 sites with ≥1 supported group','New target/protocol required'],
 ['Bulindi alternative','Accessible source and verified support','Source access unavailable in screening','Not scored']],
 'Failed source access does not imply poor data quality. Saturation inferred from bulk density is not measured saturation.','results/profile_water/report.json; results/profile_water_1994/reserved_forcing_preflight.json; results/replacement_site/report.json')
table('A1','Published horizon estimates used for 160-cm geometry',['Horizon cm','Field capacity VWC','Wilting point VWC','Saturation VWC'],[[depth,fc,wp,sat] for depth,fc,wp,sat in zip(['0–15','15–41','41–74','74–112','112–189'],[.280,.280,.267,.248,.244],[.185,.185,.181,.157,.167],[.442,.442,.396,.404,.377])],
 'Anapalli et al. (2016), Table 2. Printed ranges made contiguous by stated rounded-boundary convention. Integrated to 160 cm: FC 414.270 mm; WP 275.400 mm; saturation 646.380 mm.','configs/profile_soil.json; Anapalli et al. 2016 Table 2')
table('A2','External retrieval by benchmark question type',['Type / method','Questions','Hit@1','Hit@3','Hit@5','RR@5'],[[f'{g} / {m}',49]+[fmt(v[k],4) for k in metric_keys] for g,x in R['subgroups'].items() for m,v in x.items()],
 'Descriptive subgroups; no subgroup-tuned parameters.','results/external_retrieval/report.json#/subgroups')
table('A3','Conditional crop model errors by treatment',['Treatment','Plot count','Yield MAE kg ha⁻¹'],[[k,v.get('plots',4),fmt(v['model_mae_kg_ha'],2)] for k,v in Y['by_treatment'].items()],
 '24 plots, one Colorado farm, 2011 held-out experiment. Water MAE 35.381 mm vs persistence 21.707. No HMAOS treatment was applied.','results/crop_repair/report.json#/by_treatment')
# Six methodology diagrams.
fig,ax=plt.subplots(figsize=(9,5.1));ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis('off')
layers=[('Sensing','SoilSensor · WeatherSensor · CropMonitor','YieldPredictor · DeficiencyDetector · AnomalyDetector'),('Field','IrrigationScheduler','NutrientAmender'),('Core planning','No configured roles','CropRecommender · HarvestPlanner · RotationOptimiser'),('Supply','No configured roles','InventoryAgent · ColdChainAgent · LogisticsAgent · QualityAgent'),('Market','No configured roles','DemandTranslator'),('Policy / audit','PolicyAgent · AuditAgent','No unavailable roles')]
for i,(l,active,inactive) in enumerate(layers):
 y=.83-i*.142;box(ax,.01,y,.20,.115,l,fontsize=10);box(ax,.235,y,.735,.115,active+'\n'+inactive,fontsize=9)
ax.text(.235,.985,'First line: configured operational roles | Second line: unavailable roles',fontsize=9,color=BLUE)
save('1',fig,'Six-layer HMAOS research roster. Six operational flags and twelve unavailable roles are shown; configuration does not establish independent agent validation.','src/hmaos/agents.py')
fig,ax=plt.subplots(figsize=(9,4.6));ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis('off')
for x,label in zip([.025,.275,.525,.775],['Dated sources\nunits · support\nsource identity','Evidence gate\narrived before issue\nmissing → abstain','Common predictor\ntransparent request\nshared comparator','Resource approval\npermission caps\nlogged decision']):box(ax,x,.58,.2,.28,label)
for x in [.225,.475,.725]:arrow(ax,x,.72,x+.05,.72)
box(ax,.29,.16,.42,.20,'Separate retrieval experiment\nReference-document recovery only',color='#e5f1ec');arrow(ax,.8,.56,.65,.36)
ax.text(.5,.05,'No actuator connection and no measured intervention outcome',ha='center',color=RED,fontsize=11)
save('2',fig,'Evaluated information pathway and evidence boundaries. Retrieval supplies citations separately; recommendations are not delivered to a farm.','src/hmaos/engine.py; docs/*_PROTOCOL.md')
fig,ax=plt.subplots(figsize=(9,3.4));ax.set_xlim(-.3,4.4);ax.set_ylim(-.6,1.9);ax.axis('off');arrow(ax,0,.6,4.2,.6)
for i,(h,txt) in enumerate([('Observation','Source records measured value'),('Assumed arrival','Next morning + declared delay'),('Decision','Use only arrived past records'),('Target arrival','Score saved forecast; update later')]):
 ax.plot(i,.6,'o',color=BLUE,ms=9);ax.text(i,1.18,h,ha='center',fontsize=11,fontweight='bold');ax.text(i,-.03,textwrap.fill(txt,15),ha='center',va='top',fontsize=10)
ax.text(2,1.72,'Observed < decision; arrived ≤ decision; future targets withheld',ha='center',fontsize=11,color=GREEN)
save('3',fig,'Time contract used for offline evidence and prediction tests. Historical delivery is assumed; added delays are controlled scenarios rather than observed delivery failures.','docs/EVIDENCE_REPLAY_PROTOCOL.md; docs/SELECTIVE_ADVICE_PROTOCOL.md')
fig,ax=plt.subplots(figsize=(9,5.2));ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis('off')
for i,(h,txt,color) in enumerate([('Develop','Inspect development outcomes\nrecord parameters and support',LIGHT),('Freeze','Save protocol, code, source hashes\nmask reserved labels',LIGHT),('Score / review','Report all comparators and exclusions\nkeep failures and equivalence',LIGHT),('Revision','Inspected targets become development\nreserve new independent evidence','#fff0e7')]):
 y=.77-i*.22;box(ax,.13,y,.74,.16,h+'\n'+txt,color=color)
 if i<3:arrow(ax,.5,y,.5,y-.05)
save('4',fig,'Evaluation and revision sequence. Repository freezes are internal traceability records; a revised model requires new reserved evidence.','docs/*_PROTOCOL.md; results/*/freeze_manifest.json')
fig,axes=plt.subplots(1,2,figsize=(9,5.0),gridspec_kw={'width_ratios':[1,2]})
ax=axes[0];edges=[0,15,41,74,112,160];cols=['#e4c591','#d2b385','#c4a076','#b78e64','#a87b55']
for i in range(5):ax.add_patch(Rectangle((0,edges[i]),1,edges[i+1]-edges[i],color=cols[i]));ax.text(.5,(edges[i]+edges[i+1])/2,f'{edges[i]}–{edges[i+1]} cm',ha='center',va='center')
ax.set_ylim(160,0);ax.set_xlim(0,1);ax.set_xticks([]);ax.set_ylabel('Depth (cm)');ax.set_title('Published horizon support')
ax=axes[1]
for i in range(8):
 ax.add_patch(Rectangle((.08,i*20),.30,20,facecolor=LIGHT,edgecolor=GREY));ax.plot(.23,i*20+10,'o',color=BLUE);ax.text(.45,i*20+10,f'Cell {i+1}: centre {i*20+10} cm',va='center')
ax.set_ylim(160,0);ax.set_xlim(0,1.13);ax.set_xticks([]);ax.set_yticks(np.arange(0,161,20));ax.set_title('Eight 20-cm cells; W = 200 Σθ');ax.text(.49,165,'Point values treated as cell means',fontsize=9)
fig.tight_layout();save('5',fig,'Profile-depth measurement operator. Horizon properties are thickness-weighted into 20-cm cells; point-to-cell reconstruction and hydraulic estimates remain assumptions.','configs/profile_soil.json; docs/PROFILE_WATER_PROTOCOL.md')
fig,ax=plt.subplots(figsize=(9,4.7));ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis('off')
box(ax,.025,.68,.27,.22,'Pinned corpus\n3,385 documents\n32,565 chunks');box(ax,.36,.68,.27,.22,'Masked question text\n100 total; 98 eligible\nno answers / source IDs');box(ax,.70,.68,.27,.22,'Two fixed pipelines\nsubstring vs BM25\nsame indexed text')
arrow(ax,.295,.79,.36,.79);arrow(ax,.63,.79,.70,.79);arrow(ax,.835,.68,.835,.42)
box(ax,.70,.20,.27,.22,'Write ranked predictions\nfreeze hashes\nthen unmask source IDs');box(ax,.36,.20,.27,.22,'Chunk-position scores\nHit@1 / 3 / 5; RR@5');box(ax,.025,.20,.27,.22,'Paired cluster intervals\n72 reference-document\ngroups · 2,000 resamples',fontsize=9)
arrow(ax,.70,.31,.63,.31);arrow(ax,.36,.31,.295,.31)
save('6',fig,'External retrieval protocol. Reference IDs are unmasked only after predictions are frozen; parent-ID matches do not establish answer or action quality.','docs/EXTERNAL_RETRIEVAL_RESERVATION.md; results/external_retrieval/report.json')
# Main result plots.
fig,ax=plt.subplots(figsize=(9,4.1));labels=[k.replace('bushland_texas','Texas').replace('colorado_lirf','Colorado').replace(':',' / ') for k in E['by_site_year']];values=[100*v['hmaos']['advice_coverage'] for v in E['by_site_year'].values()]
ax.barh(labels,values,color=[GOLD]*2+[BLUE]*4);ax.invert_yaxis();ax.set_xlim(0,26);ax.set_xlabel('Contract-sufficient advice coverage (% of all cases)')
for i,v in enumerate(values):ax.text(v+.35,i,f'{v:.2f}%',va='center');fig.tight_layout()
save('7',fig,'Contract-sufficient coverage by site/crop-year. Every source group is retained; source series are not independent farms.','results/evidence_replay/report.json#/by_site_year')
fig,ax=plt.subplots(figsize=(9,3.9));ks=list(names);left=np.zeros(4)
for field,label,color in [('supported_decisions','Supported by contract',GREEN),('unsupported_decisions','Unsupported by contract',RED),('correct_abstentions','Contract abstention',GREY)]:
 v=np.array([E['summary'][k][field] for k in ks]);ax.barh([names[k] for k in ks],v,left=left,label=label,color=color);left+=v
ax.set_xlabel('Case count; total 7,360 per method');ax.invert_yaxis();ax.legend(loc='upper center',bbox_to_anchor=(.5,-.18),ncol=3,fontsize=9);fig.tight_layout()
save('8',fig,'Matched contract replay. HMAOS and the equally gated rule are exactly equivalent; unsupported denotes contract failure rather than agronomic error.','results/evidence_replay/report.json#/summary')
fig,axes=plt.subplots(1,3,figsize=(11,3.8),sharey=True)
for ax,delay in zip(axes,[0,1,3]):
 data=B['results'][f'all_test:delay_{delay}']['methods']
 for k,col,marker in [('no_gate',GREY,'s'),('age_1',GOLD,'^'),('age_3',BLUE,'v'),('age_7',GREEN,'D'),('combined',RED,'o')]:
  v=data[k]
  if v['risk'] is None:continue
  ax.scatter(100*v['coverage_all_dates'],100*v['risk'],color=col,marker=marker,s=48,label=method_names[k])
 ax.set_title(f'Extra soil delay: {delay} days');ax.set_xlabel('All-date coverage (%)');ax.set_xlim(0,75);ax.grid(alpha=.15)
axes[0].set_ylabel('Conditional error risk (%)');fig.legend(*axes[0].get_legend_handles_labels(),loc='lower center',ncol=5,fontsize=9);fig.tight_layout(rect=[0,.12,1,1]);save('9',fig,'Belgian frozen risk–coverage operating points. Risk uses scored issued targets. Zero-issuance gates have undefined risk and are omitted from the plotted plane, but retained in Table 7.','results/selective_advice/report.json#/results/all_test:delay_*')
fig,axes=plt.subplots(1,2,figsize=(9,4.2));ax=axes[0];ax.bar(['Conservative\nprimary','Advisory\nsensitivity'],[173,15150],color=[RED,BLUE]);ax.set_ylabel('Retained measured target dates');ax.set_title('Quality convention: 17,976 dates')
ax=axes[1];x=np.arange(3);width=.36
for off,quality,data,color in [(-width/2,'Primary',C['results']['delay_0'],RED),(width/2,'Advisory',C['advisory_sensitivity_results']['delay_0'],BLUE)]:ax.bar(x+off,[100*data[k]['coverage_all_dates'] for k in ['age_1','no_gate','online_age']],width,label=quality,color=color)
ax.set_xticks(x,['Age ≤1','No gate','Online age']);ax.set_ylabel('All-date advice coverage (%)');ax.set_title('Same fixed policies; different quality inputs');ax.legend();fig.tight_layout();save('10',fig,'Cook Farm quality-denominator sensitivity. Primary and advisory analyses retain the same evaluation dates but differ sharply in usable measurements; the advisory result does not replace the primary.','results/online_reliability/report.json')
fig,axes=plt.subplots(1,2,figsize=(10,4.5),sharey=True);keys=list(water_names)
for ax,site,data in [(axes[0],'Colorado (conditional)',W),(axes[1],'Texas (legacy transfer)',T)]:
 x=np.arange(2);width=.15
 for i,k in enumerate(keys):ax.bar(x+(i-2)*width,[r['nominal']['methods'][k]['mae_mm'] for r in data['results'].values()],width,label=water_names[k],color=[BLUE,GREY,GREEN,GOLD,RED][i])
 ax.set_xticks(x,list(data['results']));ax.set_title(site);ax.set_xlabel('Evaluation year')
axes[0].set_ylabel('Nominal MAE (mm)');fig.legend(*axes[0].get_legend_handles_labels(),loc='lower center',ncol=3,bbox_to_anchor=(.5,-.015),fontsize=9);fig.tight_layout(rect=[0,.12,1,1]);save('11',fig,'All nominal water-model comparators. The selected model fails the declared all-comparator requirement in Colorado and is worse than persistence in both Texas years. The Texas panel uses the legacy 105-cm operator.','results/soil_water_repair/report.json; results/bushland_maize/report.json')
fig,axes=plt.subplots(1,2,figsize=(10,4.1));x=np.arange(4);width=.35
for off,m,col,label in [(-width/2,'hmaos_substring',GREY,'Initial substring'),(width/2,'bm25',BLUE,'Standard BM25')]:axes[0].bar(x+off,[R['methods'][m][k] for k in metric_keys],width,color=col,label=label)
axes[0].set_xticks(x,metric_names);axes[0].set_ylim(0,1);axes[0].set_ylabel('Benchmark score (fraction / RR)');axes[0].legend(fontsize=9)
delta=np.array([R['methods']['bm25'][k]-R['methods']['hmaos_substring'][k] for k in metric_keys]);ci=np.array([R['bm25_minus_hmaos_cluster_bootstrap_intervals'][k] for k in metric_keys]);axes[1].errorbar(delta*100,np.arange(4),xerr=np.array([delta-ci[:,0],ci[:,1]-delta])*100,fmt='o',color=BLUE,capsize=4);axes[1].set_yticks(range(4),metric_names);axes[1].invert_yaxis();axes[1].axvline(0,color=GREY,ls='--');axes[1].set_xlabel('BM25 − substring (score ×100)');axes[1].set_title('Paired document-cluster 95% intervals');fig.tight_layout();save('12',fig,'External author-reference-document retrieval. Hit differences are percentage points; RR differences use score ×100. Intervals are paired across 72 reference-document clusters.','results/external_retrieval/report.json')
# Six supplementary results figures.
fig,axes=plt.subplots(1,2,figsize=(9,3.8),sharey=True)
for ax,g in zip(axes,['advice','information']):
 for off,m,col,label in [(-.17,'hmaos_substring',GREY,'Substring'),(.17,'bm25',BLUE,'BM25')]:ax.bar(x+off,[R['subgroups'][g][m][k] for k in metric_keys],.34,color=col,label=label)
 ax.set_xticks(x,metric_names);ax.set_title(g.capitalize()+' questions (n=49)');ax.set_ylim(0,1)
axes[0].set_ylabel('Score (fraction / RR)');axes[1].legend();fig.tight_layout();save('S1',fig,'Descriptive external retrieval subgroups. Advice and information each have 49 questions; no subgroup-specific tuning was performed.','results/external_retrieval/report.json#/subgroups')
fig,ax=plt.subplots(figsize=(9,3.6));cats=['BM25 only','Substring only','Both hit','Neither hits'];colors=[BLUE,RED,GREEN,GREY]
for j,cut in enumerate([1,5]):
 key=f'author_document_hit_at_{cut}';counts=[sum(c['bm25'][key]==a and c['hmaos_substring'][key]==b for c in CASES) for a,b in [(1,0),(0,1),(1,1),(0,0)]];left=0
 for label,v,col in zip(cats,counts,colors):
  ax.barh(f'Hit@{cut}',v,left=left,color=col,label=label if j==0 else None)
  if v:ax.text(left+v/2,j,str(v),ha='center',va='center',color='white')
  left+=v
ax.set_xlabel('Paired questions (98 total)');ax.legend(ncol=4,bbox_to_anchor=(.5,-.22),loc='upper center',fontsize=9);fig.tight_layout();save('S2',fig,'Paired question outcomes for reference-ID recovery. Neither-hit cases are unlabelled failures to recover the author source, not established misinformation.','results/external_retrieval/case_scores.json')
fig,axes=plt.subplots(1,2,figsize=(9,3.9),sharey=True)
for ax,(year,r) in zip(axes,W['results'].items()):
 conditions=['nominal','open_loop'];x=np.arange(2)
 for off,k,col in [(-.17,'single_fitted',BLUE),(.17,'persistence',GREY)]:ax.bar(x+off,[r[c]['methods'][k]['mae_mm'] for c in conditions],.34,color=col,label=water_names[k])
 ax.set_xticks(x,['Nominal updates','No updates']);ax.set_title('Colorado '+year)
axes[0].set_ylabel('MAE (mm)');axes[1].legend();fig.tight_layout();save('S3',fig,'Colorado observation-update sensitivity. Removing updates reverses the selected model versus persistence comparison in 2010.','results/soil_water_repair/report.json#/results/*/open_loop')
fig,ax=plt.subplots(figsize=(9,5.2));supported=[(k,v['plot_years_supported_to_60cm']) for k,v in M['sites'].items() if v['plot_years_supported_to_60cm']>0];ax.barh([k for k,v in supported],[v for k,v in supported],color=BLUE);ax.set_xlabel('Complete 0–60-cm hydraulic plot-year groups');ax.invert_yaxis();ax.set_title('9 shallow-supported sites; 0 sites eligible to 160 cm');fig.tight_layout();save('S4',fig,'Replacement-site hydraulic metadata support. Counts are plot-year groups within source sites, not validated sensor outcomes or farm interventions.','results/replacement_site/report.json#/sites')
fig,ax=plt.subplots(figsize=(9,4.0));rows=A['joint_allocation']['scenarios'];groups=[.25,.5,.75]
for i,g in enumerate(groups):
 vals=[r['worst_unmet_fraction']['proportional']-r['worst_unmet_fraction']['minimax'] for r in rows if r['scenario_budget_fraction']==g]
 ax.boxplot(vals,positions=[i],widths=.4,patch_artist=True,boxprops={'facecolor':LIGHT,'edgecolor':BLUE},medianprops={'color':BLUE});ax.text(i,.98,f'n={len(vals)}',transform=ax.get_xaxis_transform(),ha='center',fontsize=9)
ax.set_xticks(range(3),['25%','50%','75%']);ax.set_xlabel('Hypothetical budget / aggregate request');ax.set_ylabel('Proportional − minimax worst-unmet fraction');ax.axhline(0,color=GREY,ls='--');fig.tight_layout();save('S5',fig,'Hypothetical allocation diagnostic on 252 scenarios. A positive difference improves the selected minimax objective; no yield, delivery or economic effect is measured.','results/adaptive_repair/external_report.json#/joint_allocation/scenarios')
fig,axes=plt.subplots(1,2,figsize=(9,4.0));ys=[v['model_mae_kg_ha'] for v in Y['by_treatment'].values()];axes[0].bar(list(Y['by_treatment']),ys,color=BLUE);axes[0].set_xlabel('Treatment (four plots each)');axes[0].set_ylabel('Yield MAE (kg ha⁻¹)');axes[0].set_title('Conditional crop-model error')
axes[1].bar(['Crop-model\nwater state','Persistence'],[Y['model_water_mae_mm'],Y['initial_state_persistence_mae_mm']],color=[RED,GREY]);axes[1].set_ylabel('Water-state MAE (mm)');axes[1].set_title('Failed water-state comparator');fig.tight_layout();save('S6',fig,'Conditional Colorado crop-response diagnostic. Yield error varies by treatment, while the water-state model is worse than persistence. This is not an HMAOS intervention comparison.','results/crop_repair/report.json')
# Fill abstract/results from the same reports used above.
FACTS={}
def fact(key,val,source):FACTS[key]=str(val);CLAIMS.append({'artifact':'Manuscript placeholder','row':key,'column':'value','value':str(val),'source':source})
es=E['summary']['hmaos'];bb=bm['combined'];cp=C['results']['delay_0']['online_age'];bp=B['results']['all_test:delay_0']['prediction']
for key,v in [('evidence_n',f"{es['cases']:,}"),('evidence_sufficient',f"{es['sufficient_cases']:,}"),('evidence_insufficient',f"{es['correct_abstentions']:,}"),('evidence_coverage',percent(es['advice_coverage'])),('evidence_ci','–'.join(percent(z) for z in E['hmaos_coverage_95pct_series_block_interval']))]:fact(key,v,'results/evidence_replay/report.json')
for key,v in [('belgium_coverage',percent(bb['coverage_all_dates'])),('belgium_risk',percent(bb['risk'])),('belgium_issued',bb['issued']),('belgium_scored',bb['scored_issued']),('belgium_ridge_mae',fmt(bp['ridge']['mae'],5)),('belgium_persistence_mae',fmt(bp['persistence']['mae'],5)),('belgium_trend_mae',fmt(bp['trend']['mae'],5)),('belgium_interval',percent(bp['combined_interval']['coverage']))]:fact(key,v,'results/selective_advice/report.json#/results/all_test:delay_0')
for key,v in [('cook_dates',f"{cp['dates']:,}"),('cook_targets',cp['target_dates']),('cook_issued',cp['issued']),('cook_scored',cp['scored_issued']),('cook_coverage',percent(cp['coverage_all_dates'],3))]:fact(key,v,'results/online_reliability/report.json#/results/delay_0/online_age')
for year in ['2009','2010']:fact(f'colorado_{year}_mae',fmt(W['results'][year]['nominal']['methods']['single_fitted']['mae_mm'],3),'results/soil_water_repair/report.json#/results/'+year+'/nominal')
for year in ['2016','2018']:
 for part,method in [('mae','single_fitted'),('persistence','persistence')]:fact(f'texas_{year}_{part}',fmt(T['results'][year]['nominal']['methods'][method]['mae_mm'],3),'results/bushland_maize/report.json#/results/'+year+'/nominal')
k=metric_keys[0]
for key,v in [('retrieval_old_hit1',percent(R['methods']['hmaos_substring'][k])),('retrieval_new_hit1',percent(R['methods']['bm25'][k])),('retrieval_delta_hit1',percent(R['methods']['bm25'][k]-R['methods']['hmaos_substring'][k])),('retrieval_ci_hit1','–'.join(percent(z) for z in R['bm25_minus_hmaos_cluster_bootstrap_intervals'][k]))]:fact(key,v,'results/external_retrieval/report.json')
ALGORITHMS={
 '1':{'title':'Dated evidence gate and matched issuance','lines':['Input: decision time t, source contract K, dated records X, budget B.','1. Resolve the unique required record for each variable in K.','2. Check source ID, unit, finite value, range and profile support.','3. Require observed < t; observed < arrived ≤ t; age ≤ K.max_age.','4. If any check fails, log the reason and return ABSTAIN.','5. Compute request r = min(B, max(0, deficit − 40 − prior_rain)).','6. Run the shared coordinator; save source IDs, cutoff, request and approval.','7. Run the same rule and gate on the simple pathway; compare complete outputs.','Output: issued recommendation (including zero) or explicit abstention.']},
 '2':{'title':'Frozen selective prediction and calibration','lines':['Input: development D, calibration C, reserved tests T; tolerance τ=0.03.','1. Apply source QC and dated eligibility; retain naturally missing targets.','2. Fit development-only scaling and fixed ridge increment predictor (penalty 10).','3. Use early/late development splits to construct error-model residuals.','4. Fit fixed error-scale models; calibrate finite-sample 90% radii on C.','5. Screen 21 score cutoffs: risk ≤0.10 per calibration municipality,','   ≥20 scored issued cases per group, and half-width ≤τ.','6. Select the greatest permitted coverage; if none qualifies, always abstain.','7. Freeze parameters and thresholds before opening T; predict using past arrivals.','8. Score coverage on all dates and risk only on issued measured targets.','Output: immutable prediction, gate, controller and exclusion records.']},
 '3':{'title':'Prequential error and observation-age gate','lines':['Input: fixed persistence predictor, W=30 error window, warm-up=20, τ=0.03.','For each series and decision date t, in chronological order:','1. Insert only forecast errors whose target records have arrived by t.','2. Select the last arrived soil observation strictly dated before t.','3. If absent or older than 30 days, save exclusion and abstain.','4. Save the persistence forecast and its age a even if advice is withheld.','5. If fewer than 20 arrived errors exist, abstain (cold start).','6. Compute q = finite-sample 90% quantile of |past_error| / sqrt(past_age).','7. Set radius = q * sqrt(a); issue only when radius ≤τ.','8. Apply the common illustrative request and shared resource caps.','9. On later target arrival, score the saved forecast; never rewrite it.','Output: dated advice, empirical interval and future-leakage audit.']},
 '4':{'title':'Profile-matched water reconstruction and scoring eligibility','lines':['Input: complete eight-depth anchor, layer estimates, quarter-hour forcings.','1. Map depth-centre VWC to eight 200-mm cells; W_i=200*θ_i.','2. Project horizon FC/WP/saturation by thickness-weighted overlap.','3. Require valid source clocks and every forcing interval from anchor to issue.','4. If a required field/interval is missing, exclude all methods with the reason.','5. Add surface rain and depth-specific irrigation; cascade saturation overflow.','6. Move first-order gravitational release above FC into available lower space.','7. Remove bounded surface evaporation and stress-limited root-weighted uptake.','8. Log bottom outflow and verify each interval mass balance.','9. Save absolute storage prediction before accessing the target profile.','10. Score matched target support; retain delay/no-update and input failures.','Output: conserved simulated trajectory or explicit eligibility failure.']},
 '5':{'title':'Masked external retrieval and paired document-cluster audit','lines':['Input: pinned documents and question text; BM25 k1=1.2, b=0.75.','1. Create 250-word chunks with 20-word overlap and parent document IDs.','2. Hide benchmark answers, contexts and author-reference labels from ranking.','3. Rank shared title+chunk text with fixed substring and BM25 pipelines.','4. Save positive-score chunk rankings; lexically resolve tied chunk IDs.','5. Freeze predictions/code/source hashes, then unmask author-reference IDs.','6. Exclude only the two reference IDs absent from the pinned corpus.','7. Compute parent-ID Hit@1/3/5 and reciprocal rank truncated at 5.','8. Resample 72 reference-document groups together, paired across methods,','   2,000 draws with seed 20261003; record 95% percentile differences.','9. Recompute per-case metrics and verify the frozen hashes.','Output: scores and intervals; no answer-quality or farm-outcome label.']}}
# Normalise DOI records into reference entries.
REFS={}
def initials(name):return ''.join(part[0] for part in re.findall(r'[A-Za-zÀ-ÿ]+',name) if part)
for f in (OUT/'source_records').glob('*.json'):
 d=json.loads(f.read_text())
 if 'record' not in d:continue
 r=d['record'];r=r.get('message',r.get('data',r));r=r.get('attributes',r)
 if d['provider'].lower().startswith('cross'):
  title=r.get('title',[''])[0]; au=[(a.get('family','')+' '+initials(a.get('given',''))).strip() for a in r.get('author',[])]; year=r.get('published',r.get('issued',{})).get('date-parts',[[0]])[0][0]
  journal=(r.get('container-title') or [''])[0];volume=r.get('volume','');issue=r.get('issue','');page=r.get('page',r.get('article-number',''));kind='article'
 else:
  title=r.get('titles',[{'title':''}])[0]['title'];au=[(a.get('familyName','')+' '+initials(a.get('givenName',''))).strip() or a.get('name','') for a in r.get('creators',[])];year=r['publicationYear'];journal=r.get('publisher','Public data repository');volume=issue=page='';kind='dataset'
 REFS[f.stem]={'title':title,'authors':au,'year':year,'journal':journal,'volume':volume,'issue':issue,'pages':page,'doi':d['doi'],'url':'https://doi.org/'+d['doi'],'kind':kind,'metadata_basis':d['provider'],'verification':'Primary DOI metadata and source description; cited scope checked.'}
manual={
 'zhai':('Decision support systems for agriculture 4.0: Survey and challenges',['Zhai Z','Martínez JF','Beltran V','Martínez NL'],2020,'Computers and Electronics in Agriculture','170','','105256','10.1016/j.compag.2020.105256','https://www.sciencedirect.com/science/article/pii/S0168169919316497'),
 'verdouw':('Digital twins in smart farming',['Verdouw C','Tekinerdogan B','Beulens A','Wolfert S'],2021,'Agricultural Systems','189','','103046','10.1016/j.agsy.2020.103046','https://edepot.wur.nl/541204'),
 'wang':('A condition-aware retrieval-augmented decision support framework for tomato cultivation management',['Wang Y','Zhao K','Li H','Wang R','Chen W'],2026,'Frontiers in Plant Science','17','','1802748','10.3389/fpls.2026.1802748','https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2026.1802748/full'),
 'selectivenet':('SelectiveNet: A deep neural network with an integrated reject option',['Geifman Y','El-Yaniv R'],2019,'Proceedings of Machine Learning Research','97','','2151–2159','','https://proceedings.mlr.press/v97/geifman19a.html'),
 'aci':('Adaptive conformal inference under distribution shift',['Gibbs I','Candès E'],2021,'Advances in Neural Information Processing Systems','34','','','','https://papers.neurips.cc/paper_files/paper/2021/hash/0d441de75945e5acbc865406fc9a2559-Abstract.html'),
 'fao56':('Crop evapotranspiration: Guidelines for computing crop water requirements',['Allen RG','Pereira LS','Raes D','Smith M'],1998,'FAO Irrigation and Drainage Paper 56. Rome: Food and Agriculture Organization','','','','','https://www.fao.org/4/x0490e/x0490e00.htm')}
for k,(title,au,year,journal,vol,issue,page,doi,url) in manual.items():REFS[k]={'title':title,'authors':au,'year':year,'journal':journal,'volume':vol,'issue':issue,'pages':page,'doi':doi,'url':url,'kind':'article' if k!='fao56' else 'book','metadata_basis':'Primary publisher/institution page','verification':'Primary source title/metadata and cited passage checked.'}
# The publisher pagination overrides conflicting Crossref metadata.
REFS['bm25'].update(volume='3',issue='4',pages='333–389',metadata_basis='Publisher PDF overrides Crossref 4(1–2):1–174',url='https://www.nowpublishers.com/article/Details/INR-019',verification='Publisher PDF bibliographic header checked; algorithm is established BM25.')
# Explicit support notes prevent treating citations as outcome validation.
SUPPORT={
 'zhai':'Publisher abstract: review of AI decision-support applications/challenges; does not validate HMAOS.',
 'drury':'Publisher abstract: semantic web representation/integration for agriculture; not evidence of HMAOS efficacy.',
 'verdouw':'Framework/use cases in smart farming; does not support field validation or originality of HMAOS.',
 'orchestration':'Review abstract and metadata: agricultural twin orchestration/applications; conceptual context only.',
 'conde':'Publisher abstract: adaptive predictive irrigation and human control loop; no HMAOS comparison or replicated savings claim.',
 'svensen':'Institutional/publisher abstract: chance-constrained greenhouse MPC with parameter uncertainty; not implemented here.',
 'selectivenet':'PMLR abstract: classification/regression with integrated rejection; cited for selective-prediction concept only.',
 'wang':'Publisher article: condition-aware agricultural retrieval/context; prior-method context, not HMAOS novelty.',
 'agriadvice':'Source article abstract and pinned corpus/README: agricultural benchmark and trust-indicator context; single-reference IDs are not exhaustive relevance labels.',
 'lirf2008':'USDA/DataCite dataset title and source dictionary: 2008–2011 maize water-productivity archive; data provenance only.',
 'lirf2012':'USDA/DataCite dataset title and source dictionary: 2012–2013 maize water-productivity archive; data provenance only.',
 'sunflower':'USDA/DataCite source description: Colorado sunflower water use/productivity; historical records, not interventions.',
 'bush_soil':'USDA/DataCite dataset description: Bushland neutron-profile soil water; support and year handling documented in protocols.',
 'bush_balance':'USDA/DataCite dataset description: Bushland sunflower water balance; historic observed input, not forecast.',
 'flanders':'KU Leuven dataset and README: generic-calibration sensor, field and weather records in Flanders 2021–2023.',
 'hendrickx':'SOIL article: sparse in-situ measurement calibration/error covariance; measurement-error context, not sensor ground truth.',
 'cook_paper':'Water Resources Research data-description paper: field-scale Cook Farm sensor network.',
 'cook_data':'USDA/DataCite archived Cook Farm network; source QC and channels audited separately.',
 'tomato':'Zenodo v2 processing-tomato data record; the source title does not establish HMAOS efficiency.',
 'aci':'NeurIPS abstract: adaptive inference under shift; only contextual relationship, no transferred theorem for the HMAOS heuristic.',
 'fao56':'FAO manual, depletion/stress and evapotranspiration chapters: conceptual basis only; HMAOS is a simplified balance.',
 'anapalli':'Publisher paper Table 2: profile property estimates/refinement; not independent direct hydraulics for every tube.',
 'corncap':'USDA/DataCite and dictionary: Corn CAP soil/management data; metadata only, not HMAOS validated outcomes.',
 'bm25':'Publisher monograph: BM25 probabilistic relevance scoring; supports established-method attribution, not novelty.'}
source=(OUT/'manuscript_source.md').read_text()
for k,v in FACTS.items():source=source.replace('{{'+k+'}}',v)
assert '{{' not in source
ORDER=[]
for k in re.findall(r'\[cite:([^]]+)\]',source):
 assert k in REFS and k in SUPPORT,k
 if k not in ORDER:ORDER.append(k)
NUM={k:i+1 for i,k in enumerate(ORDER)}; AUDIT=[]
for paragraph in source.split('\n\n'):
 for match in re.finditer(r'\[cite:([^]]+)\]',paragraph):
  k=match.group(1); shadow=paragraph.replace('et al.','et al~'); start=max(shadow.rfind('. ',0,match.start()),shadow.rfind('! ',0,match.start()),shadow.rfind('? ',0,match.start()))+2
  if start==1:start=0
  end=shadow.find('. ',match.end());end=len(paragraph) if end<0 else end+1
  sentence=paragraph[start:end].strip()
  sentence=re.sub(r'\[cite:([^]]+)\]',lambda m:f'[{NUM[m.group(1)]}]',sentence)
  AUDIT.append({'reference_number':NUM[k],'key':k,'cited_sentence':sentence,'support_location_and_scope':SUPPORT[k],'primary_url':REFS[k]['url'],'metadata_basis':REFS[k]['metadata_basis'],'status':'Supported within stated scope; no extrapolated HMAOS outcome claim'})
source=re.sub(r'\[cite:([^]]+)\]',lambda m:f'[{NUM[m.group(1)]}]',source)
reftext=[]
for k in ORDER:
 r=REFS[k];a=', '.join(r['authors'][:6])+(', et al.' if len(r['authors'])>6 else '.')
 publication=f"{r['journal']}. {r['year']}"+(f";{r['volume']}" if r['volume'] else '')+(f"({r['issue']})" if r['issue'] else '')+(f":{r['pages']}" if r['pages'] else '')+'.'
 reftext.append(f"[{NUM[k]}] {a} {r['title']}. {publication} {'[Dataset]. ' if r['kind']=='dataset' else ''}"+(f"https://doi.org/{r['doi']}" if r['doi'] else r['url']))
source=source.replace('[[REFERENCES]]','\n\n'.join(reftext))
source=re.sub(r'(\[\[(?:TABLE|FIG|ALG):[^]]+\]\])',r'\n\n\1\n\n',source)
source=re.sub(r'\n{3,}','\n\n',source)
# Fully readable Markdown and document-model blocks share exactly the same resolved text.
md=source
for k,t in TABLES.items():
 s=f"**Table {k}. {t['title']}**\n\n| "+' | '.join(t['headers'])+' |\n| '+' | '.join(['---']*len(t['headers']))+' |\n'
 s+='\n'.join('| '+' | '.join(row)+' |' for row in t['rows'])+'\n\n'+t['note']
 md=md.replace('[[TABLE:'+k+']]',s)
for k,f in FIGURES.items():md=md.replace('[[FIG:'+k+']]',f"![Figure {k}]({(OUT/f['path']).resolve()})\n\n**Figure {k}.** {f['caption']}")
for k,a in ALGORITHMS.items():md=md.replace('[[ALG:'+k+']]',f"**Algorithm {k}. {a['title']}**\n\n```text\n"+'\n'.join(a['lines'])+'\n```')
assert not re.search(r'\[\[|\[cite:|\{\{',md)
(OUT/'HMAOS_IPA_Manuscript.md').write_text(md)
(OUT/'document_model.json').write_text(json.dumps({'text':source,'tables':TABLES,'figures':FIGURES,'algorithms':ALGORITHMS,'references':{k:REFS[k] for k in ORDER},'reference_numbers':NUM},indent=2,ensure_ascii=False))
(OUT/'verified_results_snapshot.json').write_text(json.dumps({'source_hashes':FILES,'facts':FACTS,'tables':TABLES},indent=2,ensure_ascii=False))
for name,rows in [('sentence_citation_audit.csv',AUDIT),('numeric_claim_provenance.csv',CLAIMS)]:
 with (OUT/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(OUT/'CITATION_AUDIT.md').write_text('# Sentence-level citation audit\n\nEvery external in-text citation is mapped below to its specific sentence, primary source and permitted scope. Own experimental results are linked separately in numeric_claim_provenance.csv. This is a source-support audit, not an independent systematic review.\n\n'+ '\n\n'.join(f"## [{a['reference_number']}] {a['key']}\n\n**Sentence:** {a['cited_sentence']}\n\n**Support:** {a['support_location_and_scope']}\n\n**Source:** {a['primary_url']}\n\n**Metadata:** {a['metadata_basis']}" for a in AUDIT)+'\n\n## Tool availability and journal-format check\n\nConsensus and SciSpace searches were used for discovery; primary publishers, source repositories and Crossref/DataCite records supported verification. Sider Scholar required reconnection and was unavailable. Zotero Desktop local API was unavailable; RIS and BibTeX files are supplied for manual import. The official IPA guide returned an access error; current journal-specific compliance needs author verification before submission. No complete-guide compliance claim is made.\n')
ris=[];bib=[]
for k in ORDER:
 r=REFS[k];ris.append('TY  - '+('DATA' if r['kind']=='dataset' else 'BOOK' if r['kind']=='book' else 'JOUR'));ris+=['AU  - '+a.rsplit(' ',1)[0]+', '+a.rsplit(' ',1)[1] for a in r['authors']];ris+=['TI  - '+r['title'],'PY  - '+str(r['year']),'JO  - '+r['journal'],'UR  - '+r['url']]
 if r['doi']:ris.append('DO  - '+r['doi'])
 for tag,field in [('VL','volume'),('IS','issue'),('SP','pages')]:
  if r[field]:ris.append(tag+'  - '+r[field])
 ris+=['ER  - ',''];fields={'title':r['title'],'author':' and '.join(a.rsplit(' ',1)[0]+', '+a.rsplit(' ',1)[1] for a in r['authors']),'year':str(r['year']),'journal':r['journal'],'doi':r['doi'],'url':r['url'],'volume':r['volume'],'number':r['issue'],'pages':r['pages']};bib.append(('@article{' if r['kind']=='article' else '@book{' if r['kind']=='book' else '@misc{')+k+',\n'+',\n'.join('  '+name+' = {'+val.replace('{','').replace('}','')+'}' for name,val in fields.items() if val)+'\n}')
(OUT/'references.ris').write_text('\n'.join(ris));(OUT/'references.bib').write_text('\n\n'.join(bib));(OUT/'reference_registry.json').write_text(json.dumps({k:REFS[k] for k in ORDER},indent=2,ensure_ascii=False))
(OUT/'Highlights.md').write_text('''# Highlights\n\n- Matched evidence gates reveal equivalence with a simple irrigation rule.\n- Independent sensor tests expose missingness and risk–coverage limits.\n- Frozen water-model tests retain failed comparison and site transfer.\n- BM25 improves author-reference retrieval on an external benchmark.\n- Reproducible traces separate software checks from farm-outcome claims.\n''')
(OUT/'SUBMISSION_CHECKLIST.md').write_text('''# Before submitting to Information Processing in Agriculture\n\nThis package is a complete evidence-bounded manuscript draft, not a claim of journal acceptance or validated farming efficacy.\n\n## Author confirmations\n\n- Confirm five-author order. Original four retained in their PDF order; Suchitha Nagireddy appended provisionally.\n- Designate the corresponding author and confirm that author’s email. No email was inferred to establish correspondence.\n- Confirm exact mapping of the two student and two staff email addresses to authors.\n- Provide truthful funding, competing-interest and CRediT contribution statements. None were invented.\n- Obtain every author’s approval of the final text, figures, data/code release and authorship.\n- Add the journal-required AI-assistance disclosure accurately; AI tools assisted this drafting and citation/data checking. Do not assert author review before it occurs.\n\n## Evidence and submission limits\n\n- The paper reports component evaluation and negative findings, not yield/water/profit benefits.\n- No farm intervention, independently validated novel controller, or action-affecting RAG benefit is established.\n- Independent physical validation remains incomplete; no eligible 160-cm reserved-test result exists.\n- Retrieval improvement is standard BM25 versus a weak project baseline. Novel-algorithm superiority is not claimed.\n- Confirm journal scope/article type and the current Guide for Authors; its official page was inaccessible during preparation. Numbered citations follow first mention and each occurrence has a scope audit.\n- Decide whether the detailed appendices belong in the article or separate supplementary material under the journal’s current limits.\n- Deposit the reproducibility bundle in an accessible repository, verify source licences, assign a persistent identifier and update Data/code availability. Large raw public archives are excluded.\n- Proofread all author information and references against the linked originals, especially the publisher pagination override for BM25.\n- Reconnect Sider Scholar and start/enable Zotero if you want those tools to repeat the audit; their absence did not prevent primary-source verification.\n''')
(OUT/'BUILD_AUDIT.json').write_text(json.dumps({'reference_count':len(ORDER),'citation_occurrences':len(AUDIT),'main_figures':12,'supplementary_figures':6,'main_tables':12,'appendix_tables':3,'algorithms':5,'source_hashes':FILES,'manuscript_placeholders_remaining':False,'source_reference_version':'local Git '+subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'text_word_count':len(re.findall(r'\b\w+\b',source))},indent=2))
print(json.dumps({'figures':len(FIGURES),'tables':len(TABLES),'algorithms':len(ALGORITHMS),'references':len(ORDER),'citation_occurrences':len(AUDIT),'body_words':len(re.findall(r'\b\w+\b',source))}))
