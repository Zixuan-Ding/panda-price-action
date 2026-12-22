# SPDX-FileCopyrightText: 2026 Panda Price Action contributors
# SPDX-License-Identifier: AGPL-3.0-only

from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import review


class Search(unittest.TestCase):
    def test_routing(self):
        for term, path in (("假破", "strategies/M3.md"), ("Ｗ底", "strategies/M7.md"),
                           ("ob", "knowledge/flow.md"), ("H2", "knowledge/patterns.md")):
            with self.subTest(term=term):
                hits = review.search([term])
                self.assertTrue(any(line.startswith(path + ":") for line in hits), hits)
        for model in ("M5", "M6"):
            self.assertTrue(any(line.startswith(f"strategies/{model}.md:") for line in review.search(["三推"])))

    def test_document_intersection(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(review, "ROOT", Path(tmp)):
            folder = Path(tmp) / "knowledge"
            folder.mkdir()
            (folder / "a.md").write_text("# 标题\n" + "甲"*200 + "双底\n中线\n中线", encoding="utf-8")
            (folder / "b.md").write_text("# 中线\n[文字](双底.md)\nobject", encoding="utf-8")
            hits = review.search(["W底 中线"])
            self.assertEqual(hits, review.search(["W底", "中线"]))
            self.assertEqual(len(hits), 1)
            for term in ("a.md:2", "a.md:3", "双底", "中线", "别名"):
                self.assertIn(term, hits[0])
            self.assertLess(len(hits[0]), 170)
            self.assertFalse(review.search(["双底", "object"]))
            self.assertFalse(review.search(["OB"]))

    def test_related_marked(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(review, "ROOT", Path(tmp)):
            folder = Path(tmp) / "knowledge"
            folder.mkdir()
            (folder / "a.md").write_text("楔形", encoding="utf-8")
            (folder / "b.md").write_text("三推", encoding="utf-8")
            direct, related = review.search(["三推"])
            self.assertIn("b.md:1", direct)
            self.assertIn("相关 三推→楔形", related)

    def test_empty_and_metadata(self):
        with self.assertRaises(ValueError):
            review.search([" "])
        self.assertFalse(review.search(["SPDX-FileCopyrightText"]))

    def test_spaced_terms_across_arguments(self):
        for compact, spaced, path in (("W底", "Ｗ　底", "strategies/M7.md"),
                                      ("M顶", "M 顶", "strategies/M7.md"),
                                      ("EMA20", "EMA 20", "strategies/M1.md")):
            with self.subTest(term=spaced):
                hits = review.search([compact])
                self.assertTrue(hits[0].startswith(path + ":"), hits)
                self.assertEqual(hits, review.search([spaced]))
                self.assertEqual(hits, review.search(spaced.split()))

    def test_questions_and_compounds(self):
        for phrase, terms, model in (
                ("请问如何判断区间假破？", ["区间", "假破"], "M3"),
                ("区间假破后需要再确认吗？", ["区间", "假破", "再确认"], "M3"),
                ("区间突破回踩", ["区间", "突破", "回踩"], "M4"),
                ("三推反转怎么看", ["三推", "反转"], "M6"),
                ("W 底的颈线", ["双底", "颈线"], "M7")):
            with self.subTest(phrase=phrase):
                hits = review.search([phrase])
                self.assertTrue(hits[0].startswith(f"strategies/{model}.md:"), hits)
                self.assertEqual([h.split(":")[0] for h in hits],
                                 [h.split(":")[0] for h in review.search(terms)])
        self.assertFalse(review.search(["未知限定区间假破"]))

    def test_section_scope_and_alias_priority(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(review, "ROOT", Path(tmp)):
            folder = Path(tmp) / "knowledge"
            folder.mkdir()
            doc = folder / "cases.md"
            doc.write_text("# 观察\n## W 底\nEMA200\n## 中线\nEMA20", encoding="utf-8")
            self.assertFalse(review.search(["W底", "中线"]))
            self.assertFalse(review.search(["W底", "EMA", "20"]))
            doc.write_text(doc.read_text(encoding="utf-8") + "\n双底", encoding="utf-8")
            hit, = review.search(["W 底", "EMA 20"])
            self.assertIn("cases.md:5", hit)
            self.assertIn("cases.md:6", hit)
            self.assertNotIn("cases.md:2", hit)
