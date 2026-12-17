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
