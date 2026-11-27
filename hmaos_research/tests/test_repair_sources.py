from copy import deepcopy
import csv
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from hmaos.repair_sources import tomato_series
from tools.run_adaptive_repair import fit_reference


class RepairSourceTests(unittest.TestCase):
    def test_withheld_manual_reference_cannot_change_calibration(self):
        rows=[]
        for year,partition in ((2021,'development'),(2022,'calibration'),(2023,'chronological_test')):
            rows.extend({'case':str(i),'partition':partition,'x':.1+i*.01,'y':.02+1.1*(.1+i*.01),
                         'year':year} for i in range(20))
        changed=deepcopy(rows)
        for r in changed:
            if r['partition']=='chronological_test':r['x']=r['y']=.99
        self.assertEqual(fit_reference(rows),fit_reference(changed))

    def test_conflicting_probe_timestamp_is_not_averaged_as_an_extra_observation(self):
        headers=['']*44
        for cp,indices in {3:(3,4,5),4:(8,9,10),5:(16,17,18),6:(24,25,26),
                           7:(30,31,32),1:(36,37,38),2:(41,42,43)}.items():
            for probe,index in enumerate(indices,1):headers[index]=f'CP{cp}_S{probe}'
        rows=[['']*44,headers]
        for hour in range(13):
            r=['']*44
            for col in (1,14,22,28,34,39):r[col]='12/04/2023'
            for col in (2,15,23,29,35,40):r[col]=f'{hour:02d}:00'
            for col,h in enumerate(headers):
                if h.startswith('CP'):r[col]='0.2'
            rows.append(r)
        duplicate=rows[-1].copy();duplicate[36]='0.5';rows.append(duplicate)
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'test-only.csv'
            with path.open('w') as f:csv.writer(f,delimiter=';').writerows(rows)
            with patch('hmaos.repair_sources.acquire',return_value=path):
                groups,audit=tomato_series(Path(directory))
        cp1=next(g for g in groups if g['sensor']=='CP1')
        self.assertEqual(cp1['days'][0]['timestamps'],12)
        self.assertAlmostEqual(cp1['days'][0]['target_vwc'],.2)
        self.assertEqual(audit['counts']['conflicting_duplicates'],1)
        self.assertFalse(cp1['days'][0]['evaluated'])
