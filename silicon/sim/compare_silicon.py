#!/usr/bin/env python3
"""Compare a KV260 ILA capture with the committed scan-15 oracle."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


HERE = Path(__file__).resolve().parent
DEFAULT_CAPTURE = HERE.parent / "captures" / "scan15_capture.csv"
DEFAULT_EXPECTED = HERE / "expected_scan15.txt"


def load_expected(path: Path) -> list[tuple[str, str]]:
    expected: dict[int, tuple[str, str]] = {}
    with path.open() as source:
        for line in source:
            parts = line.split()
            if len(parts) == 4 and parts[0] == "EXP":
                expected[int(parts[1])] = (parts[2].lower(), parts[3].lower())
    if sorted(expected) != list(range(len(expected))):
        raise ValueError(f"non-contiguous expected sequence in {path}")
    return [expected[i] for i in range(len(expected))]


def analyze_capture(csv_path: Path, expected_path: Path = DEFAULT_EXPECTED) -> dict:
    expected = load_expected(expected_path)
    value_to_index = {value: index for index, value in enumerate(expected)}
    silicon: list[tuple[str, str]] = []

    with csv_path.open(newline="") as source:
        rows = csv.reader(source)
        header = next(rows)
        next(rows)
        q_index = header.index("rd_q[127:0]")
        s_index = header.index("rd_s[15:0]")
        for row in rows:
            silicon.append((row[q_index].lower().zfill(32),
                            row[s_index].lower().zfill(4)))
    if not silicon:
        raise ValueError(f"empty capture: {csv_path}")

    unknown = sum(value not in value_to_index for value in silicon)
    phase = value_to_index.get(silicon[0])
    mismatches = 0
    if phase is not None:
        mismatches = sum(
            value != expected[(phase + offset) % len(expected)]
            for offset, value in enumerate(silicon)
        )
    distinct = len(set(value for value in silicon if value in value_to_index))
    passed = unknown == 0 and mismatches == 0 and distinct == len(expected)
    return {
        "samples": len(silicon),
        "matches": len(silicon) - mismatches,
        "unknown": unknown,
        "distinct": distinct,
        "expected_distinct": len(expected),
        "verdict": "PASS" if passed else "FAIL",
    }


def format_result(label: str, result: dict) -> str:
    return (
        f"FREQ_RESULT {label} samples={result['samples']} "
        f"match={result['matches']}/{result['samples']} "
        f"unknown={result['unknown']} "
        f"distinct={result['distinct']}/{result['expected_distinct']} "
        f"VERDICT={result['verdict']}"
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("csv", nargs="?", type=Path, default=DEFAULT_CAPTURE)
    parser.add_argument("label", nargs="?")
    parser.add_argument("--expected", type=Path, default=DEFAULT_EXPECTED)
    args = parser.parse_args()
    label = args.label or str(args.csv)
    try:
        result = analyze_capture(args.csv, args.expected)
    except Exception as error:
        print(f"FREQ_RESULT {label} ERROR no-capture ({error})")
        return 2
    print(format_result(label, result))
    return 0 if result["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
