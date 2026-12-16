import unittest
from audit import AWS_FLAGS, audit, evaluate


class Guardrails(unittest.TestCase):
    def test_complete_s3(self):
        self.assertEqual(evaluate("aws", dict.fromkeys(AWS_FLAGS, True))[0], "PASS")

    def test_each_s3_flag_matters(self):
        for key in AWS_FLAGS:
            with self.subTest(key=key):
                config = dict.fromkeys(AWS_FLAGS, True)
                config[key] = False
                self.assertEqual(evaluate("aws", config)[0], "GAP")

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
