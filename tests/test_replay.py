# SPDX-FileCopyrightText: 2026 Panda Price Action contributors
# SPDX-License-Identifier: AGPL-3.0-only

import json
import sys
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
from check_replay import check, unique_fields


class Chronology(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((SKILL / "assets/replay.json").read_text(encoding="utf-8"))

    def modify(self, **changes):
        self.data["records"][0].update(changes)
        return check(self.data)

    def test_last_visible_bar(self):
        self.assertFalse(self.modify(event=17, known=17, decision=17, fill=18))
        self.assertTrue(self.modify(status="pending", decision=None, fill=None, known=19))
        self.assertFalse(self.modify(known=18))

    def test_example(self):
        self.assertEqual(check(self.data), [])

    def test_decision_before_confirmation(self):
        self.assertTrue(self.modify(decision=4))

    def test_backdated_evidence(self):
        self.assertTrue(self.modify(known=2))

    def test_same_close(self):
        self.assertTrue(self.modify(fill=6))

    def test_future_bar(self):
        self.assertTrue(self.modify(fill=19))

    def test_missing_fill(self):
        self.assertTrue(self.modify(fill=None))

    def test_retained_nonfills(self):
        for state in ["skipped", "missed", "rejected", "ambiguous", "invalidated"]:
            self.assertTrue(self.modify(status=state, fill=7))
            self.assertFalse(self.modify(status=state, fill=None))

    def test_not_known(self):
        self.assertTrue(self.modify(known=None))

    def test_pending_decision(self):
        self.assertTrue(self.modify(status="pending", fill=None))

    def test_unique_id(self):
        self.assertTrue(self.modify(id=" B "))

    def test_input_errors(self):
        for value in [None, True, -1, 1.25, "4", [], {}]:
            self.assertTrue(self.modify(event=value))

    def test_duplicate_key(self):
        with self.assertRaises(ValueError):
            json.loads('{"event": 1, "event": 2}', object_pairs_hook=unique_fields)

    def test_required_text(self):
        self.assertTrue(self.modify(reason=" "))

    def test_empty_sample(self):
        self.assertTrue(check({"through": 4, "records": []}))


if __name__ == "__main__":
    unittest.main()
