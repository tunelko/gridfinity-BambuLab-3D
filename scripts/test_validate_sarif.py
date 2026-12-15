import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class SarifUploadTests(unittest.TestCase):
    def test_only_complete_reports_are_uploaded(self):
        clean = {"version": "2.1.0", "runs": [{"tool": {"driver": {"name": "scanner"}}, "results": []}]}
        finding = {"version": "2.1.0", "runs": [{"tool": {"driver": {"name": "scanner"}}, "results": [{"level": "error", "message": {"text": "Finding"}}]}]}
        cases = [
            ("clean", json.dumps(clean), True),
            ("findings", json.dumps(finding), True),
            ("missing", None, False),
            ("empty", "", False),
            ("truncated", '{"version":', False),
            ("wrong-format", "[]", False),
            ("no-runs", '{"version":"2.1.0","runs":[]}', False),
            ("no-tool", '{"version":"2.1.0","runs":[{}]}', False),
        ]
        for label, content, valid in cases:
            with self.subTest(label=label), tempfile.TemporaryDirectory() as directory:
                report = Path(directory) / "report.sarif"
                output = Path(directory) / "output"
                if content is not None:
                    report.write_text(content, encoding="utf-8")
                result = subprocess.run(
                    [sys.executable, str(Path(__file__).with_name("validate-sarif.py")), str(report)],
                    env={**os.environ, "GITHUB_OUTPUT": str(output)},
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(result.returncode, 0 if valid else 1)
                self.assertEqual(output.read_text(), f"valid={str(valid).lower()}\n")


if __name__ == "__main__":
    unittest.main()
