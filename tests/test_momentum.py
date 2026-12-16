# SPDX-FileCopyrightText: 2026 Panda Price Action contributors
# SPDX-License-Identifier: AGPL-3.0-only

from pathlib import Path
import json
import unittest
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from momentum import assess, unique_fields


class Review(unittest.TestCase):
    def run_case(self, **changes):
        d = json.loads((Path(__file__).resolve().parents[1]/'assets/momentum.json').read_text(encoding='utf8'))
        return assess(**(d | changes))

    def test_duplicate_cutoff(self):
        with self.assertRaises(ValueError):
            json.loads('{"observed_through": 0, "observed_through": 85}',
                       object_pairs_hook=unique_fields)

    def test_context(self):
        d = self.run_case()
        self.assertEqual((d['合计'], d['分档']), (8, '强'))
        self.assertIn('搁置', d['背景'])
        self.assertEqual(self.run_case(in_range_250=False)['合计'], 10)

    def test_breakpoints(self):
        self.assertEqual(self.run_case(complex_count=2, pullbacks=4)['合计'], 6)
        self.assertEqual(self.run_case(open_fvg=1)['合计'], 6)
        self.assertEqual(self.run_case(open_fvg=0)['合计'], 4)
        self.assertEqual(self.run_case(overlap='some')['合计'], 7)

    def test_gap(self):
        d = self.run_case(open_gaps=3)
        self.assertEqual(d['合计'], 8)
        self.assertTrue(d['待复核'])

    def test_unclear(self):
        d = self.run_case(pullbacks=None, large_majority=None, in_range_250=None)
        self.assertEqual(len(d['待复核']), 3)
        self.assertEqual(d['合计'], 8)
        self.assertIn('未定', d['背景'])

    def test_outside_scale(self):
        d = self.run_case(overlap='heavy', open_fvg=0, pullbacks=6, complex_count=2,
                          aligned_majority=False, large_majority=False)
        self.assertEqual((d['合计'], d['分档']), (-3, '未分档'))

    def test_invalid(self):
        for args in [dict(open_gaps=-1), dict(in_range_250=1), dict(pullbacks=True),
                     dict(overlap='low'), dict(segment=[86, 77]), dict(observed_through=84)]:
            with self.assertRaises(ValueError):
                self.run_case(**args)


if __name__ == "__main__":
    unittest.main()
