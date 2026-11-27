"""Post-test robustness comparator, fitted only on consumed development data."""
from collections import defaultdict
import json
from pathlib import Path
from statistics import mean

from hmaos.crop_response import maize_sources,fit_response,predicted_grain
from hmaos.sources import sha256
from run_crop_repair import heldout_inputs

ROOT=Path(__file__).resolve().parents[1]


def run():
    development=maize_sources(ROOT)
    totals={key:sum(r['precip_gross_mm']+r['irrigation_gross_mm'] for r in rows)
            for key,rows in development['daily'].items()}
    groups=defaultdict(list)
    for r in development['harvests']:groups[(r['year'],r['treatment'])].append(r['observed_grain_kg_ha'])
    pairs=[(totals[k],mean(v)) for k,v in groups.items()]
    coefficients=fit_response(pairs)
    cap=max(y for x,y in pairs)
    daily,harvests,blanks,exclusions=heldout_inputs()
    held_totals={t:sum(r['rain_mm']+r['irrigation_mm'] for r in rows) for t,rows in daily.items()}
    predictions=[{**r,'simple_grain_kg_ha':min(cap,predicted_grain(held_totals[r['treatment']],coefficients))}
                 for r in harvests if r['treatment'] in held_totals]
    report={'status':'post_test_added_robustness_baseline_not_prespecified_primary',
            'definition':'nonnegative linear grain response to total season rain plus recorded irrigation',
            'training_years':[2012,2013],'test_year':2011,'coefficients':coefficients,'cap_kg_ha':cap,
            'test_plots':len(predictions),'mae_kg_ha':mean(abs(r['simple_grain_kg_ha']-r['observed_grain_kg_ha']) for r in predictions),
            'model_primary_report_sha256':sha256(ROOT/'results/crop_repair/report.json'),
            'development_source_sha256':development['source_sha256'],
            'predictions':predictions,'limitations':['Added after primary test inspection; not a confirmatory comparison.',
                'Same conditional blank-event interpretation and crop units as the primary model.',
                'Retrospective observed input totals; not a forecast or a causal policy model.']}
    path=ROOT/'results/crop_repair/simple_baseline.json'
    path.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print('Post-test water-input regression MAE:',report['mae_kg_ha'])


if __name__=='__main__':run()
