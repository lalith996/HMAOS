from datetime import date, datetime, time
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from openpyxl import Workbook
from hmaos.profile_metadata import soil_clock_preflight
from tools.run_profile_water_1994 import calendar_1994
from tools import run_profile_water_1994 as runner


class ProfileMetadataTests(unittest.TestCase):
    def source(self, path, clocks, water='not-an-outcome-to-parse'):
        workbook=Workbook();sheet=workbook.active;sheet.title='1994 W Maize Soil VWC'
        sheet.append(['Year','DOY','Date','Time','Depth in cm','Tube no.','VWC','Location'])
        for clock in clocks:
            sheet.append([1994,121,datetime(1994,5,1),clock,10,1,water,'NW'])
        workbook.save(path)

    def test_all_missing_clock_column_is_unusable(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'source.xlsx'
            self.source(path,[None,'#N/A'])
            result=soil_clock_preflight(path)
            self.assertEqual(result['metadata_rows_with_clock'],0)
            self.assertEqual(result['clock_cell_counts'],{'blank_clock_rows':1,'not_available_clock_rows':1})
            self.assertEqual(result['primary_exclusion'],'no_recorded_measurement_clocks')
            self.assertFalse(result['numeric_water_targets_read'])

    def test_water_values_cannot_change_metadata_eligibility(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'source.xlsx'
            self.source(path,[time(9,30),'#N/A'])
            original=soil_clock_preflight(path)
            self.source(path,[time(9,30),'#N/A'],water=999999999)
            self.assertEqual(soil_clock_preflight(path),original)
            self.assertEqual(original['metadata_rows_with_clock'],1)

    def test_absent_clock_header_does_not_invent_times(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'source.xlsx'
            workbook=Workbook();sheet=workbook.active;sheet.title='1994 E Maize Soil VWC'
            sheet.append(['Year','DOY','Date','Depth in cm','Tube no.','VWC','Location'])
            sheet.append([1994,121,datetime(1994,5,1),10,1,'do not use','NE']);workbook.save(path)
            result=soil_clock_preflight(path)
            self.assertEqual(result['metadata_rows_with_clock'],0)
            self.assertEqual(result['primary_exclusion'],'whole_side_has_no_recorded_clock_column')

    def test_calendar_keeps_different_lysimeter_planting_and_rejects_conflicts(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'calendar.xlsx';workbook=Workbook();sheet=workbook.active
            sheet.append(['Date','DOY','Action/Activity'])
            sheet.append([datetime(1994,4,13),103,'Planted NW field & Lysimeter'])
            sheet.append([datetime(1994,4,14),104,'Planted SW Lysimeter and field'])
            workbook.save(path)
            dates,_=calendar_1994(path,'West')
            self.assertEqual(dates,{'NW':date(1994,4,13),'SW':date(1994,4,14)})
            sheet.cell(3,2,103);workbook.save(path)
            with self.assertRaisesRegex(ValueError,'Planting date/DOY conflict'):
                calendar_1994(path,'West')

    def test_failed_metadata_gate_prevents_freeze_and_target_access(self):
        with tempfile.TemporaryDirectory() as directory:
            out=Path(directory);(out/'selected_model.json').write_text('{}')
            with patch.object(runner,'OUT',out), patch.object(runner,'preflight',return_value={
                    'primary_timestamp_test_eligible':False}), patch.object(runner,'load_year') as loader:
                with self.assertRaisesRegex(ValueError,'no numerical soil-water targets accessed'):
                    runner.freeze()
                loader.assert_not_called()
            self.assertFalse((out/'freeze_manifest.json').exists())


if __name__=='__main__':unittest.main()
