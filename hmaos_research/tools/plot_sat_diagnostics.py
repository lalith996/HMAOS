import csv,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from run_sat_diagnostics import OUT
LABELS={'cost':'Cost rule','query_abstain':'Request if abstaining','persistence':'Persistence','online_selective':'Online flux with abstention','uncorrected_selective':'Flux with abstention','online_forced':'Online flux without abstention','uncorrected_forced':'Flux without abstention'}
def main():
 r=json.loads((OUT/'diagnostics.json').read_text());figs=OUT/'figures';figs.mkdir(exist_ok=True);tabs=OUT/'tables';tabs.mkdir(exist_ok=True)
 plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none','pdf.fonttype':42})
 def save(fig,name):
  for ext in ('png','svg','pdf'):fig.savefig(figs/f'{name}.{ext}',dpi=210,bbox_inches='tight')
  plt.close(fig)
 def csvout(name,rows):
  with (tabs/name).open('w',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 csvout('factorial_ablation.csv',[dict(experiment=e,method=m,**d['metrics'][m]) for e,d in r['by_experiment'].items() for m in ('uncorrected_forced','uncorrected_selective','online_forced','online_selective')])
 csvout('calibration_bins.csv',[dict(experiment=e,method=m,**b) for e,d in r['by_experiment'].items() for m,c in d['calibration'].items() for b in c['bins']])
 csvout('delay_sensitivity.csv',[dict(experiment=e,delay_days=int(delay),method=m,**x) for e,d in r['delay_sensitivity'].items() for delay,v in d.items() for m,x in v.items()])
 csvout('retrospective_risk_envelope.csv',[dict(experiment=e,method=m,**p) for e,d in r['by_experiment'].items() for m,v in d['retrospective_risk_envelope'].items() for p in v['points']])
 fig,axes=plt.subplots(1,2,figsize=(10,4.6),sharey=True)
 for ax,(e,d) in zip(axes,r['by_experiment'].items()):
  for m,color in [('uncorrected_forced','#738aa3'),('uncorrected_selective','#285c7b'),('online_forced','#c99a7b'),('online_selective','#b74f34')]:
   x=d['metrics'][m];ax.scatter(x['coverage'],x['loss_per_decision'],s=65,color=color,label=LABELS[m])
  for a,b in [('uncorrected_forced','uncorrected_selective'),('online_forced','online_selective')]:
   x,y=d['metrics'][a],d['metrics'][b];ax.annotate('',xy=(y['coverage'],y['loss_per_decision']),xytext=(x['coverage'],x['loss_per_decision']),arrowprops={'arrowstyle':'->','color':'#777'})
  ax.set_title(e.split('_CO_')[-1]);ax.set_xlabel('Coverage across all plot-dates');ax.grid(alpha=.2)
 axes[0].set_ylabel('Declared loss per plot-date');axes[1].legend(fontsize=8,loc='upper left',bbox_to_anchor=(1.02,1))
 fig.suptitle('Post hoc separation of online correction and abstention',fontsize=13);fig.tight_layout();save(fig,'06_factorial_ablation')
 fig,axes=plt.subplots(1,2,figsize=(10,4.3),sharex=True,sharey=True)
 for ax,(e,d) in zip(axes,r['by_experiment'].items()):
  ax.plot([0,1],[0,1],'--',color='gray',label='Calibration reference')
  for m in ('cost','query_abstain','online_selective'):
   bins=[b for b in d['calibration'][m]['bins'] if b['n']]
   ax.plot([b['mean_probability'] for b in bins],[b['observed_frequency'] for b in bins],marker='o',label=LABELS[m])
  ax.set_title(e.split('_CO_')[-1]);ax.set_xlabel('Mean predicted probability in bin');ax.grid(alpha=.2)
 axes[0].set_ylabel('Observed positive-target frequency');axes[1].legend(fontsize=8)
 fig.suptitle('Post hoc reliability diagrams with ten fixed probability bins',fontsize=13);fig.tight_layout();save(fig,'07_calibration')
 fig,axes=plt.subplots(2,2,figsize=(10,7.4))
 for col,(e,d) in enumerate(r['delay_sensitivity'].items()):
  ds=sorted(map(int,d))
  for m in ('persistence','cost','query_abstain','online_selective'):
   for row,key in enumerate(('loss_per_decision','coverage')):
    axes[row,col].plot(ds,[d[str(x)][m][key] for x in ds],marker='o',label=LABELS[m]);axes[row,col].set_xticks(ds);axes[row,col].grid(alpha=.2)
  axes[0,col].set_title(e.split('_CO_')[-1]);axes[1,col].set_xlabel('Assumed observation receipt delay in days')
 axes[0,0].set_ylabel('Declared loss per plot-date');axes[1,0].set_ylabel('Advice coverage');axes[1,1].legend(fontsize=8)
 fig.suptitle('Post hoc delay sensitivity with model parameters held fixed',fontsize=13);fig.tight_layout();save(fig,'08_delay_sensitivity')
 print('Four diagnostic tables and three figures exported')
if __name__=='__main__':main()
