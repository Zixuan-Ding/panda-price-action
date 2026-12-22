# SPDX-FileCopyrightText: 2026 Panda Price Action contributors
# SPDX-License-Identifier: AGPL-3.0-only

"""Fixed acceptance cases. Do not derive expected steps from the rules under test."""
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import review
import verify

CASES = """
M1 首次 顺势信号 首次顺向越界
M1 DD 强推进 贴近EMA20 形成2至5根犹豫线 顺向脱离
M1 SB 贴近EMA20 顺势信号 首次顺向越界 逆向重试失败 再次顺向越界
M2 边缘 触及调整外缘 逆向推进失败 顺势确认
M2 挤压 边界挤压 顺势突破
M2 回试 顺势突破 回试守住 再突破
M3 预挂 事先标出限价区
M3 影线 同根越界收回
M3 再确认 同根越界收回 反向确认
M3 吞没 边缘反向吞没
M3 快速回归 外侧收盘 无跟随收回
M3 回试失败 离开区间 回试失守
M4 回试 外侧收盘 回试守住 再突破
M4 直接 边界挤压 外侧收盘
M5 预挂 两推已知 第三推区域已定
M5 边缘 第三推出现 外侧收回
M5 回试 第三推出现 调整线破坏 回试守住 顺势确认
M6 2B 旧极值失守回收
M6 123 趋势线破坏 未创新极值 局部反向破位
M6 结构 趋势线破坏 原极值再试 反向结构确认
M7 预判 首次测试 中间反弹或回落 测试区已定
M7 边缘 首次测试 中间反弹或回落 二次测试拒绝
M7 颈线 首次测试 中间反弹或回落 二次测试 颈线突破
M7 回试 首次测试 中间反弹或回落 二次测试 颈线突破 回试守住
M8 交易层限价 事先标出限价区
M8 交易层确认 到区 信号线 入场线确认
M8 小周期限价 到区 小周期区域确认 限价计划已定
M8 小周期确认 到区 小周期结构确认
"""


class Bundle(unittest.TestCase):
    def test_known_sequences(self):
        pairs = set()
        for line in CASES.strip().splitlines():
            model, branch, *names = line.split()
            with self.subTest(model=model, branch=branch):
                pairs.add((model, branch))
                data = review.template(model, branch)
                data.update(through=len(names), deadline=8, conflict=False,
                            eligible=True, net_space=True,
                            context=dict.fromkeys(data["context"], True),
                            invalid=dict.fromkeys(data["invalid"], False),
                            steps=[[label, n] for n, label in enumerate(names, 1)])
                self.assertEqual(review.review(data)["状态"], "候选")
                data["steps"].pop()
                data["through"] -= 1
                self.assertEqual(review.review(data)["状态"], "等待")
        self.assertEqual(pairs, {(m,b) for m in review.MODELS for b in review.rules(m)["路径"]})

    def test_navigation(self):
        for name in verify.FILES:
            if not name.endswith(".md"):
                continue
            file = ROOT / name
            for link in re.findall(r'\]\(([^)#]+)', file.read_text(encoding="utf8")):
                if '://' not in link:
                    self.assertTrue((file.parent / link).is_file(), (name, link))
        skill = (ROOT / "SKILL.md").read_text(encoding="utf8")
        for model in review.MODELS:
            self.assertIn(f"(strategies/{model}.md)", skill)
        for phrase in ("快速分析", "标准复盘", "逐 K 盲测", "不能称为盲测", "反向核查"):
            self.assertIn(phrase, skill)

    def test_update_contract(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf8")
        self.assertIn("(knowledge/updates.md)", skill)
        self.assertIn("knowledge/updates.md", verify.FILES)
        for term in ("回试", "已作废", "更正", "共同锚点"):
            self.assertIn(term, (ROOT / "knowledge/updates.md").read_text(encoding="utf8"))

    def test_integrity(self):
        self.assertIn(verify.VERSION, (ROOT / "NOTICE.md").read_text(encoding="utf8"))
        self.assertTrue(verify.check(ROOT)["ok"])
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder)
            for name in verify.FILES:
                (target/name).parent.mkdir(exist_ok=True)
                shutil.copyfile(ROOT/name, target/name)
            self.assertTrue(verify.check(target)["ok"])
            (target/"SKILL.md").write_text("changed")
            self.assertFalse(verify.check(target)["ok"])
            (target/"rules/M4.json").unlink()
            self.assertTrue(any("M4.json" in e for e in verify.check(target)["issues"]))

    def test_guide_search(self):
        for terms, expected in [("假破 再确认","M3"), ("二次入场","M1"), ("大小周期","M8")]:
            self.assertTrue(any(f"strategies/{expected}.md:" in hit for hit in review.search([terms])))
