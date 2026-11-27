"""Check clock metadata without using reserved soil-water outcomes."""
from collections import Counter
from openpyxl import load_workbook
from .bushland_maize_sources import read_clock


def soil_clock_preflight(path):
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        sheets = [s for s in workbook if s.title.endswith('Soil VWC')
                  and not s.title.startswith('Dic.')]
        if len(sheets) != 1:
            raise ValueError('Unique soil metadata sheet required')
        sheet = sheets[0]
        header = tuple(next(sheet.values))
        expected = ('Year', 'DOY', 'Date', 'Time', 'Depth in cm',
                    'Tube no.', 'VWC', 'Location')
        without_clock = tuple(v for v in expected if v != 'Time')
        if header[:7] == without_clock and 'Time' not in header:
            return {'metadata_rows_with_clock': 0,
                    'primary_exclusion': 'whole_side_has_no_recorded_clock_column',
                    'numeric_water_targets_read': False}
        if header[:8] != expected:
            raise ValueError('Reserved schema incompatible')
        # Only the Date/Time columns are returned; VWC never enters this check.
        counts = Counter()
        for _, value in sheet.iter_rows(min_row=2, min_col=3, max_col=4,
                                       values_only=True):
            if read_clock(value) is not None:
                counts['recorded_clock_rows'] += 1
            elif value is None:
                counts['blank_clock_rows'] += 1
            elif str(value).strip() == '#N/A':
                counts['not_available_clock_rows'] += 1
            else:
                counts['other_invalid_clock_rows'] += 1
        count = counts.get('recorded_clock_rows', 0)
        return {'metadata_rows_with_clock': count,
                'clock_cell_counts': dict(counts),
                'primary_exclusion': None if count else 'no_recorded_measurement_clocks',
                'numeric_water_targets_read': False}
    finally:
        workbook.close()
