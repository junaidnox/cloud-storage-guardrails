import unittest
from audit import BUCKET_FLAGS, audit, evaluate


class Guardrails(unittest.TestCase):
    def test_complete_s3(self):
        self.assertEqual(evaluate("aws", dict.fromkeys(BUCKET_FLAGS, True))[0], "PASS")

    def test_each_s3_flag_matters(self):
        for key in BUCKET_FLAGS:
            with self.subTest(key=key):
                config = dict.fromkeys(BUCKET_FLAGS, True)
                config[key] = False
                self.assertEqual(evaluate("aws", config)[0], "GAP")

    def test_obs_controls(self):
        config = dict.fromkeys(BUCKET_FLAGS, True)
        self.assertEqual(evaluate("huawei", config)[0], "PASS")
        for key in BUCKET_FLAGS:
            with self.subTest(key=key):
                self.assertEqual(evaluate("huawei", {**config, key: False})[0], "GAP")
                partial = config.copy()
                del partial[key]
                self.assertEqual(evaluate("huawei", partial)[0], "REVIEW")

    def test_incomplete_s3(self):
        self.assertEqual(evaluate("aws", {})[0], "REVIEW")

    def test_azure_requires_explicit_boolean(self):
        for value, expected in [(False, "PASS"), (True, "GAP"), (0, "REVIEW"), ("false", "REVIEW")]:
            self.assertEqual(evaluate("azure", {"allowBlobPublicAccess": value})[0], expected)

    def test_inheritance_needs_evidence(self):
        for mode, expected in [("inherited", "REVIEW"), ("enforced", "PASS"), (None, "REVIEW")]:
            self.assertEqual(evaluate("gcp", {"publicAccessPrevention": mode})[0], expected)

    def test_malformed_input(self):
        for data in [[], {}, [{}], [{"settings": {}, "resource": "x", "provider": "unknown"}]]:
            with self.assertRaises(ValueError):
                audit(data)
