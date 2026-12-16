# SPDX-FileCopyrightText: 2026 Panda Price Action contributors
# SPDX-License-Identifier: AGPL-3.0-only

import csv
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from review import MODELS, review, rules, template, search
from bars import classify


def ready(model, branch):
    case = template(model, branch)
    case.update(through=10, deadline=12, conflict=False, net_space=True, eligible=True)
    for key in case["invalid"]:
        case["invalid"][key] = False
    for key in case["context"]:
        case["context"][key] = True
    path = rules(model)["路径"][branch]
    case["steps"] = [[step, i] for i, step in enumerate(path, start=11-len(path))]
    return case


class Routing(unittest.TestCase):
    def test_rule_search_returns_card_reference(self):
        self.assertTrue(any(line.startswith("rules/M1.json:") and "strategies/M1.md" in line
                            for line in search(["逆向重试失败"])))

    def test_matrix(self):
        count = 0
        for m in MODELS:
            for branch in rules(m)["路径"]:
                with self.subTest(model=m, branch=branch):
                    case = ready(m, branch)
                    self.assertEqual(review(case)["状态"], "候选")
                    case["steps"].pop()
                    case["through"] = 9
                    self.assertEqual(review(case)["状态"], "等待")
                    case["eligible"] = None
                    self.assertEqual(review(case)["状态"], "待核实")
                    case["invalid"][next(iter(case["invalid"]))] = True
                    self.assertEqual(review(case)["状态"], "作废")
                count += 1
        self.assertEqual(count, 28)

    def test_late_break(self):
        case = ready("M3", "快速回归")
        case["steps"][0][1] = 8
        self.assertEqual(review(case)["状态"], "候选")
        case["steps"][0][1] = 7
        self.assertEqual(review(case)["状态"], "到期")
        case["steps"][0][1] = 10
        self.assertEqual(review(case)["状态"], "歧义")

    def test_deadline(self):
        case = ready("M3", "快速回归")
        case["steps"] = [["外侧收盘", 8]]
        self.assertEqual(review(case)["状态"], "到期")
        case.update(through=9, deadline=9)
        self.assertEqual(review(case)["状态"], "到期")

    def test_retest(self):
        case = ready("M4", "回试")
        case["steps"].pop()
        self.assertEqual(review(case)["待观察"], ["再突破"])
        case["invalid"]["母段破坏"] = True
        self.assertEqual(review(case)["状态"], "作废")

    def test_sb(self):
        case = json.loads((ROOT/"assets/case.json").read_text(encoding="utf-8"))
        self.assertEqual(review(case)["状态"], "跳过")
        case["net_space"] = True
        self.assertEqual(review(case)["状态"], "候选")
        case["steps"][-1][1] = case["through"] = 37
        self.assertEqual(review(case)["状态"], "到期")

    def test_priorities(self):
        case = ready("M5", "边缘")
        case["eligible"] = False
        self.assertEqual(review(case)["状态"], "拒绝")
        case["conflict"] = True
        self.assertEqual(review(case)["状态"], "歧义")
        case["context"]["防守完整"] = False
        self.assertEqual(review(case)["状态"], "背景不符")
        case["invalid"]["母段破坏"] = True
        self.assertEqual(review(case)["状态"], "作废")

    def test_strict_inputs(self):
        for unexpected in [dict(model="../private"), dict(context={}), dict(steps=[["虚构", 5]]),
                           dict(through=9), dict(through=True), dict(eligible=1), dict(unknown=True)]:
            with self.assertRaises(ValueError):
                review(ready("M8", "小周期确认") | unexpected)

    def test_same_bar(self):
        case = ready("M7", "颈线")
        case["steps"][-2][1] = 10
        self.assertEqual(review(case)["状态"], "歧义")


class BarLabels(unittest.TestCase):
    def test_prefixes(self):
        with (ROOT / "assets/bars.csv").open(encoding="utf-8") as f:
            reader = csv.reader(f)
            next(reader)
            bars = [tuple(map(float, row)) for row in reader]
        events = classify(bars, (40, 50))
        for i in range(1, len(bars)+1):
            self.assertEqual(classify(bars[:i], (40, 50)), [e for e in events if e["known"] < i])
        tags = {e["label"] for e in events}
        self.assertIn("IOI", tags)
        self.assertIn("upper_wick_return", tags)
        self.assertNotIn("isolated_high", tags)

    def test_extremes(self):
        bars = [(104,108,103,105), (106,109,105,106), (105,107,104,106)]
        self.assertEqual(classify(bars), [{"label":"isolated_high","event":1,"known":2}])
        mirrored = [(-o,-low,-h,-c) for o,h,low,c in bars]
        self.assertEqual(classify(mirrored), [{"label":"isolated_low","event":1,"known":2}])

    def test_range(self):
        bars = [(5,10,0,6),(6,7,1,5)]
        self.assertEqual(classify(bars,(2,8))[0]["label"], "two_sides")
        self.assertEqual(classify(bars,(2,8))[1]["label"], "lower_wick_return")

    def test_errors(self):
        for bars in ([], [(1, 2, 1, 3)], [(1, float('nan'), 1, 1)]):
            with self.assertRaises(ValueError):
                classify(bars)


if __name__ == "__main__":
    unittest.main()
