"""Build a focused revision without rewriting frozen original research outputs."""
from pathlib import Path
import json,re,csv,hashlib,shutil,textwrap
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'output/ipa_revision_20261014';FIG=OUT/'figures';FIG.mkdir(exist_ok=True)
old=json.loads((ROOT/'output/ipa_manuscript/document_model.json').read_text());r=json.loads((ROOT/'results/advisory_benchmark_revision/report.json').read_text());e=json.loads((ROOT/'results/evidence_replay/report.json').read_text());b=json.loads((ROOT/'results/selective_advice/report.json').read_text());c=json.loads((ROOT/'results/online_reliability/report.json').read_text())
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})
BLUE='#236b8e';GREY='#7d8793';RED='#b9534c';GREEN='#26856f';GOLD='#c7942e'
T={};F={};ALG={}
def human(s):return s.replace(':',' ').replace('_',' ').replace('age1','age one').replace('age 1','age one')
def fmt(v,n=2):return 'Undefined' if v is None else f'{v:.{n}f}'
def pct(v):return fmt(None if v is None else 100*v)
def table(k,title,heads,rows,note):T[str(k)]={'title':title,'headers':heads,'rows':[[str(x) for x in row] for row in rows],'note':note}
def save(k,fig,caption):
 fig.savefig(FIG/f'Figure_{k}.png',dpi=300,bbox_inches='tight');fig.savefig(FIG/f'Figure_{k}.svg',bbox_inches='tight');plt.close(fig);F[str(k)]={'path':str(FIG/f'Figure_{k}.png'),'caption':caption}
def copyfig(k,oldk,caption):
 for ext in ['png','svg']:shutil.copy2(ROOT/'output/ipa_manuscript/figures'/f'Figure_{oldk}.{ext}',FIG/f'Figure_{k}.{ext}')
 F[str(k)]={'path':str(FIG/f'Figure_{k}.png'),'caption':caption}
contexts={1:'Agro-hydrological model plus multicriteria irrigation/fertilisation decisions.',2:'Sequence-to-sequence moisture prediction combined with reinforcement-learning decisions.',3:'Sensor-based moisture prediction with several learned models and uncertainty assessment.',4:'CropKG knowledge construction and evidence-linked extraction.',5:'People-led design and usability framework for a vineyard twin.',6:'Layered greenhouse agents, telemetry, retrieval and bounded interventions.',7:'Quantitative models and language models for radish operation consistency.',8:'Growth-stage recognition linked to retrieval-based greenhouse guidance.',9:'Operating irrigation controller evaluated for water, energy and yield.',10:'Review of twin modelling, semantics and interoperability.',11:'Human-assisted generative-AI decisions in row-crop production.',12:'Biosecurity risk workflow integrating ecological models, network analysis and retrieval.',13:'Uncertainty-aware interpretable yield forecasts with lead-time analysis.',14:'Physical-model and transfer-learning estimation of cotton canopy status.',15:'Review of agricultural AI and external-validation/deployment gaps.'}
implications={1:'An explicit agricultural objective is needed for hierarchy claims.',2:'Predictor improvement must be distinguished from policy improvement.',3:'Comparable prediction tasks and validation partitions are necessary.',4:'Role names do not substitute for measured component contribution.',5:'A methods framework needs an evaluated benefit.',6:'Architecture and RAG overlap directly with broad HMAOS claims.',7:'Model fusion alone is not a distinctive contribution.',8:'Passage retrieval is narrower than context-to-control evaluation.',9:'Archive recommendations are not operating intervention measurements.',10:'Data support and source interfaces belong in the evaluation.',11:'Offline software evidence is narrower than applied farm decisions.',12:'Each component should serve the same risk question.',13:'Calibration, lead time and strong baselines matter.',14:'Documented physical constraints do not certify transfer.',15:'Contextual review cannot replace direct matched comparison.'}
refs=dict(old['references'])
def initials(g):return ''.join(x[0] for x in re.findall(r'[A-Za-zÀ-ÿ]+',g))
for n in range(1,16):
 m=json.loads((OUT/'source_records'/f'review_ref_{n}.json').read_text())['message'];date=m.get('published',m.get('issued',{})).get('date-parts',[[2026]])[0]
 refs[f'new{n}']={'title':m['title'][0],'authors':[a.get('family','')+' '+initials(a.get('given','')) for a in m.get('author',[])],'year':date[0],'journal':m.get('container-title',[''])[0],'volume':m.get('volume',''),'issue':m.get('issue',''),'pages':m.get('page',m.get('article-number','')),'doi':m['DOI'],'url':'https://doi.org/'+m['DOI'],'kind':'article'}
table(1,'Targeted comparison with the fifteen papers identified in the review',['Study','Verified subject','Implication for this benchmark'],[[refs[f'new{n}']['title']+f' [cite:new{n}]',contexts[n],implications[n]] for n in range(1,16)],'Primary abstracts and metadata support bounded comparisons. No inaccessible full-text feature is asserted absent; these are not head-to-head implementations.')
table(2,'Source measurement support and permitted interpretation',['Source','Measurement / grouping','What is evaluated','What remains unsupported'],[['Colorado / Bushland','Deficit and historical water records; 52 series, two sites','Declared input-contract sufficiency','Agronomic correctness of the one-day contract'],['Flanders','15-cm daily VWC; four municipality proxies','Prediction and illustrative policy agreement','Root-zone storage, crop stress and application depth'],['Cook Farm','30-cm channel; 42 locations, one farm','Prequential reliability under source-quality conventions','Farm-population reliability and intervention effect']], 'Archived observed data with assumed delivery times. Sensor targets are not error-free field truth.')
T['3']=dict(old['tables']['5']);T['3']['title']='Original matched contract replay'
pred=b['results']['all_test:delay_0']['prediction'];nom=r['results']['delay_0']
table(4,'Predictor comparison on the common nominal measured subset',['Predictor','Matched targets','MAE VWC','Error risk %','Policy disagreement %'],[[p,877,fmt(pred[p]['mae'],5),pct(nom[p+':no_gate']['prediction_risk']),pct(nom[p+':no_gate']['policy_disagreement'])] for p in ['persistence','trend','ridge']], 'Error threshold 0.03 m³ m⁻³; policy threshold 0.25. Same measured cases for all predictors. New comparisons are exploratory.')
ops=['persistence:age_1','persistence:decision_stable','ridge:decision_stable','ridge:fallback_no_recovery','persistence:soil_only_no_gate','persistence:soil_only_decision_stable']
table(5,'Availability and declared-policy agreement without recovery',['Delay / policy','Issued / scored','Coverage %','Policy error %','Missed positives'],[[d.replace('delay_','')+' / '+human(m),f"{v['issued']} / {v['scored_issued']}",pct(v['coverage_all_dates']),pct(v['policy_disagreement']),v['missed_positive_reference']] for d,x in r['results'].items() for m in ops for v in [x[m]]], '1,697 dates and 571 positive-reference targets per delay. Missed includes abstention or request-zero on positive targets. Error uses only scoreable issued cases; not crop-safety labels.')
table(6,'Nominal interval calibration and location support',['Municipality','Targets','Original ridge %','Persistence age %','Ridge age %','Trend age %'],[[k.split(':')[0],x['original_ridge_combined']['targets'],pct(x['original_ridge_combined']['coverage']),pct(x['persistence']['age_normalized_coverage']),pct(x['ridge']['age_normalized_coverage']),pct(x['trend']['age_normalized_coverage'])] for k,x in r['interval_diagnostics'].items() if k.endswith('delay_0')], 'Nominal level 90%. Age radii use calibration-only worst-municipality quantiles; evaluation is retrospective on consumed targets. Percentages are empirical coverage, not guarantees.')
workflows=['persistence:recovery','persistence:age1_recovery','ridge:recovery_no_fallback','ridge:recovery_with_fallback','persistence:soil_only_recovery']
table(7,'Controlled recovery and fallback accounting',['Delay / workflow','Coverage %','Policy error %','Queries','Recovery issued','Fallback issued'],[[d.split('_')[-1]+' / '+human(m),pct(v['coverage_all_dates']),pct(v['policy_disagreement']),v['queries'],v['recovered_issued'],v['fallback_issued']] for d,x in r['results'].items() for m in workflows for v in [x[m]]], 'Query exposes at most one valid past delayed record under ideal immediate-access assumptions. Recovery and fallback contributions are counted separately. No measured latency or monetary cost is available.')
table(8,'Nominal prediction error at matched measured-subset coverage',['Predictor / ranking','25% risk','50% risk','75% risk','100% risk'],[[human(key)]+[pct(x['prediction_risk']) for x in value['points']] for key,value in r['matched_coverage']['delay_0'].items()], 'Common measured eligible subset n=877. Rankings do not use errors; evaluation-subset selection uses target availability. This is a diagnostic, not an all-date issuance threshold. Age and radius ranks coincide.')
# Eight focused main figures.
fig,ax=plt.subplots(figsize=(9,4));ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis('off')
labels=['Dated observations\nsource identity\nmeasurement support','Shared predictor\npersistence\nridge or trend','Shared gate\nfreshness or radius\ndecision stability','Issue advice or abstain\nlog prediction\nand source cutoff']
for x,label in zip([.02,.265,.51,.755],labels):
 ax.add_patch(FancyBboxPatch((x,.6),.21,.23,boxstyle='round,pad=.01',facecolor='#eef3f7',edgecolor=GREY));ax.text(x+.105,.715,label,ha='center',va='center',fontsize=9)
for x in [.23,.475,.72]:ax.annotate('',xy=(x+.035,.71),xytext=(x,.71),arrowprops={'arrowstyle':'->','color':GREY})
ax.text(.5,.36,'Controlled branch after abstention: recover one pending past record → re-evaluate → fallback',ha='center',fontsize=10);ax.text(.5,.15,'15-cm sensor agreement does not establish root-zone irrigation or crop outcomes',ha='center',fontsize=11,color=RED)
save('1',fig,'Evaluated software pathway. Module names do not imply independently executing agents. Recovery is a controlled access assumption; no HMAOS action is delivered to a farm.')
copyfig('2','3','Observation, assumed arrival, decision and later scoring are distinct. Added delays are constructed scenarios; future records never enter recommendations.')
copyfig('3','7','Contract-sufficient coverage by source site and crop-year. All groups remain visible; treatment series and dates are not independent farms.')
fig,axes=plt.subplots(1,3,figsize=(10,3.8),sharey=True)
for ax,delay in zip(axes,[0,1,3]):
 for p,col in [('persistence',BLUE),('ridge',RED),('trend',GREEN)]:
  a=r['matched_coverage'][f'delay_{delay}'][p+':age']['points'];same=r['matched_coverage'][f'delay_{delay}'][p+':radius']['points'];assert a==same
  ax.plot([x['coverage_of_common_measured_eligible']*100 for x in a],[x['prediction_risk']*100 for x in a],'-o',color=col,label=p)
 ax.axhline(10,color=GREY,ls='--',lw=1);ax.set_title(f'Extra delay {delay} days');ax.set_xlabel('Measured-subset coverage (%)');ax.grid(alpha=.15)
axes[0].set_ylabel('Prediction error risk (%)');axes[2].legend(fontsize=9);fig.tight_layout();save('4',fig,'Matched-coverage ranking diagnostics on measured eligible cases. Same predictor and age/radius ranks coincide. The ten-percent line is a descriptive reference, not a guarantee.')
fig,ax=plt.subplots(figsize=(9,4));vals=[x for k,x in r['interval_diagnostics'].items() if k.endswith('delay_0')];names=[k.split(':')[0] for k in r['interval_diagnostics'] if k.endswith('delay_0')];x=np.arange(4);width=.24
for off,key,col,label in [(-width,'original_ridge_combined',RED,'Original combined ridge'),(0,'persistence',BLUE,'Persistence age radius'),(width,'ridge',GREEN,'Ridge age radius')]:ax.bar(x+off,[100*v[key]['coverage' if key=='original_ridge_combined' else 'age_normalized_coverage'] for v in vals],width,color=col,label=label)
ax.axhline(90,color=GREY,ls='--');ax.set_xticks(x,[n.replace('Sint-Katelijne-Waver','Sint-Katelijne-\nWaver') for n in names]);ax.set_ylim(0,105);ax.set_ylabel('Empirical nominal interval coverage (%)');ax.legend(fontsize=9,ncol=3,loc='lower center',bbox_to_anchor=(.5,-.33));fig.tight_layout();save('5',fig,'Location-specific interval coverage. Conservative common calibration remains a retrospective baseline and is not an independently validated repair.')
fig,axes=plt.subplots(1,2,figsize=(9,4));keys=['persistence:age_1','persistence:decision_stable','ridge:decision_stable','ridge:fallback_no_recovery'];labs=['Persistence\nage ≤1','Persistence\nstability','Ridge\nstability','Ridge with\nfallback'];x=np.arange(4)
axes[0].bar(x,[100*nom[k]['coverage_all_dates'] for k in keys],color=[GREY,BLUE,RED,GREEN]);axes[0].set_ylabel('All-date coverage (%)');axes[0].set_xticks(x,labs)
axes[1].bar(x,[nom[k]['missed_positive_reference'] for k in keys],color=[GREY,BLUE,RED,GREEN]);axes[1].set_ylabel('Missed positive-reference opportunities');axes[1].set_xticks(x,labs);axes[1].set_title('571 measured positive-reference targets');fig.tight_layout();save('6',fig,'Nominal availability and abstention consequences for the illustrative threshold rule. Missed requests are policy proxies, not measured crop-stress or yield effects.')
fig,axes=plt.subplots(1,2,figsize=(9,4));delays=[0,1,3]
for m,col,label in [('persistence:decision_stable',GREY,'Persistence, no recovery'),('persistence:recovery',BLUE,'Persistence recovery'),('persistence:age1_recovery',GOLD,'Age-one recovery'),('ridge:recovery_with_fallback',GREEN,'Ridge recovery + fallback')]:
 vs=[r['results'][f'delay_{d}'][m] for d in delays];axes[0].plot(delays,[100*v['coverage_all_dates'] for v in vs],'-o',color=col,label=label);axes[1].plot(delays,[v['queries'] for v in vs],'-o',color=col)
for ax in axes:ax.set_xlabel('Additional soil delay (days)');ax.set_xticks(delays);ax.grid(alpha=.15)
axes[0].set_ylabel('All-date coverage (%)');axes[1].set_ylabel('Query count (unknown money / latency cost)');fig.legend(*axes[0].get_legend_handles_labels(),loc='lower center',ncol=2,fontsize=9);fig.tight_layout(rect=[0,.17,1,1]);save('7',fig,'Controlled recovery cost–availability comparison. All recovery-capable comparators receive the same permission. Instant access to pending past observations is assumed; no operating acquisition cost is measured.')
copyfig('8','10','Cook Farm quality sensitivity. The conservative primary analysis and advisory sensitivity have different usable measurements but the same evaluation dates; neither is silently replaced.')
ALG['1']={'title':'Shared gating with controlled recovery and fallback','lines':['Input: dated packet, frozen predictor, calibration-only radii, τ=0.25.','1. Apply the declared predictor-specific dated-input requirement.','2. Predict point-depth VWC; form the clipped empirical prediction interval.','3. Apply the selected age, radius or decision-stability gate.','4. If advice is issued, save prediction, source date and binary recommendation.','5. After abstention, check for a newer valid record observed before the decision.','6. If recovery is enabled and that delayed record exists, make at most one query.','7. Re-evaluate with the recovered record; record recovery issuance separately.','8. If still abstaining and fallback enabled, apply calibrated persistence stability.','9. Save fallback issuance or remaining abstention with its reason.','10. Score only when the measured target is available; never alter earlier advice.','Output: immutable advice/abstention, source cutoff and query/fallback accounting.']}
facts={'persistence_mae':fmt(pred['persistence']['mae'],5),'ridge_mae':fmt(pred['ridge']['mae'],5),'trend_mae':fmt(pred['trend']['mae'],5),'stable_n':str(nom['persistence:decision_stable']['issued']),'stable_coverage':pct(nom['persistence:decision_stable']['coverage_all_dates']),'stable_disagreement':pct(nom['persistence:decision_stable']['policy_disagreement']),'stable_scored':str(nom['persistence:decision_stable']['scored_issued']),'stable_missed':str(nom['persistence:decision_stable']['missed_positive_reference'])}
a=r['results']['delay_3'];v=a['persistence:recovery'];facts.update(delay3_before=pct(a['persistence:decision_stable']['coverage_all_dates']),delay3_after=pct(v['coverage_all_dates']),delay3_queries=str(v['queries']),delay3_gained=str(v['recovered_issued']),delay3_per_query=fmt(v['recovered_issued_per_query'],3),delay3_recovery_disagreement=pct(v['policy_disagreement']))
source=(OUT/'manuscript_source.md').read_text()
for k,v in facts.items():source=source.replace('{{'+k+'}}',v)
assert '{{' not in source
# Number main tables in first-appearance order after the revised organisation.
main_table_map={'1':'1','2':'2','3':'3','4':'4','8':'5','6':'6','5':'7','7':'8'}
T={main_table_map[k]:v for k,v in T.items()}
source=re.sub(r'\[\[TABLE:([^]]+)\]\]',lambda m:'[[TABLE:'+main_table_map[m[1]]+']]',source)
source=re.sub(r'\bTable (\d+)\b',lambda m:'Table '+main_table_map.get(m[1],m[1]),source)
# Convert old citations to key tags in the selected supplementary component sections.
old_num={n:k for k,n in old['reference_numbers'].items()}
def oldtags(s):return re.sub(r'\[(\d+)\]',lambda m:'[cite:'+old_num[int(m[1])]+']',s)
def section(text,start,end):return text[text.index(start):text.index(end)]
sup='# Supplementary evidence for advisory availability\n\nThe supplementary material retains unsuccessful physical-model and retrieval diagnostics from the original HMAOS study. These experiments do not validate the new exploratory policy benchmark. Source protocols, exclusions and prior failures remain unchanged.\n\n## Original conditional water and retrieval methods\n\n'
sup+=oldtags(section(old['text'],'### 2.7.','### 2.10.'))
sup+='\n\n## Original component outcomes\n\n'+oldtags(section(old['text'],'### 3.4.','## 4. Discussion'))
sup+='\n\n## Original auxiliary results\n\n'+oldtags(section(old['text'],'### A.1.','## References'))
# Remap supplementary figure/table IDs to preserve references and avoid duplicate numbering.
figmap={'4':'S1','5':'S2','6':'S3','11':'S4','12':'S5','S1':'S6','S2':'S7','S3':'S8','S4':'S9','S5':'S10','S6':'S11'}
tabmap={'9':'S1','10':'S2','11':'S3','12':'S4','A1':'S5','A2':'S6','A3':'S7'}
ST={k:dict(old['tables'][orig]) for orig,k in tabmap.items()};SF={}
for orig,k in figmap.items():
 for ext in ['png','svg']:shutil.copy2(ROOT/'output/ipa_manuscript/figures'/f'Figure_{orig}.{ext}',FIG/f'Figure_{k}.{ext}')
 SF[k]={'path':str(FIG/f'Figure_{k}.png'),'caption':old['figures'][orig]['caption']}
# Rename textual references, including plural Tables and Figures.
sup=re.sub(r'\[\[FIG:([^]]+)\]\]',lambda m:'[[FIG:'+figmap[m[1]]+']]',sup)
sup=re.sub(r'\[\[TABLE:([^]]+)\]\]',lambda m:'[[TABLE:'+tabmap[m[1]]+']]',sup)
sup=re.sub(r'\b(Figure|Table) (S\d+|A\d+|\d+)\b',lambda m:m[1]+' '+(figmap if m[1]=='Figure' else tabmap).get(m[2],m[2]),sup)
sup=sup.replace('Figures S1 and S2','Figures S6 and S7')
# Algorithms in retained supplementary methods use separate identifiers.
sup=sup.replace('[[ALG:4]]','[[ALG:S1]]').replace('[[ALG:5]]','[[ALG:S2]]');SA={'S1':old['algorithms']['4'],'S2':old['algorithms']['5']}
ST['S8']={'title':'All location by delay interval diagnostics','headers':['Location / delay','Targets','Original ridge %','Persistence age %','Ridge age %','Trend age %'],'rows':[[k,x['original_ridge_combined']['targets'],pct(x['original_ridge_combined']['coverage']),pct(x['persistence']['age_normalized_coverage']),pct(x['ridge']['age_normalized_coverage']),pct(x['trend']['age_normalized_coverage'])] for k,x in r['interval_diagnostics'].items()],'note':'Consumed target reanalysis. Point-sensor intervals are empirical; they do not certify safe irrigation.'}
ST['S9']={'title':'Quarter by delay policy diagnostics','headers':['Quarter / delay','Policy','Issued / scored','Coverage %','Policy error %','Missed positives'],'rows':[[k,human(m),f"{v['issued']} / {v['scored_issued']}",pct(v['coverage_all_dates']),pct(v['policy_disagreement']),v['missed_positive_reference']] for k,x in r['by_quarter'].items() for m,v in x.items()],'note':'Calendar quarters are source-season segments, not independent seasons or farms. Positive-reference counts vary by quarter; full counts are retained in report.json.'}
ST['S10']=dict(old['tables']['6'])
ST['S11']={'title':'Original contract cap and delay sensitivities','headers':['Condition','Cases','Sufficient','Coverage percent'],'rows':[[k,v['hmaos']['cases'],v['hmaos']['sufficient_cases'],pct(v['hmaos']['advice_coverage'])] for k,v in e['sensitivity_summary'].items()],'note':'Original frozen software contract. Added delays are constructed; zero-water issued recommendations still count as advice.'}
ST['S12']=dict(old['tables']['8'])
sup+='\n\n## Original source contract and Cook Farm details\n\nHistorical sources support the contract inputs rather than HMAOS outcomes [cite:lirf2012][cite:sunflower][cite:bush_soil][cite:bush_balance]. The Cook Farm study and archive identify a single research farm rather than forty-two farms [cite:cook_paper][cite:cook_data].\n\n[[TABLE:S10]]\n\n[[TABLE:S11]]\n\n[[TABLE:S12]]'
sup+='\n\n## Added location and season segment diagnostics\n\n[[TABLE:S8]]\n\n[[TABLE:S9]]\n\n## References\n\n[[REFERENCES]]'
# Number supplementary tables in their actual first-appearance order.
st_order=re.findall(r'\[\[TABLE:([^]]+)\]\]',sup)
st_map={k:'S'+str(i+1) for i,k in enumerate(st_order)}
ST={st_map[k]:v for k,v in ST.items()}
sup=re.sub(r'\[\[TABLE:([^]]+)\]\]',lambda m:'[[TABLE:'+st_map[m[1]]+']]',sup)
sup=re.sub(r'\bTable (S\d+)\b',lambda m:'Table '+st_map.get(m[1],m[1]),sup)
# A bounded source scope accompanies every numbered citation occurrence.
support={k:'Primary source metadata/description checked for the limited cited background or data-provenance claim. Does not validate an HMAOS intervention.' for k in refs}
for n in range(1,16):support[f'new{n}']='Accessible primary abstract and DOI metadata: '+contexts[n]+' Full experimental details not inferred from inaccessible text.'
support.update(selectivenet='PMLR abstract: selective classification/regression with rejection; concept only.',aci='NeurIPS abstract: adaptive inference under distribution shift; no theorem transferred to the age heuristic.',anapalli='Original Table 2 contains literature-supported/inverse-refined hydraulic estimates, not direct measured hydraulics for every tube.',bm25='Publisher monograph establishes BM25; publisher pagination overrides conflicting DOI metadata.')
AUDITS=[]
def resolve(name,text,tables,figs,algs):
 # Put table citations into the same first-appearance order as the article.
 order=[]
 def scan(s):
  for key in re.findall(r'\[cite:([^]]+)\]',s):
   assert key in refs,key
   if key not in order:order.append(key)
 for block in text.split('\n\n'):
  scan(block)
  for m in re.finditer(r'\[\[TABLE:([^]]+)\]\]',block):
   t=tables[m[1]]
   for row in t['rows']:scan(' | '.join(map(str,row)))
 num={k:i+1 for i,k in enumerate(order)}
 def repl(s):return re.sub(r'\[cite:([^]]+)\]',lambda m:f'[{num[m[1]]}]',s)
 for paragraph in text.split('\n\n'):
  for match in re.finditer(r'\[cite:([^]]+)\]',paragraph):
   shadow=paragraph.replace('et al.','et al~');start=shadow.rfind('. ',0,match.start())+2;start=0 if start==1 else start;end=shadow.find('. ',match.end());end=len(paragraph) if end<0 else end+1;k=match[1]
   AUDITS.append({'artifact':name,'reference_number':num[k],'key':k,'cited_sentence':repl(paragraph[start:end]),'support_scope':support[k],'primary_url':refs[k]['url']})
 for tk,t in tables.items():
  for i,row in enumerate(t['rows']):
   for j,v in enumerate(row):
    for key in re.findall(r'\[cite:([^]]+)\]',str(v)):AUDITS.append({'artifact':name,'reference_number':num[key],'key':key,'cited_sentence':f'Table {tk}, row {i+1}: '+repl(str(v)),'support_scope':support[key],'primary_url':refs[key]['url']})
    row[j]=repl(str(v))
 reftext=[]
 for k in order:
  z=refs[k];au=', '.join(z['authors'][:6])+(', et al.' if len(z['authors'])>6 else '.')
  pub=f"{z['journal']}. {z['year']}"+(f";{z['volume']}" if z['volume'] else '')+(f"({z['issue']})" if z['issue'] else '')+(f":{z['pages']}" if z['pages'] else '')+'.'
  reftext.append(f'[{num[k]}] {au} {z["title"]}. {pub} '+ ('https://doi.org/'+z['doi'] if z.get('doi') else z['url']))
 text=repl(text).replace('[[REFERENCES]]','\n\n'.join(reftext));text=re.sub(r'(\[\[(?:TABLE|FIG|ALG):[^]]+\]\])',r'\n\n\1\n\n',text);text=re.sub('\n{3,}','\n\n',text)
 model={'text':text,'tables':tables,'figures':figs,'algorithms':algs,'references':{k:refs[k] for k in order},'reference_numbers':num}
 (OUT/f'{name}_model.json').write_text(json.dumps(model,indent=2,ensure_ascii=False))
 md=text
 for k,t in tables.items():
  block=f"**Table {k} {t['title']}**\n\n| "+' | '.join(t['headers'])+' |\n| '+' | '.join(['---']*len(t['headers']))+' |\n'+'\n'.join('| '+' | '.join(map(str,row))+' |' for row in t['rows'])+'\n\n'+t['note'];md=md.replace('[[TABLE:'+k+']]',block)
 for k,f in figs.items():md=md.replace('[[FIG:'+k+']]',f"![Figure {k}]({f['path']})\n\nFigure {k}. {f['caption']}")
 for k,a in algs.items():md=md.replace('[[ALG:'+k+']]',f"Algorithm {k}. {a['title']}\n\n```text\n"+'\n'.join(a['lines'])+'\n```')
 assert '[[' not in md; (OUT/f'HMAOS_{name}.md').write_text(md);return model
main=resolve('Revised_Manuscript',source,T,F,ALG);sm=resolve('Supplementary_Evidence',sup,ST,SF,SA)
with (OUT/'citation_audit.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(AUDITS[0]));w.writeheader();w.writerows(AUDITS)
(OUT/'CITATION_AUDIT.md').write_text('# Citation audit for the revised manuscript and supplement\n\nEach numbered occurrence is mapped to a sentence or literature-table entry. Accessible abstracts support limited claims; a metadata match alone does not establish a result.\n\n'+'\n\n'.join(f"## {a['artifact']} reference {a['reference_number']}\n\n{a['cited_sentence']}\n\nSupport: {a['support_scope']}\n\nSource: {a['primary_url']}" for a in AUDITS))
(OUT/'verified_revision_data.json').write_text(json.dumps({'facts':facts,'source_report_sha256':hashlib.sha256((ROOT/'results/advisory_benchmark_revision/report.json').read_bytes()).hexdigest(),'tables':T,'previous_inputs_unchanged':r['implementation_checks']['original_input_hashes_unchanged'],'main_references':len(main['references']),'supplement_references':len(sm['references']),'citation_occurrences':len(AUDITS)},indent=2))
# Reference import includes used sources from both documents once.
used={**main['references'],**sm['references']};ris=[]
for key,z in used.items():
 ris+=['TY  - '+('DATA' if z.get('kind')=='dataset' else 'JOUR'),'TI  - '+z['title'],'PY  - '+str(z['year']),'JO  - '+z['journal']]
 ris+=['AU  - '+a.rsplit(' ',1)[0]+', '+a.rsplit(' ',1)[1] for a in z['authors'] if ' ' in a]
 if z.get('doi'):ris.append('DO  - '+z['doi'])
 ris+=['UR  - '+z['url'],'ER  - ','']
(OUT/'references.ris').write_text('\n'.join(ris))
print(json.dumps({'main_tables':len(T),'main_figures':len(F),'supplement_tables':len(ST),'supplement_figures':len(SF),'main_references':len(main['references']),'citation_occurrences':len(AUDITS)}))
