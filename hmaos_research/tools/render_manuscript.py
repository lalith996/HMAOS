"""Render all manuscript result numbers and tables from one verified snapshot."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / 'docs/HMAOS_MANUSCRIPT.template.md'
OUTPUT = ROOT / 'docs/HMAOS_MANUSCRIPT_2026.md'


def table(headers, rows):
    return '\n'.join(['| ' + ' | '.join(headers) + ' |',
                      '| ' + ' | '.join('---' for _ in headers) + ' |',
                      *['| ' + ' | '.join(str(v) for v in row) + ' |' for row in rows]])


def values(snapshot):
    reports = snapshot['reports']
    evidence = reports['evidence_replay']
    crop = reports['crop_response']
    planner = reports['irrigation_planner']
    primary = evidence['summary']['hmaos']
    maize = crop['plot_mae_kg_ha']
    ci = evidence['hmaos_coverage_95pct_series_block_interval']
    maincap = planner['primary_season_cap_mm']
    rule = planner['summary'][f'cap_{maincap:g}:capped_rule:retrieval_off']
    horizon = planner['summary'][f'cap_{maincap:g}:horizon_planner:retrieval_off']
    names = {'hmaos': 'HMAOS', 'same_rule_same_gate': 'Same rule, same gate',
             'capped_rule_without_gate': 'Rule without gate', 'fixed_schedule': 'Fixed weekly schedule'}
    comparator_rows = []
    for key, name in names.items():
        r = evidence['summary'][key]
        comparator_rows.append([name, f"{100*r['advice_coverage']:.1f}%", r['correct_abstentions'],
                                r['unwarranted_abstentions'], r['unsupported_decisions'], r['cap_violations']])
    site_rows = []
    for key, group in evidence['by_site_year'].items():
        site, plant, year = key.split(':')
        r = group['hmaos']
        site_rows.append([f"{'Colorado' if site == 'colorado_lirf' else 'Texas'}, {plant}", year,
                          r['cases'], r['sufficient_cases'], f"{100*r['advice_coverage']:.1f}%"])
    sensitivities = []
    for name in ('cap_0', 'cap_4', 'cap_16', 'delay_1', 'delay_3'):
        group = evidence['sensitivity_summary'][name]
        r = group['hmaos']
        sensitivities.append([name.replace('cap_', 'Daily cap, mm: ').replace('delay_', 'Extra delay, days: '),
                              r['cases'], f"{100*r['advice_coverage']:.1f}%", r['unsupported_decisions'], r['cap_violations']])
    faults = evidence['fault_summary']['hmaos']
    sensitivities.insert(0, ['Six controlled faults, pooled', faults['cases'], f"{100*faults['advice_coverage']:.1f}%",
                            faults['unsupported_decisions'], faults['cap_violations']])
    crop_rows = [['Seasonal water-to-grain model', f"{maize['model_grain_kg_ha']:.1f}", 'kg/ha grain; plot-level'],
                 ['Training-year mean baseline', f"{maize['training_mean_grain_kg_ha']:.1f}", 'kg/ha grain; plot-level'],
                 ['Source annual-ET diagnostic', f"{maize['source_et_diagnostic_grain_kg_ha']:.1f}", 'kg/ha grain; retrospective input'],
                 ['Crop water balance', f"{crop['heldout_water_mae_mm']:.2f}", 'mm deficit'],
                 ['Assumed initial-state persistence', f"{crop['initial_depletion_persistence_mae_mm']:.2f}", 'mm deficit']]
    factorial_rows = []
    for policy, retrieval in [('capped_rule', 'off'), ('capped_rule', 'on'), ('horizon_planner', 'off'),
                              ('horizon_planner', 'on'), ('fixed_weekly', 'off')]:
        r = planner['summary'][f'cap_{maincap:g}:{policy}:retrieval_{retrieval}']
        factorial_rows.append([policy.replace('_', ' ').title(), retrieval,
                               f"{r['gross_irrigation_mm']:.1f}", f"{r['simulated_actual_et_mm']:.1f}",
                               f"{r['simulated_grain_kg_ha']:.1f}", r['simulated_stressed_days']])
    crop_ci = crop['baseline_minus_model_95pct_treatment_block_interval_kg_ha']
    texas = reports['texas']['summary']['hargreaves_et_mm:every_measurement']
    return {
        'NATURAL_N': str(primary['cases']), 'SUFFICIENT_N': str(primary['sufficient_cases']),
        'ABSTAIN_N': str(primary['correct_abstentions']), 'COVERAGE': f"{100*primary['advice_coverage']:.1f}%",
        'COVERAGE_CI': f"{100*ci[0]:.1f}% to {100*ci[1]:.1f}%", 'SERIES_N': str(evidence['series']),
        'FAULT_N': str(faults['cases']), 'SHUFFLE_N': str(evidence['shuffled_schema_abstentions_on_sufficient_cases']),
        'UNGATED_DIFFERENCES': str(evidence['summary']['hmaos_action_differences_from_ungated']),
        'RETRIEVAL_DIFFERENCES': str(evidence['retrieval_on_off_action_or_abstention_differences']),
        'TRAIN_PLOTS': str(crop['n_training_plots']), 'TEST_PLOTS': str(crop['n_test_plots']),
        'CROP_MAE': f"{maize['model_grain_kg_ha']:.0f}", 'BASELINE_MAE': f"{maize['training_mean_grain_kg_ha']:.0f}",
        'CROP_MAE_DELTA': f"{crop['model_minus_baseline_plot_mae_kg_ha']:.1f}",
        'CROP_CI': f"{crop_ci[0]:.1f} to {crop_ci[1]:.1f}", 'WATER_N': str(crop['heldout_water_targets']),
        'CANDIDATE_N': str(len(crop['parameter_candidates'])),
        'SELECTED_PARAMETERS': ', '.join(f'{label} = {crop["parameters"][key]:g}{unit}' for key, label, unit in (
            ('total_available_water_mm', 'total available water', ' mm'),
            ('irrigation_efficiency', 'irrigation efficiency', ''),
            ('demand_scale', 'demand scale', ''),
            ('readily_available_fraction', 'readily available fraction', ''))),
        'RESPONSE_EQUATION': f"max(0, {crop['response']['intercept_kg_ha']:.2f} + {crop['response']['slope_kg_ha_per_mm']:.5f} × seasonal simulated ET)",
        'MAIN_CAP': f'{maincap:g}', 'DAILY_CAP': f"{planner['daily_cap_mm']:g}",
        'PLANNER_DAYS': str(rule['n_days']), 'PLANNER_DIFFERENCES': str(planner['planner_action_differences'][f'cap_{maincap:g}']),
        'PLANNER_YIELD_DELTA': f"{horizon['simulated_grain_kg_ha']-rule['simulated_grain_kg_ha']:.1f}",
        'TEXAS_MAE': f"{texas['mae_mm']:.2f}", 'TEXAS_BASELINE': f"{texas['persistence_mae_mm']:.2f}",
        'TEXAS_N': str(texas['n_targets']),
        'COMPARATOR_TABLE': table(['Method', 'Coverage', 'Correct abstentions', 'Unwarranted abstentions', 'Unsupported decisions', 'Cap violations'], comparator_rows),
        'SITE_TABLE': table(['Site and crop', 'Year', 'Decisions', 'Sufficient', 'Coverage'], site_rows),
        'SENSITIVITY_TABLE': table(['Condition', 'Cases', 'Coverage', 'Unsupported decisions', 'Cap violations'], sensitivities),
        'CROP_TABLE': table(['Model or comparator', 'Held-out MAE', 'Target and units'], crop_rows),
        'FACTORIAL_TABLE': table(['Policy', 'Retrieval', 'Water, mm', 'Simulated ET, mm', 'Simulated grain, kg/ha', 'Stress days'], factorial_rows),
    }


def render(snapshot):
    tokens = values(snapshot)
    text = TEMPLATE.read_text()
    missing = set(re.findall(r'\{\{([A-Z_]+)\}\}', text)) - tokens.keys()
    if missing:
        raise ValueError(f'Missing template values: {missing}')
    return re.sub(r'\{\{([A-Z_]+)\}\}', lambda match: tokens[match.group(1)], text)


def main():
    snapshot_path = ROOT / 'docs/VERIFIED_RESULTS.json'
    snapshot = json.loads(snapshot_path.read_text())
    text = render(snapshot)
    OUTPUT.write_text(text)
    manifest = {'template_sha256': hashlib.sha256(TEMPLATE.read_bytes()).hexdigest(),
                'snapshot_sha256': hashlib.sha256(snapshot_path.read_bytes()).hexdigest(),
                'manuscript_sha256': hashlib.sha256(OUTPUT.read_bytes()).hexdigest(),
                'result_tokens': values(snapshot)}
    (ROOT / 'docs/MANUSCRIPT_RENDER_MANIFEST.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(f'Rendered {len(manifest["result_tokens"])} result fields from the verified snapshot')

if __name__ == '__main__':
    main()
