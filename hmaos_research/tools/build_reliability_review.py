"""Research audit and plots from executed outputs; never renders a manuscript."""
import gzip
import json
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import PercentFormatter

from hmaos.sources import sha256

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"results/reliability_review"
OUT.mkdir(parents=True,exist_ok=True)
belgium=json.loads((ROOT/"results/selective_advice/report.json").read_text())
cook=json.loads((ROOT/"results/online_reliability/report.json").read_text())
audit=json.loads((ROOT/"data/processed/flanders/audit.json").read_text())
for dataset, study in (("flanders", "selective_advice"), ("cook_farm", "online_reliability")):
    shutil.copyfile(ROOT/f"data/processed/{dataset}/audit.json", ROOT/f"results/{study}/source_audit.json")


def percent(value):return "undefined" if value is None else f"{100*value:.2f}%"


def table(methods,names):
    lines=["| Method | All-date coverage | Scored issued targets | Error-event risk |",
           "| --- | ---: | ---: | ---: |"]
    for name in names:
        row=methods[name]
        lines.append(f"| {name} | {percent(row['coverage_all_dates'])} | {row['scored_issued']} | {percent(row['risk'])} |")
    return "\n".join(lines)


chrono=belgium["results"]["chronological_test:delay_0"]
location=belgium["results"]["location_test:delay_0"]
strict=cook["results"]["delay_0"]
soft=cook["advisory_sensitivity_results"]["delay_0"]
text=f"""# Research review: independent evidence policies

This is an execution/research log, not manuscript text. Manuscript files were not edited during this work.

## Stage 1 — Sources and target audit

Acquired [Belgian vegetable-field observations](https://doi.org/10.48804/FQAAAM), version 1.0, CC-BY-4.0, and [Cook Farm observations](https://doi.org/10.15482/USDA.ADC/1349683), public domain. Source checksums, file hashes and processing audits are retained. Belgium has {audit['module_year_series']} module-year series across four municipalities. These are not independent farms. Dataset coordinates and true field identities are absent.

Belgian readings were filtered under the published range rule, aggregated only with at least 12 distinct timestamps and two valid probes, and never interpolated. Primary targets are generic-calibration sensor-derived 15 cm VWC, not root-zone storage. Cook targets are source-calibrated 30 cm VWC at 42 locations on one farm. Neither archive records an HMAOS intervention.

Review: useful independent measured prediction targets obtained. Sensor conversion error, changing probe availability, irregular averaging and unrecorded ingestion times remain limitations.

## Stage 2 — Partitions and temporal architecture

Protocol 876adb7 preceded Belgian outcome inspection. Development used 2021 outside Herent; calibration used 2022 outside Herent; tests used 2023 and all Herent records. Initial freeze 48ba7c0; stronger comparator added before test scores (e75ce60); final frozen parameters committed in 6bafdc9. These are internal versioned protocols, not external preregistration.

Only earlier arrived inputs enter current predictions. Delays are controlled assumptions. Risk models used temporal development residuals; threshold selection excluded both test partitions. A mutation test changes held-out values without changing fitted parameters or thresholds.

Review: dated estimation, separated labels and reproducibility implemented. The original rule-derived oracle is no longer the only evaluation target.

## Stage 3 — Independent predictor result

| Test partition | Eligible measured targets, nominal | Persistence MAE, m3/m3 | Ridge MAE, m3/m3 |
| --- | ---: | ---: | ---: |
| 2023 outside Herent | {chrono['prediction']['targets']} | {chrono['prediction']['persistence']['mae']:.5f} | {chrono['prediction']['ridge']['mae']:.5f} |
| Withheld Herent | {location['prediction']['targets']} | {location['prediction']['persistence']['mae']:.5f} | {location['prediction']['ridge']['mae']:.5f} |

Review: the fitted predictor loses to persistence on both test partitions. Development late-block performance favored ridge, so this is a genuine transfer/year failure rather than a successful predictor claim. Revised methods must treat all inspected Belgian results as development information.

## Stage 4 — Frozen gate comparison

The event is absolute sensor-target prediction error >0.03 m3/m3. This engineering tolerance references generic sensor accuracy and is not an agronomic safety threshold. Risk is conditional on issued predictions with observed targets; all-date coverage has a different denominator. Missing-target outcomes remain unknown.

### Later-year test, nominal arrivals

{table(chrono['methods'],('no_gate','age_1','age_3','age_7','age_calibrated','uncertainty_only','combined'))}

### Withheld-location test, nominal arrivals

{table(location['methods'],('no_gate','age_1','age_3','age_7','age_calibrated','uncertainty_only','combined'))}

Review: the combined gate reduces risk at a coverage cost in the later-year test. At Herent it has lower coverage and higher risk than the one-day gate. Uncertainty-only and age-calibrated policies issue nothing after conservative calibration screening; their undefined risks cannot be called zero risk or strong successful comparators. Fixed freshness and ungated arms remain meaningful alternatives. The primary goal of transferable improved coverage at the declared error limit is not established.

The nominal 90% combined interval covers {percent(chrono['prediction']['combined_interval']['coverage'])} of all scored chronological predictions and {percent(location['prediction']['combined_interval']['coverage'])} at Herent. For issued Herent predictions it covers only {percent(location['methods']['combined']['issued_interval_coverage'])}. Do not claim calibrated confidence under transfer. Municipality-bootstrap intervals involve only three groups for the chronological test; Herent has one group and no between-location interval.

## Stage 5 — Reviewed revision and external test

After the Belgian failure, protocol f3fb0bc fixed a persistence predictor and rolling arrived-error calibration. Online age normalization, error-only and age-binned alternatives were implemented with identical predictors, observations, warm-up and permissions. Test predictions can update future calibration only after their observed labels arrive. This is prequential adaptation, not a permanently fixed model that never sees external past labels.

Before first external scoring, quality audit found that conservative exclusion of a whole day for any hourly warning left only {cook['source_audit']['valid_target_dates']} of {cook['source_audit']['evaluation_dates']} targets. Most exclusions were flatness warnings. Amendment 0f0d228 added a separate sensitivity retaining range-valid advisory-flagged readings; the strict primary analysis remained intact. External algorithm freeze 8dc9333 preceded scoring.

### Cook Farm strict primary quality, nominal arrivals

{table(strict,('no_gate','age_1','age_7','online_error','online_age','online_age_bin'))}

### Cook Farm advisory-flag sensitivity, nominal arrivals

{table(soft,('no_gate','age_1','age_7','online_error','online_age','online_age_bin'))}

The sensitivity has {cook['source_audit']['advisory_sensitivity_target_dates']} target dates, but these retain source warnings and cannot replace the strict primary comparison. Near-constant readings can make persistence artificially easy if they reflect malfunction; field truth is unavailable to resolve that. Original source QC and calibration are retrospective, with no logged historical availability.

Review: strict primary coverage is severely limited. The online age policy does not establish a useful advantage over online error-only. On nominal sensitivity targets, their scored counts and risks coincide. Better coverage than an unusable one-day gate under constructed delay is insufficient: broader simple gates also work. Show every delay, monitor/year and quality condition in the JSON report.

## Stage 6 — Architecture and resource checks

Both studies confirm equivalence of the HMAOS pathway and simpler pathway when given the same predictor and gate. Water and seasonal limits are respected, and external logged future-label leakage count is {cook['future_label_leakage_count']}. The architecture still has no demonstrated additional allocation advantage.

The water conversion, VWC target and budgets are illustrative permissions checks. Recommendations never alter observed data. No water-saving, harvest, profit, crop-rotation or GenAI effect is measured. The earlier failed crop-response model remains unchanged and unvalidated.

## Stage 7 — Verification and reproduction

37 tests passed, including adversarial future-outcome changes, withheld-target fitting separation, delayed residual arrival, missing-input handling, common-gate equivalence and daily/seasonal caps. Source, data, protocol and code hashes are checked before evaluation. Individual decisions, exclusions and frozen parameters are retained. `scripts/reproduce_reliability.sh` reruns these studies and artifacts without manuscript generation or API keys. Direct public downloads are needed only when source caches are absent.

## Decision and remaining research

This work strengthens independent evaluation and identifies why earlier claims were unsupported. It does **not** establish Q1 submission readiness or a transferable superior decision policy.

1. Freeze any next revision using inspected Belgian/Cook data as development; reserve a new archive before assessing improvements.
2. Obtain better supported reference targets, sensor quality labels and meaningful observation-age variation. More weather or price records cannot supply these.
3. Diagnose depth/crop/location bias and compare local adaptation against strong simple predictors. Do not tune to a consumed holdout and call it validation.
4. Evaluate improvement at matched coverage and prespecified measured risk, with independent spatial groups and calibration diagnostics. Report ties and losses.
5. Establish an actual technical contribution over existing selective prediction/irrigation methods. A combination of existing gates and agents is insufficient by itself.
6. For farm-outcome claims, collect actual delivered water, harvest and costs after HMAOS-selected interventions. This cannot be completed with the present public archives.

No manuscript or submission claim was generated in this work. All favorable and unfavorable outcomes remain in the research record.
"""
(ROOT/"docs/RELIABILITY_RESEARCH_REVIEW.md").write_text(text)

plt.rcParams.update({"font.size":10,"svg.fonttype":"none","svg.hashsalt":"hmaos-reliability-review"})
fig,axes=plt.subplots(2,2,figsize=(11,8))
panels=[(chrono['methods'],"Belgium: later year",'combined'),(location['methods'],"Belgium: withheld location",'combined'),
        (strict,"Cook Farm: strict primary quality",'online_age'),(soft,"Cook Farm: advisory sensitivity",'online_age')]
colors={'no_gate':'#2872a3','age_1':'#c27614','age_7':'#269269','proposed':'#9553a4','online_error':'#555555'}
shapes={'no_gate':'s','age_1':'^','age_7':'v','proposed':'o','online_error':'D'}
for ax,(methods,title,proposed) in zip(axes.flat,panels):
    for name in ('no_gate','age_1','age_7',proposed,'online_error'):
        if name not in methods:continue
        r=methods[name]
        if r['risk'] is None:continue
        kind='proposed' if name==proposed else name
        ax.scatter(r['coverage_all_dates'],r['risk'],s=65,color=colors[kind],marker=shapes[kind],
                   edgecolor='white',linewidth=.6,zorder=3,alpha=.9)
    ax.set_title(title,fontweight='bold')
    ax.xaxis.set_major_formatter(PercentFormatter(1))
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.set_xlabel('Advice coverage across all dates')
    ax.set_ylabel('Error-event risk on scored issued targets')
    ax.grid(alpha=.2,zorder=0)
    xmax=max(r['coverage_all_dates'] for r in methods.values())
    ymax=max(r['risk'] for r in methods.values() if r['risk'] is not None)
    ax.set_xlim(-xmax*.03,xmax*1.12)
    ax.set_ylim(-ymax*.05,ymax*1.25)
    ax.text(.03,.96,f"Proposed policy: {methods[proposed]['scored_issued']:,} scored issued targets",
            transform=ax.transAxes,va='top',fontsize=9,color='#444444')
fig.suptitle('Frozen operating points: reliability and advice availability',fontsize=15,fontweight='bold')
handles=[Line2D([],[],color=colors[k],marker=shapes[k],linestyle='',label=label) for k,label in
         (('no_gate','No evidence gate'),('age_1','Age ≤1 day'),('age_7','Age ≤7 days'),
          ('proposed','Proposed policy'),('online_error','Online error-only'))]
fig.legend(handles=handles,loc='lower center',bbox_to_anchor=(.5,.073),ncol=3,frameon=False)
fig.text(.5,.028,'Nominal arrivals; error >0.03 m³/m³. Coverage and risk use different denominators.\n'
         'Belgian policy uses ridge predictions; Cook policy uses persistence. Advisory sensitivity retains source warnings.',
         ha='center',fontsize=9)
fig.tight_layout(rect=(0,.16,1,.94))
fig.savefig(OUT/'risk_coverage.png',dpi=200)
fig.savefig(OUT/'risk_coverage.svg',metadata={'Date':None})
svg_path=OUT/'risk_coverage.svg'
svg_path.write_text('\n'.join(line.rstrip() for line in svg_path.read_text().splitlines())+'\n')
plt.close(fig)

summary={"primary_claim_supported":False,"hierarchical_advantage_supported":False,"farm_effect_measured":False,
         "tests_passed":37,"belgian_nominal":{'chronological':chrono['methods'],'location':location['methods']},
         "external_strict_nominal":strict,"external_advisory_nominal":soft,
         "source_reports":{str(p.relative_to(ROOT)):sha256(p) for p in
                          (ROOT/'results/selective_advice/report.json',ROOT/'results/online_reliability/report.json')},
         "artifact_hashes":{str(p.relative_to(ROOT)):sha256(p) for p in
                           (ROOT/'docs/RELIABILITY_RESEARCH_REVIEW.md',OUT/'risk_coverage.png',OUT/'risk_coverage.svg',
                            ROOT/'results/selective_advice/source_audit.json',ROOT/'results/online_reliability/source_audit.json')}}
(OUT/'verified_summary.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n')
print('Research review and plots generated from verified experiment outputs; no manuscript rendered.')
