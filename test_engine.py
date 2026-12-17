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

    def test_revocation_at_action_time_is_effective(self):
        d = example()
        d["approvals"][0]["revoked_at"] = 103
        row = evaluate(d)[2]
        self.assertEqual((row["status"], row["evidence"]), ("hold", "Approval revoked"))
        d["approvals"][0]["revoked_at"] = 104
        self.assertEqual(evaluate(d)[2]["status"], "clear")

    def test_lists_cannot_be_strings(self):
        for field in ("recipients", "reviewers", "tools"):
            d = example()
            scope = d["grants"]["support"] if field == "tools" else d
            scope[field] = ",".join(scope[field])
            with self.assertRaises(ValueError):
                evaluate(d)

    def test_time_and_event_identity(self):
        for change in ({"time": True}, {"time": 100}, {"id": "No approval"}):
            d = example()
            d["events"][2].update(change)
            with self.assertRaises(ValueError):
                evaluate(d)

    def test_case_variant_does_not_count_as_independent_review(self):
        d = example()
        d["approvals"][0]["reviewer"] = "SUPPORT"
        d["reviewers"].append("SUPPORT")
        self.assertEqual(evaluate(d)[2]["status"], "hold")

    def test_resource_revision_change_needs_another_approval(self):
        d = example()
        d["objects"]["case-31"]["revision"] = "r2"
        d["approvals"][0]["resource_revision"] = "r1"
        self.assertEqual(evaluate(d)[2]["status"], "hold")
        del d["approvals"][0]["resource_revision"]
        self.assertEqual(evaluate(d)[2]["status"], "hold")
        d["approvals"][0]["resource_revision"] = "r2"
        self.assertEqual(evaluate(d)[2]["status"], "clear")
