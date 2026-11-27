import unittest
from datetime import datetime
from hmaos.twin_inputs import parse_operation_dates, nitrogen_mass_kg_ha, profile_mean


class TwinInputTests(unittest.TestCase):
    def test_display_date_uses_header_but_keeps_encoded_year(self):
        result = parse_operation_dates(datetime(2025, 4, 15), 2016)
        self.assertEqual(result['events'][0]['date'], '2016-04-15')
        self.assertEqual(result['encoded_year'], 2025)

    def test_shared_crop_qualifiers_and_replant_remain_explicit(self):
        result = parse_operation_dates('5/17 C, 6/1 (R)', 2018)
        self.assertEqual(result['events'], [
            {'date': '2018-05-17', 'annotation': 'C'},
            {'date': '2018-06-01', 'annotation': '(R)'}])

    def test_unusual_delimiters_and_material_numbers(self):
        self.assertEqual(len(parse_operation_dates('6/5, 7/7. 8/14, 9/8', 2017)['events']), 4)
        result = parse_operation_dates('11/7 (19-90-269 from 11-52-0 and 0-0-60)', 2016)
        self.assertEqual(len(result['events']), 1)
        self.assertIn('19-90-269', result['events'][0]['annotation'])

    def test_missing_and_ambiguous_are_not_zero_or_inferred(self):
        self.assertTrue(parse_operation_dates('unknown', 2018)['unparsed'])
        self.assertTrue(parse_operation_dates('about 4/1', 2018)['unparsed'])
        self.assertTrue(parse_operation_dates('2018/04/01', 2018)['unparsed'])
        with self.assertRaises(ValueError):
            parse_operation_dates('2/30', 2018)

    def test_mass_basis_conversion_and_rejection(self):
        self.assertEqual(nitrogen_mass_kg_ha(18, 'kg_NH4_ha'), 14)
        self.assertEqual(nitrogen_mass_kg_ha(62, 'kg_NO3_ha'), 14)
        self.assertEqual(nitrogen_mass_kg_ha(5, 'kg_N_ha'), 5)
        for value, basis in [(float('nan'), 'kg_N_ha'), (-1, 'kg_N_ha'), (5, 'unknown')]:
            with self.assertRaises(ValueError):
                nitrogen_mass_kg_ha(value, basis)

    def test_profile_alignment_partial_layers(self):
        self.assertAlmostEqual(profile_mean([.1, .3, .2], [0, 25, 40, 60], 20, 50), 7/30)
        with self.assertRaises(ValueError):
            profile_mean([.1], [0, 20], 0, 30)
        with self.assertRaises(ValueError):
            profile_mean([.1, .2], [0, 20, 10], 0, 10)


if __name__ == '__main__':
    unittest.main()
