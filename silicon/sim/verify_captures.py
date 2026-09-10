#!/usr/bin/env python3
"""Verify every committed ILA capture against its recorded expected verdict."""

from __future__ import annotations

import csv
from pathlib import Path

from compare_silicon import analyze_capture, format_result


SILICON = Path(__file__).resolve().parents[1]
CAPTURES = SILICON / "captures"
MANIFEST = CAPTURES / "manifest.csv"


def main() -> int:
    failures: list[str] = []
    listed: set[str] = set()
    with MANIFEST.open(newline="") as source:
        for row in csv.DictReader(source):
            name = row["capture"]
            listed.add(name)
            path = CAPTURES / name
            result = analyze_capture(path)
            label = f"{row['variant']}:{row['clock_point']}"
            print(format_result(label, result))
            if result["verdict"] != row["expected_verdict"]:
                failures.append(
                    f"{name}: expected {row['expected_verdict']}, got {result['verdict']}"
                )

    present = {path.name for path in CAPTURES.glob("*.csv") if path.name != MANIFEST.name}
    if listed != present:
        if missing := sorted(present - listed):
            failures.append("unlisted captures: " + ", ".join(missing))
        if absent := sorted(listed - present):
            failures.append("manifest entries without files: " + ", ".join(absent))

    if failures:
        for failure in failures:
            print("CAPTURE-MANIFEST-ERROR", failure)
        return 1
    print(f"CAPTURE-MANIFEST-PASS files={len(listed)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
