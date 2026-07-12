import importlib.util
import unittest
from pathlib import Path

MODULE = Path(__file__).parents[1] / "version_range_explainer.py"
spec = importlib.util.spec_from_file_location("tool", MODULE)
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)

class AuditTests(unittest.TestCase):
    def test_valid_record_passes(self):
        self.assertTrue(tool.analyze([{"name": "alpha", "owner": "platform"}])["ok"])

    def test_missing_name_is_error(self):
        report = tool.analyze([{"owner": "platform"}])
        self.assertFalse(report["ok"])
        self.assertEqual(report["findings"][0]["rule"], "required-name")

    def test_duplicate_name_is_reported(self):
        report = tool.analyze([{"name": "alpha"}, {"name": "alpha"}])
        self.assertTrue(any(item["rule"] == "duplicate-name" for item in report["findings"]))

if __name__ == "__main__":
    unittest.main()
