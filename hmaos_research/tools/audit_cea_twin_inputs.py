"""Audit input availability without reading yield or nitrate target files."""
from pathlib import Path
from datetime import datetime, date
import json, hashlib
from collections import Counter
import openpyxl

B=Path(__file__).resolve().parents[1]
O=B/'output/cea_twin_20261026'
p=B/'data/raw/cea_twin_20261026/iowa/Field_Operations.xlsx'
ws=openpyxl.load_workbook(p,data_only=True).active
rows=[]; conflicts=[]; section=''; years={}
for row in ws.iter_rows():
    if row[0].value:
        section=str(row[0].value).strip()
    header={c.column:c.value for c in row if isinstance(c.value,int) and 2010<=c.value<=2024}
    if header:
        years=header
        continue
    if not years or not row[1].value:
        continue
    for col,year in years.items():
        cell=row[col-1]; value=cell.value
        if value is None:
            continue
        item=dict(system=section,operation=str(row[1].value),column_year=year,
                  cell=cell.coordinate,raw_value=value.isoformat() if hasattr(value,'isoformat') else str(value),
                  excel_number_format=cell.number_format,interpreted_date=None)
        if isinstance(value,(datetime,date)):
            item['interpreted_date']=date(year,value.month,value.day).isoformat()
            item['interpretation']='header year plus displayed month and day; raw date retained'
            if value.year!=year:
                conflicts.append(dict(cell=cell.coordinate,column_year=year,encoded_year=value.year,
                                      number_format=cell.number_format))
        else:
            item['interpretation']='unresolved string; may encode multiple operations or crop qualifiers'
        rows.append(item)
report=dict(status='NOT_READY_FOR_CALIBRATION',scope='input and metadata only; no yield or nitrate target files read',
            recorded_operations=len(rows),excel_year_conflicts=len(conflicts),
            interpretation_note='The observed m/d;@ format omits the year. Header-year interpretation is transparent and provisional, not proof of source corruption.',
            single_date_interpretations=sum(r['interpreted_date'] is not None for r in rows),
            unresolved_strings=sum(r['interpreted_date'] is None for r in rows),
            systems=dict(Counter(r['system'] for r in rows)),conflicts=conflicts,operations=rows,
            missing_or_unresolved=['independent soil hydraulic profile and initial water/mineral N',
                                  'crop/cultivar parameters and harvest moisture basis',
                                  'daily meteorological forcing with provenance',
                                  'manure composition, mineral fractions and decomposition age',
                                  'plot-level treatment mapping and replanting semantics',
                                  'tile drainage versus simulated profile-loss observation operator',
                                  'weed/pest effects not represented by the selected crop model'],
            source_sha256=hashlib.sha256(p.read_bytes()).hexdigest())
(O/'iowa_input_audit.json').write_text(json.dumps(report,indent=2))
print(json.dumps({k:v for k,v in report.items() if k not in ['operations','conflicts']},indent=2))
