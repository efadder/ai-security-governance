import unittest
from test_contract import example
from engine import evaluate


class Decisions(unittest.TestCase):

    def test_expired(self):
        d = example()
        d["approvals"][0]["expires"] = 103
        self.assertEqual(evaluate(d)[2]["status"], "hold")

    def test_revoked(self):
        d = example()
        d["grants"].clear()
        self.assertTrue(all(r["status"] == "hold" for r in evaluate(d)))

    def test_no_self_approval(self):
        d = example()
        d["approvals"][0]["reviewer"] = "support"
        d["reviewers"].append("support")
        self.assertEqual(evaluate(d)[2]["status"], "hold")

    def test_read(self):
        d = example()
        d["events"][0]["request"] = dict(actor="support", team="blue", tool="read", resource="case-31")
        self.assertEqual(evaluate(d)[0]["status"], "clear")
