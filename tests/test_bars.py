# SPDX-FileCopyrightText: 2026 Panda Price Action contributors
# SPDX-License-Identifier: AGPL-3.0-only

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from bars import classify


class Prices(unittest.TestCase):
    def test_adjacent_decimal_prices(self):
        with tempfile.TemporaryDirectory() as folder:
            csv = Path(folder) / "ticks.csv"
            csv.write_text("open,high,low,close\n1,1.0000000000000002,1,1.0000000000000001\n",
                           encoding="utf-8")
            output = subprocess.check_output(
                [sys.executable, "-I", "-B", str(SCRIPTS / "bars.py"), str(csv),
                 "--bounds", "0", "1"])
            self.assertEqual(json.loads(output), [{"label": "close_above", "event": 0, "known": 0}])

    def test_iterator_validation(self):
        for value in (True, float("inf"), None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                classify([iter((1, value, 1, 1))])
            with self.subTest(bound=value), self.assertRaises(ValueError):
                classify([(1, 1, 1, 1)], iter((0, value)))


if __name__ == "__main__":
    unittest.main()
