import tempfile
from pathlib import Path
import unittest
from openpyxl import Workbook
from hmaos.site_eligibility import corncap_hydraulic_metadata,covered


class SiteEligibilityTests(unittest.TestCase):
    def test_profile_support_rejects_gap_and_incomplete_depth(self):
        self.assertTrue(covered([(0,10),(10,20),(20,60)],60))
        self.assertFalse(covered([(0,10),(20,60)],60))
        self.assertFalse(covered([(0,60)],160))

    def test_horizons_cannot_be_pooled_across_plots_or_years(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'inputs.xlsx';w=Workbook();s=w.active;s.title='Soil'
            s.append(['uniqueid','plotid','depth','year','sampledate','SOIL01','SOIL31','SOIL32'])
            s.append(['A','1','0 to 20',2011,'2011-03-01',1.3,.3,.1])
            s.append(['A','2','20 to 60',2011,'2011-03-01',1.3,.3,.1])
            s.append(['A','1','20 to 60',2013,'2013-03-01',1.3,.3,.1])
            s.append(['A','1','0 to 20',2015,'2015-03-01',1.3,.1,.3])
            # No target sheet is needed or accessed by parameter inspection.
            w.save(path);r=corncap_hydraulic_metadata(path,60)
            self.assertFalse(r['sites']['A']['primary_depth_eligible'])
            self.assertEqual(r['sites']['A']['invalid_or_inconsistent_hydraulic_bounds'],1)
            self.assertFalse(r['numeric_sensor_vwc_targets_read'])


if __name__=='__main__':unittest.main()
