# SPDX-FileCopyrightText: 2026 Panda Price Action contributors
# SPDX-License-Identifier: AGPL-3.0-only

import json
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "metrics.py"


class MetricsCLI(unittest.TestCase):
    def invoke(self, command, ok=True):
        run = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), *command.split()],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 0 if ok else 2, run.stderr)
        if ok:
            return json.loads(run.stdout)
        self.assertEqual(run.stdout, "")
        self.assertNotIn("Traceback", run.stderr)

    def test_space_mirror(self):
        for command in ("space long 99 96 104 .2", "space short 99 102 94 .2"):
            self.assertEqual(self.invoke(command), {
                "net_reward": "4.8", "net_risk": "3.2", "net_space_ratio": "1.5"})

    def test_space_separate_costs_and_negative_reward(self):
        result = self.invoke("space short 10 11 9 2 --loss-cost 1")
        self.assertEqual(result["net_space_ratio"], "-0.5")

    def test_pullback(self):
        for args, expected in (("10 20 12", "0.8"), ("20 10 18", "0.8"),
                               ("10 20 5", "1.5"), ("10 20 25", "-0.5")):
            self.assertEqual(self.invoke("pullback " + args)["pullback_ratio"], expected)

    def test_precision(self):
        start = "1" + "0" * 40
        self.assertEqual(self.invoke(f"midpoint {start} {start}.2")["midpoint"], start + ".1")
        self.assertEqual(self.invoke(f"pullback {start} {start}.2 {start}.1")["pullback_ratio"], "0.5")
        self.assertEqual(self.invoke("midpoint 0.1 0.2")["midpoint"], "0.15")
        self.assertEqual(self.invoke("pullback 0 3 2")["pullback_ratio"], "0." + "3" * 34)

    def test_signed_percent(self):
        self.assertEqual(self.invoke("change 80 60"), {"change_pct": "-25"})
        self.assertEqual(self.invoke("change -80 -60"), {"change_pct": "25"})

    def test_candle(self):
        for args in ("5 11 1 9", "9 11 1 5"):
            self.assertEqual(self.invoke("candle " + args), {
                "upper_wick_ratio": "0.2", "body_ratio": "0.4", "lower_wick_ratio": "0.4"})
        self.assertEqual(self.invoke("candle 2 4 0 2")["body_ratio"], "0")

    def test_reject_invalid(self):
        for command in ("space short 1 0 2 0", "space long 1 1 2 0", "space long 1 0 1 0",
                        "space long 1 0 2", "space long 1 0 2 -1", "space long 1 0 2 0 --loss-cost -1",
                        "pullback 1 1 2", "change 0 1", "midpoint 2 1", "midpoint 2 2",
                        "candle 1 1 1 1", "candle 2 1 0 1", "change NaN 1", "change 1 Infinity",
                        "change 1 1e999999999"):
            with self.subTest(command=command):
                self.invoke(command, ok=False)
