"""Check that policy failures stop before invoking a cryptographic operation."""

from dataclasses import replace
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from crypto_review import RULES


class CryptoReviewTests(unittest.TestCase):
    def test_noncompliant_inventories_do_not_reach_the_backend(self):
        for case_id, rule in RULES.items():
            with self.subTest(case=case_id):
                path = ROOT / "labs" / case_id / "vulnerable" / "inventory.json"
                inventory = json.loads(path.read_text(encoding="utf-8"))
                operation = Mock()
                observed = replace(rule, operation=operation).exercise(inventory)
                self.assertEqual(observed, {"status": "blocked", "findings": [rule.cwe]})
                operation.assert_not_called()
