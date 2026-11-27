from datetime import datetime
from pathlib import Path
import tempfile
import unittest
from openpyxl import Workbook
from hmaos.profile_weather import altitude_pressure,station_weather


class ProfileWeatherTests(unittest.TestCase):
    def test_pressure_matches_fao_example_2(self):
        self.assertAlmostEqual(altitude_pressure(1800),81.8,delta=.1)
        with self.assertRaises(ValueError):altitude_pressure(float('nan'))

    def test_pressure_fallback_does_not_replace_missing_observed_weather(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'weather.xlsx';w=Workbook();s=w.active;s.title='1994 15-minute weather'
            s.append(['Date time','Solar irradiance in W/m2','RH in %','Air temperature in °C','Wind speed in m/s','Air pressure in kPa'])
            s.append([datetime(1994,5,1,13),600,40,25,2,None])
            s.append([datetime(1994,5,1,13,15),None,40,25,2,None]);w.save(path)
            rows,audit=station_weather(path,1994)
            self.assertIsNotNone(rows[datetime(1994,5,1,13)])
            self.assertIsNone(rows[datetime(1994,5,1,13,15)])
            self.assertEqual(audit['altitude_approximated_pressure_intervals'],2)


if __name__=='__main__':unittest.main()
