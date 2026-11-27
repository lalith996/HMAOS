"""Resolve input syntax and audit compatibility; never opens crop targets."""
from pathlib import Path
import hashlib
import inspect
import json
from collections import Counter
from xml.etree import ElementTree
import openpyxl
import pcse
from pcse.soil.snomin import SNOMIN
from hmaos.twin_inputs import parse_operation_dates

B = Path(__file__).resolve().parents[1]
O = B / 'output/cea_inputs_20261027'
O.mkdir(parents=True, exist_ok=True)


def dump(name, value):
    (O / name).write_text(json.dumps(value, indent=2, default=str, allow_nan=False))


def main():
    old = json.loads((B / 'output/cea_twin_20261026/iowa_input_audit.json').read_text())
    wb = openpyxl.load_workbook(B / 'data/raw/cea_twin_20261026/iowa/Field_Operations.xlsx', data_only=True)
    events = []
    for row in old['operations']:
        parsed = parse_operation_dates(wb.active[row['cell']].value, row['column_year'])
        if parsed['unparsed']:
            raise ValueError(f"Unparsed date text in {row['cell']}")
        for number, event in enumerate(parsed['events'], start=1):
            flags = []
            # C/S are explicitly defined in Metadata_Yield.csv. Do not expand R.
            qualifier = event['annotation'].strip()
            scope = {'C': ['corn'], 'S': ['soybean'], 'C&S': ['corn', 'soybean']}.get(qualifier)
            if scope is None:
                for name in ('Corn', 'Soybean', 'Oat/Alfalfa', 'Alfalfa'):
                    if row['system'] == 'Organic ' + name:
                        scope = [name.lower()]
                        break
            if parsed['encoded_year'] not in (None, row['column_year']):
                flags.append('header_year_interpretation_provisional')
            if 'Conventional' in row['system'] and scope is None:
                flags.append('shared_system_crop_assignment_requires_source_confirmation')
            if event['annotation']:
                flags.append('annotation_retained_not_automatically_interpreted')
            events.append({**row, **event, 'event_index': number,
                           'encoded_year': parsed['encoded_year'], 'crop_scope': scope, 'flags': flags})
    iowa = dict(status='DATE_SYNTAX_NORMALIZED_NOT_CALIBRATION_READY',
                source_sha256=old['source_sha256'], source_cells=len(old['operations']),
                normalized_events=len(events), unparsed_date_cells=0,
                annotated_events=sum(bool(x['annotation']) for x in events),
                events_with_flags=sum(bool(x['flags']) for x in events), events=events,
                remaining=old['missing_or_unresolved'],
                missing_event_policy='Absent cells mean not recorded, never automatically no operation or zero input.',
                replant_policy='(R) is retained; crop reset and failed-crop residue fate require explicit source-backed interpretation.')
    dump('iowa_normalized_events.json', iowa)

    source = Path(inspect.getsourcefile(SNOMIN))
    text = source.read_text()
    expected = ['m2_to_ha = 1e-4', 'NH4[il] = self.params.NH4I[il] * self.m2_to_ha',
                'NO3[il] = self.params.NO3I[il] * self.m2_to_ha', 'Initial amount of NH4-N']
    assert all(x in text for x in expected)
    dump('nitrogen_unit_audit.json', dict(status='RESOLVED_FOR_PINNED_IMPLEMENTATION',
        pcse_version=pcse.__version__, source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        source=str(source), NH4I_basis='kg ammonium-N per hectare per layer',
        NO3I_basis='kg nitrate-N per hectare per layer', state_basis='kg N per square metre',
        conversion_factor=SNOMIN.m2_to_ha,
        evidence=[{'line': i+1, 'text': line.strip()} for i, line in enumerate(text.splitlines())
                  if any(x in line for x in expected)],
        provider_documentation_note='Short provider documentation omits the -N suffix; module documentation and initialization agree on nitrogen mass.'))

    d = B / 'data/raw/cea_inputs_20261027/cirad'
    m = openpyxl.load_workbook(d / 'management.xlsx', data_only=True)
    f = openpyxl.load_workbook(d / 'fertilization.xlsx', data_only=True)
    def records(sheet):
        rows = list(sheet.values)
        return [dict(zip([str(h).strip() for h in rows[0]], row)) for row in rows[1:]
                if any(v is not None for v in row)]
    management = records(m['data_MANAGEMENT'])
    chemistry = records(f['data_CHEM_PROPERTIES'])
    amounts = records(f['data_AMOUNT'])
    dump('cirad_input_screen.json', dict(status='NOT_ELIGIBLE_FOR_FULL_WATER_N_CROP_VALIDATION_YET',
        dataset_doi='10.18167/DVN1/CHZ81W', management_records=len(management),
        chemical_characterization_records=len(chemistry), amendment_amount_records=len(amounts),
        years=sorted(set(r['Year'] for r in management)),
        crops=dict(Counter(r['Crop'] for r in management)),
        chemical_columns=list(chemistry[0]), management_columns=list(management[0]),
        missing_chemistry_cycles=sorted(set(r['Cycle'] for r in management) - set(r['Cycle'] for r in chemistry)),
        blocking_findings=[
            'No delivered irrigation dates or amounts in the downloaded management table.',
            'No NH4/NO3 fractions or organic-material age in the downloaded chemistry table.',
            'Cultivars Mongal tomato, Eden lettuce and Pamela+ carrot need compatible independently supported crop parameters.',
            'Soil hydraulic profile, initial states and daily weather have not been acquired or aligned.',
            'Chemical supplementation includes urea; these records are not evidence of certified organic management.'],
        exposure='Only management, fertilizer chemistry and amount tables read. No crop or soil outcome workbooks downloaded.',
        input_readme={name: [list(row) for row in book['README'].values] for name, book in [('management', m), ('fertilization', f)]}))
    namespace = {'gmd': 'http://www.isotc211.org/2005/gmd', 'gco': 'http://www.isotc211.org/2005/gco'}
    metadata = []
    for path in sorted((O / 'bonares_metadata').glob('*.xml')):
        root = ElementTree.fromstring(path.read_bytes())
        declared = root.find('./gmd:fileIdentifier/gco:CharacterString', namespace).text
        requested = path.stem.removesuffix('_retry')
        title = root.find('.//gmd:identificationInfo//gmd:citation//gmd:title/gco:CharacterString', namespace).text
        metadata.append(dict(requested_id=requested, declared_id=declared, title=title,
                             identity_match=requested == declared,
                             file=str(path.relative_to(B)), sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                             url='https://maps.bonares.de/finder/resources/dataform/xml/' + requested))
    dump('bonares_metadata_identity_audit.json', dict(records=metadata,
        valid_records=sum(r['identity_match'] for r in metadata),
        mismatched_responses=sum(not r['identity_match'] for r in metadata),
        rule='Never use a metadata response whose declared identifier differs from its requested identifier. Preserve failed response and use the separately verified retry.',
        exposure='Metadata only. No measured outcome rows acquired or inspected.'))
    print(json.dumps({'iowa_cells': len(old['operations']), 'iowa_events': len(events),
                      'iowa_annotated_events': iowa['annotated_events'],
                      'cirad_management_records': len(management), 'nitrogen_units': 'resolved'}, indent=2))


if __name__ == '__main__':
    main()
