"""Research-stage review from audited outputs, without manuscript generation."""
import json
from pathlib import Path
from hmaos.sources import sha256

ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/'results/replacement_site'
EXT=ROOT/'results/external_retrieval'
site=json.loads((SITE/'report.json').read_text())
report=json.loads((EXT/'report.json').read_text())
audit=json.loads((EXT/'audit.json').read_text())
if audit['status']!='passed':raise ValueError('External retrieval audit failed')
for name,digest in audit['output_hashes'].items():
    if sha256(EXT/name)!=digest:raise ValueError('Audited retrieval output changed')
for name,digest in site['code_hashes'].items():
    if sha256(ROOT/name)!=digest:raise ValueError('Site-screening code changed')
sites=site['sites'];eligible=sum(v['primary_depth_eligible'] for v in sites.values())
shallow={k:v['plot_years_supported_to_60cm'] for k,v in sites.items() if v['plot_years_supported_to_60cm']}
hydraulic_rows='\n'.join(f'| {name} | {count} |' for name,count in shallow.items())
metric_names={'author_document_hit_at_1':'Source document among first 1 chunk',
              'author_document_hit_at_3':'Source document among first 3 chunks',
              'author_document_hit_at_5':'Source document among first 5 chunks',
              'author_document_reciprocal_rank_at_5':'Document reciprocal rank, truncated at 5 chunks'}
metric_rows=[]
for metric,label in metric_names.items():
    old=report['methods']['hmaos_substring'][metric];new=report['methods']['bm25'][metric]
    low,high=report['bm25_minus_hmaos_cluster_bootstrap_intervals'][metric]
    if 'hit' in metric:
        cells=[f'{100*old:.1f}%',f'{100*new:.1f}%',f'{100*(new-old):+.1f} percentage points',
               f'{100*low:+.1f} to {100*high:+.1f} percentage points']
    else:cells=[f'{old:.3f}',f'{new:.3f}',f'{new-old:+.3f}',f'{low:+.3f} to {high:+.3f}']
    metric_rows.append('| '+label+' | '+' | '.join(cells)+' |')
sub_rows=[]
for kind,n in sorted(audit['question_types'].items()):
    values=[report['subgroups'][kind][m]['author_document_hit_at_5'] for m in ('hmaos_substring','bm25')]
    sub_rows.append(f'| {kind} | {n} | {100*values[0]:.1f}% | {100*values[1]:.1f}% |')
log=(EXT/'test_log.txt').read_text()
if 'Ran 72 tests' not in log or not log.rstrip().endswith('OK'):
    raise ValueError('Expected completed software verification log')
text=f'''# Replacement-site screening and novelty review

3 October 2026. Research review; no manuscript has been generated or edited.

## Decision after this stage

The citation-search component now has a frozen external comparison and a stronger optional lexical implementation. Independent soil-water validation and an original, useful HMAOS decision contribution remain unresolved. These findings do not establish Q1 submission readiness, yield improvement, water savings or profit.

## 1. Replacement soil-water data: screening completed, primary evaluation blocked

The outcome reservation was committed before acquiring candidate archives. Only source descriptions, schemas, independent hydraulic properties and management/timing metadata were inspected. Numerical measured sensor VWC, ET and harvest outcomes in these candidate archives remain uninspected. Full archive bodies may have been downloaded and hashed opaquely; acquisition does not mean outcome analysis.

[Sustainable Corn CAP](https://doi.org/10.15482/USDA.ADC/1411953) provides measured soil-retention inputs, bulk density and plot identifiers. The audit screened **{len(sites)} site identifiers**, found **{eligible}** supporting the unchanged **160 cm** target, and **{len(shallow)}** with at least one internally complete **0–60 cm** hydraulic profile. Horizons were matched within the same site, plot and year; unrelated profiles were never combined. These counts describe hydraulic-input eligibility only, not complete evaluation eligibility.

| Site identifier | Plot/year groups with complete 0–60 cm hydraulic inputs |
|---|---:|
{hydraulic_rows}

Field capacity uses the source's 33 kPa retention measurement; wilting point uses 1500 kPa. Saturation is unavailable: porosity estimated as 1 − bulk density / 2.65 g/cm³ is explicitly an assumption, not measured saturation. Source-specific uncertainty and the appropriateness of 33 kPa as field capacity remain to be assessed.

The [sensor portal](https://datateam.agron.iastate.edu/cscap/plot_decagon.phtml) specifies local, daylight-saving-aware clocks and varying observation intervals/depths. Available observations within each aggregation period are averaged even when holes exist. Consequently, daily means cannot automatically be treated as complete daily observations. Some sites use tile drainage, and probe locations can represent wetter parts of a field. The [archive metadata](https://api.figshare.com/v2/articles/24851877) warns that probes lacked soil-specific calibration. These limitations must enter the observation model and validation interpretation.

The FieldOperations sheet does not provide a complete explicit irrigation event series. Separate source notes document irrigation at some sites. Missing operation rows therefore cannot establish zero irrigation at another site. Not every hydraulically promising identifier appears in the sensor portal, and sensors may represent a management zone rather than the hydraulic sample plot.

[Bulindi Uganda maize](https://data.mendeley.com/datasets/p5dwgpcx3c/2), DOI 10.17632/p5dwgpcx3c.2, remained unavailable through the tested file endpoints (HTTP 403). Its eligibility is unverified, not scientifically rejected. No numerical outcomes were used to select a replacement site.

**Review:** This stage improves input provenance and explains the depth mismatch. It provides no fresh physical accuracy result. A 60 cm test would require a separately specified state, lower-boundary treatment, observation operator and crop/root assumptions before outcome access. It cannot silently replace the failed or blocked 160 cm study. Published Texas soil properties refined against historical water observations remain distinct from these measured retention inputs; earlier Texas results remain development evidence.

## 2. External citation-retrieval experiment: completed

Use [AgriAdviceQA](https://github.com/daan-ds/AgriAdviceQA), introduced in [Di Scala and De Boer (2026)](https://journals.sagepub.com/doi/10.3233/FAIA260518). Its questions are author-created from public agricultural documents; this is an external author-labelled benchmark, not farm sensor data or an HMAOS intervention. The associated expert user study does not establish exhaustive expert relevance judgements for every source label.

Source commit: `f1b9c91f21507918daa7949d0b15f14cbd41b30a`. The corpus contains 3,385 documents and **{report['corpus_chunks']:,} chunks**. Both methods receive identical question text and corpus titles/text. Benchmark answers, reference snippets, titles and source IDs are excluded from ranking inputs. The test compares exact existing substring-ranking semantics against standard BM25, k1=1.2, b=0.75. No parameter fitting, label-based selection, language model or metadata enrichment was performed. [BM25 is established prior art](https://doi.org/10.1561/1500000019).

The method implementation was committed at `0f19a38`. Its hashes and masked queries were committed at `614f048` before predictions and label scoring. Predictions were written before reference IDs were used to calculate outcomes. A separate audit recomputed every case score, aggregate, subgroup and bootstrap interval from the saved ranks and literal author IDs, and verified frozen hashes.

**{report['eligible_questions']}/{report['questions']} questions** have literal reference IDs present in the corpus. QIDs 9 and 61 are excluded because their reference IDs are absent; no favourable remapping was attempted. The retained questions share **{report['source_groups']} reference documents**. Bootstrap intervals use 2,000 paired resamples of those document groups, seed 20261003. They express uncertainty within this benchmark, not confidence in transfer to Indian farm decisions.

| Metric | Existing HMAOS substring | BM25 | Paired difference | 95% document-cluster bootstrap interval |
|---|---:|---:|---:|---:|
{chr(10).join(metric_rows)}

Ranks are **chunk positions**; a hit means the chunk belongs to the author-labelled document. Multiple chunks from the same source can occupy the ranked list. This is neither document-deduplicated ranking nor exact relevant-snippet matching. The label has finite source coverage; an unlabelled document is not automatically false or useless evidence. No exact context metric was reported because only the document-ID matching protocol was implemented. These scores should not be compared numerically with the source paper's dense-retrieval results without matching corpus fields, labels and rank definitions.

| Question type | Questions | Existing source-document hit within 5 chunks | BM25 source-document hit within 5 chunks |
|---|---:|---:|---:|
{chr(10).join(sub_rows)}

**Review:** BM25 is a useful citation-search improvement on this fixed public benchmark. Advice questions remain substantially harder than information questions. Many first results still miss the author's source. Document retrieval does not measure answer faithfulness, source applicability to a particular farm, calibrated abstention or action quality. The optional `retrieve_bm25` function preserves the evidence-entry interface; production decision paths were not changed by this experiment. Existing retrieval-on/off action equivalence remains visible. Benchmark labels are now consumed; subsequent tuning requires a new untouched evaluation.

## 3. Targeted prior-art check: novelty is still a hypothesis

This is a focused comparison of six relevant primary publications, not an exhaustive review of every top journal article. CEA publisher previews and the Wageningen record establish abstract-level overlap; the open papers/repository support the other scope descriptions. No claim about a paper's unreported experiments is inferred from its abstract. No journal percentile was used as an acceptance rule.

| Primary source | Capability already demonstrated or studied | Consequence for HMAOS |
|---|---|---|
| [Conde et al., 2024, CEA, 108640](https://www.sciencedirect.com/science/article/pii/S0168169924000310), DOI 10.1016/j.compag.2024.108640 | Adaptive/predictive irrigation support incorporating forecasts, soil water and human intervention | Combining a water balance, planner and human constraints alone is insufficient novelty. |
| [Svensen et al., 2024, CEA, 108578](https://research.wur.nl/en/publications/chance-constrained-stochastic-mpc-of-greenhouse-production-system/), DOI 10.1016/j.compag.2023.108578 | Greenhouse control with parametric uncertainty and chance constraints | Uncertainty-aware resource control is established; a new method or convincingly useful comparative finding is needed. |
| [Camporese et al., 2021](https://www.frontiersin.org/journals/water/articles/10.3389/frwa.2021.627551/full), DOI 10.3389/frwa.2021.627551 | Maize irrigation informed by soil-moisture monitoring and hydrological modelling | Sensor/model integration alone is insufficient; physical validation must be comparable in purpose and honest about measurement limitations. |
| [MY SIRR, SoftwareX, 2017](https://github.com/ElsevierSoftwareX/SOFTX-D-15-00079), DOI 10.1016/j.softx.2017.04.005 | Parsimonious soil-water/crop modelling and irrigation assessment under variable hydroclimatic forcing | A new harvest equation or simple water balance is not automatically a research contribution. |
| [Wang et al., 2026](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2026.1802748/full), DOI 10.3389/fpls.2026.1802748 | Condition-aware retrieval for tomato management using cultivation/environment context | Condition-aware agricultural retrieval is already studied; adding crop metadata or citations alone is insufficient novelty. |
| [Di Scala and De Boer, 2026](https://journals.sagepub.com/doi/10.3233/FAIA260518), DOI 10.3233/FAIA260518 | Agricultural advice benchmark, retrieval/generation comparisons and expert trust assessment | An agricultural RAG benchmark or traceability claim alone is insufficient; this project's BM25 comparison is a diagnostic contribution. |

A candidate question to investigate is: **Can a system decide when to issue constrained agricultural advice using both observation uncertainty and source applicability, with better advice coverage at a prespecified reliability level than equally informed simple methods?** This combines known ideas; originality and useful performance remain to be demonstrated. The 18-role roster can organize software but is not yet an experimentally supported scientific advantage.

## 4. Next experiment gates, in order

1. **Complete input eligibility.** Verify one exact plot/management-zone identity, observation calibration, independent rain/weather and documented irrigation regime. Either obtain independently supported full-depth properties or declare a shallower task before targets. If these cannot be supported, retain an availability limitation rather than invent missing events.
2. **Freeze a physical test.** Fix crop geometry, root assumptions, lower-boundary processes, update/arrival times, coefficients, exclusions and paired uncertainty units. Compare the same observations/information against persistence, a linear predictor and the frozen simple water-balance alternatives. Score a new site's outcomes once and preserve losses.
3. **Test advice reliability separately.** Build independently labelled source-applicability and evidence-sufficiency cases from observed records where possible. HMAOS and simple rules receive the same gate, inputs and budgets. Prespecify coverage, unsupported advice, excessive abstention, constraint violations and runtime; human/agronomic judgement cannot be replaced by the method's own rules.
4. **Isolate any retrieval/planner effect.** A better citation search is not evidence for different justified actions. Test planner on/off and retrieval on/off independently only after retrieval has an explicit pre-decision role. Compare against exact metadata lookup and equally informed BM25; preserve action equivalence if it persists.
5. **Make a research decision.** If the system remains equivalent to simpler methods, report a reproducible methods/case-study result with those limits. A simulation study can be publishable in principle, but this project still needs a validated model and a defensible contribution. Measured farm benefits require an intervention; no such trial is available here.

## 5. Verification and reproducibility

- **72 software tests passed.** These establish software checks, including legacy retriever equivalence and profile screening; they do not validate agricultural effects.
- Both new reproduction scripts were executed successfully. Input bodies are pinned by immutable source identifiers and checksums. Numerical candidate soil-water targets remain reserved.
- Source-screening outputs: `results/replacement_site/report.json`, `independent_hydraulic_inputs.json`, and saved source metadata. Run `bash scripts/reproduce_replacement_screening.sh`.
- Retrieval outputs: `results/external_retrieval/freeze_manifest.json`, `ranked_predictions.json`, `case_scores.json`, `report.json`, `audit.json`, and test/reproduction logs. Run `bash scripts/reproduce_external_retrieval.sh`.
- Raw archives are local acquisition caches. Existing Texas freezes, failed/blocked evaluations and manuscript-derived numbers were not regenerated or replaced.
'''
(ROOT/'docs/REPLACEMENT_SITE_AND_NOVELTY_REVIEW.md').write_text(text)
print('Wrote research review from audited outputs; Q1 readiness remains unestablished.')
