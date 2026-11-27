"""Develop, freeze, and evaluate reserved years in separate explicit stages."""
import argparse
from collections import defaultdict
from datetime import date, datetime, timedelta
import hashlib
import json
import math
from pathlib import Path
from statistics import mean
import subprocess
from urllib.request import urlopen

from openpyxl import load_workbook
from hmaos.crop_response import maize_sources
from hmaos.soil_water_repair import Parameters, reconstruct, fit_physical, fit_linear, metrics, paired_interval
from hmaos.sources import sha256

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/soil_water_repair'
RAW = ROOT / 'data/raw/soil_water_repair'
PINS = {
    'maize2009': (44334617, '14d06a0b56df9c0fab019d72d6a9ef94'),
    'weather2009': (44334641, '74a4e7d3ea767dfcaa8b091129f168b7'),
    'maize2010': (44334623, '34dec8da9d88e5a89c9c4552d3b43517'),
    'weather2010': (44334647, 'af5de618c40f4930439b623570544eaa'),
}


def numeric(value):
    if value is None:
        return None
    try:
        v = float(value)
        return v if math.isfinite(v) else None
    except (ValueError, TypeError):
        return None


def acquire(role):
    RAW.mkdir(parents=True, exist_ok=True)
    path = RAW / f'{role}.xlsx'
    if not path.exists():
        with urlopen(f'https://ndownloader.figshare.com/files/{PINS[role][0]}',timeout=50) as response:
            body = response.read()
        if hashlib.md5(body).hexdigest() != PINS[role][1]:
            raise ValueError(f'Pinned source mismatch: {role}')
        path.write_bytes(body)
    if hashlib.md5(path.read_bytes()).hexdigest() != PINS[role][1]:
        raise ValueError(f'Cached source mismatch: {role}')
    return path


def experiment(year, maize_path, weather_path):
    """Read only measured deficit, management, ETo and dated planting record."""
    weather = {}
    w = load_workbook(weather_path, read_only=True, data_only=True)
    header = list(w['Daily'].values)[:6]
    if not any('ETo' in str(r[17]) for r in header):
        raise ValueError('Weather column R must explicitly identify grass ETo')
    for cells in w['Daily'].values:
        if isinstance(cells[0], datetime):
            day = cells[0].date()
            if day in weather:
                raise ValueError('Duplicate weather day')
            weather[day] = numeric(cells[17])
    w.close()
    w = load_workbook(maize_path, read_only=True, data_only=True)
    planting_dates = {r[0].date() for r in w['CropLog'].values if isinstance(r[0],datetime)
                      and len(r)>1 and str(r[1]).strip().lower() == 'planting'}
    if len(planting_dates) != 1:
        raise ValueError(f'Unique dated Planting category required: {year}')
    planting = planting_dates.pop()
    groups = {}
    audit = {'year':year,'planting_date':planting.isoformat(),'blank_event_assumption':'no logged event; not confirmed zero',
             'treatments':{},'excluded_treatments':[]}
    for t in range(1,7):
        sheet = w[f'Tmnt{t}']
        header = list(sheet.values)[:4]
        if header[2][0] != 'DOY' or header[2][1] != 'Precip' or header[2][2] != 'Irrig' or header[3][29] != 'Measured' or '105' not in str(header[2][28]):
            raise ValueError('Measured 0–105 cm column AD schema mismatch')
        days = []
        invalid_targets = 0
        invalid_inputs = []
        for cells in sheet.values:
            if not isinstance(cells[0],(int,float)):
                continue
            doy = int(cells[0])
            if doy != cells[0] or not 1 <= doy <= 366:
                raise ValueError('Invalid day of year')
            day = date(year,1,1)+timedelta(days=doy-1)
            if day < planting:
                continue
            rain, irrigation, observed = map(numeric,(cells[1],cells[2],cells[29]))
            blank_rain, blank_irrig = cells[1] is None, cells[2] is None
            if (not blank_rain and rain is None) or (not blank_irrig and irrigation is None):
                invalid_inputs.append(day.isoformat())
            if observed is not None and observed < 0:
                observed = None
                invalid_targets += 1
            elif cells[29] is not None and str(cells[29]).strip() and observed is None:
                invalid_targets += 1
            row = {'date':day.isoformat(),'crop_day':(day-planting).days,
                   'rain_mm':0. if blank_rain else rain,'irrigation_mm':0. if blank_irrig else irrigation,
                   'eto_mm':weather.get(day),'observed_deficit_mm':observed,
                   'blank_management':blank_rain or blank_irrig,
                   'blank_rain':blank_rain,'blank_irrigation':blank_irrig}
            days.append(row)
        measured_dates = [r['date'] for r in days if r['observed_deficit_mm'] is not None]
        # Post-season notes and gaps after the last target are outside the reconstruction.
        if measured_dates:
            days = [r for r in days if measured_dates[0] <= r['date'] <= measured_dates[-1]]
            invalid_inputs = [d for d in invalid_inputs if measured_dates[0] <= d <= measured_dates[-1]]
        dates = [date.fromisoformat(r['date']) for r in days]
        expected = [dates[0]+timedelta(days=i) for i in range(len(days))] if days else []
        bad = dates != expected or not days or invalid_inputs or any(
            r[k] is None or r[k] < 0 for r in days for k in ('rain_mm','irrigation_mm','eto_mm'))
        audit['treatments'][str(t)] = {'days':len(days),'invalid_measured_targets':invalid_targets,
            'blank_rain_days':sum(r['blank_rain'] for r in days),'blank_irrigation_days':sum(r['blank_irrigation'] for r in days),
            'numeric_measured_targets':sum(r['observed_deficit_mm'] is not None for r in days),
            'first_measured_date':measured_dates[0] if measured_dates else None,
            'last_measured_date':measured_dates[-1] if measured_dates else None}
        if bad:
            audit['excluded_treatments'].append({'treatment':t,'reason':'calendar_or_daily_input_failure'})
        else:
            groups[(year,t)] = days
    w.close()
    return groups, audit


def development():
    source = maize_sources(ROOT)
    groups = {}
    for key, days in source['daily'].items():
        first = date.fromisoformat(days[0]['date'])
        groups[key] = [{'date':r['date'],'crop_day':(date.fromisoformat(r['date'])-first).days,
                        'rain_mm':r['precip_gross_mm'],'irrigation_mm':r['irrigation_gross_mm'],'eto_mm':r['eto_mm'],
                        'observed_deficit_mm':r['measured_deficit_mm'],'blank_management':False} for r in days]
    extra, audit = experiment(2011,ROOT/'data/raw/crop_repair/maize2011.xlsx',ROOT/'data/raw/crop_repair/weather2011.xlsx')
    groups.update(extra)
    return groups, audit


def develop():
    OUT.mkdir(parents=True,exist_ok=True)
    if (OUT/'freeze_manifest.json').exists():
        raise ValueError('Already frozen; do not overwrite a consumed experiment')
    groups, audit = development()
    dual, single = fit_physical(groups,'dual'), fit_physical(groups,'single')
    linear = fit_linear(groups)
    model = {'development_years':[2011,2012,2013],'dual_parameters':dual['chosen']['parameters'],
             'single_parameters':single['chosen']['parameters'],'linear_coefficients':linear,
             'default_parameters':Parameters().__dict__, 'source_audit_2011':audit,
             'selected_method':'single_fitted' if single['chosen']['objective_mm'] < dual['chosen']['objective_mm'] else 'dual',
             'selection_rule':'lowest equally weighted development-year nominal MAE across calibrated single and dual families; ties prefer dual'}
    (OUT/'frozen_model.json').write_text(json.dumps(model,indent=2,sort_keys=True)+'\n')
    report = {'dual_fit':dual,'single_fit':single,'linear_fit':linear}
    traces = evaluate_groups(groups,model)
    report['development_metrics'] = summarize(traces,model['selected_method'])
    (OUT/'development.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps({k: v for k,v in model.items() if k != 'source_audit_2011'},indent=2))


def evaluate_groups(groups, model):
    results = []
    methods = {'dual':(Parameters(**model['dual_parameters']),'dual',None),
               'single_fitted':(Parameters(**model['single_parameters']),'single',None),
               'single_default':(Parameters(**model['default_parameters']),'single',None),
               'linear_fitted':(Parameters(**model['default_parameters']),'linear',model['linear_coefficients'])}
    schedules = {'nominal':(0,False),'delay3':(3,False),'open_loop':(0,True)}
    for (year,treatment),days in sorted(groups.items()):
        for schedule,(delay,open_loop) in schedules.items():
            shared = None
            for method,(params,kind,linear) in methods.items():
                rows = reconstruct(days,params,kind=kind,linear=linear,extra_delay=delay,open_loop=open_loop)
                for row in rows:
                    row.update(year=year,treatment=treatment,method=method,schedule=schedule)
                results.extend(rows)
                dates = [(r['date'],r['observation_date']) for r in rows]
                if shared is not None and dates != shared:
                    raise ValueError('Comparators have unequal observation information')
                shared = dates
                if method == 'dual':
                    for r in rows:
                        persistent = {**r,'method':'persistence','prediction_mm':r['persistence_mm'],
                                      'deficit_mm':r['persistence_mm'],'mass_residual_mm':None,
                                      'observation_exceeds_capacity':False,'assimilation_deficit_correction_mm':None}
                        for k in ('actual_et_mm','soil_evaporation_mm','effective_supply_mm',
                                  'unaccounted_gross_water_mm','potential_transpiration_or_single_et_mm',
                                  'stress_factor','drainage_mm','evaporation_store_mm'):
                            persistent[k] = None
                        results.append(persistent)
    return results


def summarize(traces,selected_method):
    scored = [r for r in traces if r['observed_deficit_mm'] is not None and r['observed_deficit_mm'] >= 0]
    groups = defaultdict(list)
    for r in scored:
        groups[(r['year'],r['schedule'],r['method'])].append(r)
    report = {}
    for year in sorted({r['year'] for r in scored}):
        report[str(year)] = {}
        for schedule in ('nominal','delay3','open_loop'):
            primary = groups[(year,schedule,selected_method)]
            if not primary:
                raise ValueError('No measured targets for reserved experiment')
            entry = {'selected_method':selected_method,'methods':{},'comparisons':{},'criterion_met':True}
            for method in ('dual','persistence','single_default','single_fitted','linear_fitted'):
                rows = groups[(year,schedule,method)]
                if {(r['treatment'],r['date']) for r in rows} != {(r['treatment'],r['date']) for r in primary}:
                    raise ValueError('Target sets are not matched')
                m = metrics(rows)
                m['by_treatment'] = {str(t):metrics([r for r in rows if r['treatment']==t]) for t in sorted({r['treatment'] for r in rows})}
                # Strict sensitivity requires every intervening day to have numeric management.
                strict = [r for r in rows if r['intervening_management_fully_numeric']]
                m['strict_numeric_management_sensitivity'] = metrics(strict) if strict else {'targets':0,'mae_mm':None}
                entry['methods'][method] = m
                if method != selected_method:
                    improvement = 1 - metrics(primary)['mae_mm']/m['mae_mm'] if m['mae_mm'] else None
                    interval = paired_interval(primary,rows)
                    passed = improvement is not None and improvement >= .10 and interval[0] > 0
                    entry['comparisons'][method] = {'relative_mae_improvement':improvement,
                        'baseline_minus_selected_95pct_calendar_block_interval_mm':interval,'criterion_met':passed}
                    entry['criterion_met'] &= passed
            report[str(year)][schedule] = entry
    return report


def freeze():
    if (OUT/'freeze_manifest.json').exists():
        raise ValueError('Freeze already exists')
    if not (OUT/'frozen_model.json').exists():
        raise ValueError('Run development first')
    # Download opaque pinned workbooks; no target parser is invoked before this freeze.
    sources = [acquire(role) for role in PINS]
    paths = ['docs/SOIL_WATER_REPAIR_PROTOCOL.md','src/hmaos/soil_water_repair.py',
             'src/hmaos/crop_response.py','src/hmaos/usda_maize.py','src/hmaos/sources.py',
             'tools/run_soil_water_repair.py','results/soil_water_repair/frozen_model.json',
             'results/soil_water_repair/development.json','data/raw/crop_repair/maize2011.xlsx',
             'data/raw/crop_repair/weather2011.xlsx','data/raw/crop_repair/dictionary.xlsx',
             'data/raw/usda_maize/2012-2013_Maize_Compiled_database.xlsx']
    paths.extend(str(p.relative_to(ROOT)) for p in sources)
    manifest = {'status':'frozen_before_2009_2010_target_inspection','commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                'test_years':[2009,2010],'hashes':{p:sha256(ROOT/p) for p in paths},
                'file_pins':PINS,'source_doi':'10.15482/USDA.ADC/1254006'}
    (OUT/'freeze_manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    print('Frozen without parsing reserved numerical targets.')


def evaluate():
    manifest = json.loads((OUT/'freeze_manifest.json').read_text())
    for p, expected in manifest['hashes'].items():
        if sha256(ROOT/p) != expected:
            raise ValueError(f'Frozen file changed: {p}')
    model = json.loads((OUT/'frozen_model.json').read_text())
    groups = {}
    audits = []
    for year in (2009,2010):
        new, audit = experiment(year,acquire(f'maize{year}'),acquire(f'weather{year}'))
        groups.update(new);audits.append(audit)
    traces = evaluate_groups(groups,model)
    results = summarize(traces,model['selected_method'])
    report = {'status':'frozen_two_unseen_experiment_conditional_soil_water_test','freeze_manifest_sha256':sha256(OUT/'freeze_manifest.json'),
              'results':results,'source_audits':audits,'development_years':[2011,2012,2013],'reserved_test_years':[2009,2010],
              'selected_method':model['selected_method'],
              'primary_nominal_criterion_met_both_years':all(results[str(y)]['nominal']['criterion_met'] for y in (2009,2010)),
              'independent_farms':1,'targets_are_treatment_means':True,'prospective_forecasts':False,
              'validated_for_intervention_planning':False,'hmaos_farm_effect_measured':False,
              'limitations':['Same farm, earlier experiments; years and treatment means are not independent farms.',
                 'Conditional blank-event assumption; measurement end-of-day and release times are assumed.',
                 'Recorded current-day weather and original irrigation are supplied; this is reconstruction, not a forecast before weather is known.',
                 'Simplified fixed-depth and crop-calendar balance, not AquaCrop or the full FAO dual-coefficient procedure.',
                 'Fitted effective parameters and statistical measurement corrections are not measured physical fluxes.',
                 'No HMAOS interventions, crop-response gains, profits, independent-site transfer, or new theoretical algorithm established.',
                 'Earlier 2011 soil-water and Texas transfer failures remain in their original reports.']}
    (OUT/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    (OUT/'daily_predictions.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in traces))
    print(json.dumps({'primary_nominal_criterion_met_both_years':report['primary_nominal_criterion_met_both_years'],
                      'by_year':{y:{s:{m:v['mae_mm'] for m,v in e['methods'].items()} for s,e in r.items()} for y,r in results.items()}},indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage',choices=('develop','freeze','evaluate'))
    {'develop':develop,'freeze':freeze,'evaluate':evaluate}[parser.parse_args().stage]()
