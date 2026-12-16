# SPDX-FileCopyrightText: 2026 Panda Price Action contributors
# SPDX-License-Identifier: AGPL-3.0-only

"""Catch missing license notices and cross-partition packaging errors."""
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOFTWARE = "SPDX-License-Identifier: AGPL-3.0-only"
DOCS = "SPDX-License-Identifier: CC-BY-SA-4.0"


class LicenseCoverage(unittest.TestCase):
    def test_unmodified_legal_texts(self):
        sources = {
            "LICENSE": "0d96a4ff68ad6d4b6f1f30f713b18d5184912ba8dd389f86aa7710db079abcb0",
            "LICENSE-DOCS": "28a9529c7d0bb4dc51f4bf5c116a3d16ef247a052f7591466768ddf563fd1cf5",
        }
        for name, expected in sources.items():
            self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(), expected, name)

    def test_partition(self):
        files = [ROOT/name for name in ("SKILL.md", "README.md", "NOTICE.md", "TRADEMARK.md", "SECURITY.md",
                                        ".gitignore", ".gitattributes", "agents/openai.yaml")]
        for directory in ("knowledge", "backtesting", "strategies", "scripts", "tests"):
            files.extend((ROOT/directory).glob("*.md"))
            files.extend((ROOT/directory).glob("*.py"))
        for file in files:
            text = file.read_text(encoding="utf-8")
            is_doc = file.suffix == ".md" and file.name != "SKILL.md"
            self.assertIn(DOCS if is_doc else SOFTWARE, text[:1500], file)
            self.assertIn("SPDX-FileCopyrightText:", text[:1500], file)
        self.assertIn("license: AGPL-3.0-only\n", (ROOT/"SKILL.md").read_text(encoding="utf-8"))

    def test_rules_are_separate(self):
        notice = (ROOT/"NOTICE.md").read_text(encoding="utf-8")
        for name in ("rules/M1.json", "rules/M8.json", "assets/", "strategies/*.md"):
            self.assertIn(name, notice)
        total = 0
        for i in range(1, 9):
            card = (ROOT/f"strategies/M{i}.md").read_text(encoding="utf-8")
            path = f"rules/M{i}.json"
            self.assertIn(f"(../{path})", card)
            self.assertNotIn("```json", card)
            total += len(json.loads((ROOT/path).read_text(encoding="utf-8"))["路径"])
        self.assertEqual(total, 28)


if __name__ == "__main__":
    unittest.main()
