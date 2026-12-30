"""Command-line entry point for exam-facility-ng."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Optional

from .analysis import analyze_exam, format_markdown_table


def _parse_cell(raw: str) -> Optional[float]:
    s = (raw or "").strip()
    if not s or s.lower() in {"-", "na", "n/a", "none"}:
        return None
    return float(s)


def _demo_reports() -> str:
    # Mirrors Joan Urevbu's anonymised SS3 facility diagnostic case study (36 scripts)
    rows = []
    for i in range(36):
        rows.append({
            "Maths Q1 (Fractions)": 10.0 if i < 30 else None,
            "Chem Q4 (Organic)": 2.9 if i < 28 else None,
            "Maths Q7 (Sphere density)": 8.0 if i == 0 else None,
        })
    reports = analyze_exam(
        {
            "Maths Q1 (Fractions)": 12.0,
            "Chem Q4 (Organic)": 12.0,
            "Maths Q7 (Sphere density)": 12.0,
        },
        rows,
    )
    return format_markdown_table(reports)


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="exam-facility",
        description="Compute question attempt rate, facility index, and reteach actions from exam CSVs (by Joan Urevbu).",
    )
    parser.add_argument("csv_path", nargs="?", help="Path to CSV with one row per student and one column per question.")
    parser.add_argument("--max-mark", type=float, default=12.0, help="Maximum mark per question (default: 12).")
    parser.add_argument("--id-col", default="student", help="Name of identifier column to ignore (default: student).")
    parser.add_argument("--demo", action="store_true", help="Print a sample SS3 diagnostic table.")
    args = parser.parse_args(argv)

    if args.demo or not args.csv_path:
        print(_demo_reports())
        return 0

    path = Path(args.csv_path)
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        if not reader.fieldnames:
            raise SystemExit("CSV has no header row.")
        qcols = [c for c in reader.fieldnames if c != args.id_col]
        rows = [{c: _parse_cell(r[c]) for c in qcols} for r in reader]

    reports = analyze_exam({c: args.max_mark for c in qcols}, rows)
    print(format_markdown_table(reports))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
