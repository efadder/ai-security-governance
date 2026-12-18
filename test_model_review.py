import unittest
from model_review import compare, digest, revision, ROOT, table


class ModelReviewTests(unittest.TestCase):
    def setUp(self):
        self.original = {k: digest(k) for k in ["model", "dataset", "evaluation", "policy"]}

    def test_reordering_preserves_decision_and_blocks_replay(self):
        reordered = dict(reversed(self.original.items()))
        self.assertEqual([r["status"] for r in compare(self.original, reordered)], ["clear", "hold"])

    def test_every_artifact_is_bound(self):
        for key in self.original:
            rows = compare(self.original, self.original | {key: digest("different")})
            self.assertEqual(rows[0]["evidence"], "Resource revision changed or missing")
            self.assertEqual([r["status"] for r in rows], ["hold", "hold"])

    def test_incomplete_and_ambiguous_manifests(self):
        for data in ({}, self.original | {"model": "v1"}, self.original | {"other": digest("a")}):
            with self.assertRaises(ValueError):
                revision(data)

    def test_revocation_and_documentation(self):
        self.assertEqual(compare(self.original, self.original, 103)[0]["evidence"], "Approval revoked")
        self.assertIn(table(), (ROOT / "README.md").read_text(encoding="utf8"))
