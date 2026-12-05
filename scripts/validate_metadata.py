#!/usr/bin/env python3
"""Basic structural checks for a CSV metadata file.

This utility does not validate scientific meaning, clinical correctness,
privacy compliance, or whether a dataset is suitable for a particular study.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path


def validate_csv(path: Path) -> int:
    """Print basic CSV structure checks. Return 0 on success, 1 on errors."""
    if not path.is_file():
        print(f"ERROR: file not found: {path}", file=sys.stderr)
        return 1

    try:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle)
            try:
                header = next(reader)
            except StopIteration:
                print("ERROR: CSV file is empty.", file=sys.stderr)
                return 1

            cleaned = [column.strip() for column in header]
            errors = []

            if not cleaned or all(not column for column in cleaned):
                errors.append("header is empty")
            if any(not column for column in cleaned):
                errors.append("one or more column names are blank")

            seen = set()
            duplicates = sorted(
                {column for column in cleaned if column and column in seen or
                 (column and not seen.add(column))}
            ) if False else []
            # Keep duplicate detection explicit and easy to audit.
            seen = set()
            duplicates = []
            for column in cleaned:
                if column and column in seen and column not in duplicates:
                    duplicates.append(column)
                seen.add(column)
            if duplicates:
                errors.append("duplicate column names: " + ", ".join(duplicates))

            row_count = 0
            blank_rows = 0
            inconsistent_rows = []
            expected_width = len(header)

            for line_number, row in enumerate(reader, start=2):
                if not row or all(not value.strip() for value in row):
                    blank_rows += 1
                    continue
                row_count += 1
                if len(row) != expected_width:
                    inconsistent_rows.append(line_number)

            if inconsistent_rows:
                errors.append(
                    "rows with a different number of fields: "
                    + ", ".join(map(str, inconsistent_rows[:20]))
                )

            if errors:
                print("CSV structure check: FAILED")
                for error in errors:
                    print(f"- {error}")
                return 1

            print("CSV structure check: PASSED")
            print(f"Columns: {len(header)}")
            print(f"Non-blank data rows: {row_count}")
            print(f"Blank rows skipped: {blank_rows}")
            print("Note: structural checks do not establish data quality or validity.")
            return 0

    except (OSError, UnicodeError, csv.Error) as exc:
        print(f"ERROR: could not read CSV: {exc}", file=sys.stderr)
        return 1


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run basic structural checks on a CSV metadata file."
    )
    parser.add_argument("csv_file", type=Path, help="Path to the CSV file")
    args = parser.parse_args()
    return validate_csv(args.csv_file)


if __name__ == "__main__":
    raise SystemExit(main())
