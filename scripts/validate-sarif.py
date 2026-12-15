"""Validate the SARIF envelope before Actions attempts to upload a scanner report."""

import json
import os
import sys
from pathlib import Path


def main():
    valid = False
    try:
        report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
        valid = (
            isinstance(report, dict)
            and report.get("version") == "2.1.0"
            and isinstance(report.get("runs"), list)
            and len(report["runs"]) > 0
            and all(
                isinstance(run, dict)
                and isinstance(run.get("tool"), dict)
                and isinstance(run["tool"].get("driver"), dict)
                and isinstance(run["tool"]["driver"].get("name"), str)
                for run in report["runs"]
            )
        )
    except (OSError, ValueError, IndexError):
        pass
    if output := os.environ.get("GITHUB_OUTPUT"):
        with open(output, "a", encoding="utf-8") as stream:
            stream.write(f"valid={str(valid).lower()}\n")
    if not valid:
        print("Scanner report is missing, empty, or invalid; inspect the scanner step.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
