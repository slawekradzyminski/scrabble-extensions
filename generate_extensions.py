#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
from pathlib import Path
import sys

from extensions_core import build_rows_for_dictionary, normalize_inputs


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build left/right extensions from dictionary word lists and emit CSV."
    )
    parser.add_argument(
        "--input",
        action="append",
        required=True,
        help="Path to dictionary word list (UTF-8), one word per line.",
    )
    parser.add_argument(
        "--dict-name",
        action="append",
        help="Dictionary name for each --input. Repeat in the same order.",
    )
    parser.add_argument(
        "--csv-out",
        default="extensions.csv",
        help="CSV output path (combined for all dictionaries).",
    )
    parser.add_argument(
        "--min-length",
        type=int,
        default=2,
        help="Minimum word length to include in outputs.",
    )
    parser.add_argument(
        "--max-length",
        type=int,
        default=15,
        help="Maximum word length to include in outputs.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        inputs = normalize_inputs(args.input, args.dict_name)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    csv_path = Path(args.csv_out)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    csv_handle = csv_path.open("w", encoding="utf-8", newline="")
    writer = csv.writer(csv_handle)
    writer.writerow(["dictionary", "word", "left_extensions", "right_extensions"])

    for input_path, dict_name in inputs:
        path = Path(input_path)
        print(f"Loading {path}...")
        print(f"Computing extensions for {dict_name}...")
        rows = build_rows_for_dictionary(
            path=path,
            min_len=args.min_length,
            max_len=args.max_length,
        )
        for word, left_text, right_text in rows:
            writer.writerow([dict_name, word, left_text, right_text])
    csv_handle.close()

    print("Done.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
