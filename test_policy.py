import unittest
import json
from pathlib import Path
from policy import decide


class Governance(unittest.TestCase):
    def setUp(self):
        self.cases = json.loads(Path("scenarios.json").read_text())

    def test_outcomes(self):
        for case in self.cases:
            with self.subTest(name=case["name"]):
                self.assertEqual(decide(case["input"]), case["expected"])

    def test_missing_attributes(self):
        valid = self.cases[0]["input"]
        for key in valid:
            self.assertEqual(decide({k:v for k,v in valid.items() if k != key}), "DENY")

    def test_untrusted_claim(self):
        self.assertEqual(decide(self.cases[6]["input"] | {"model_approved": True}), "REVIEW")
