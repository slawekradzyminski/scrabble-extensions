from __future__ import annotations

import csv
from pathlib import Path
import subprocess
import sys


def test_generate_extensions_writes_expected_csv(tmp_path: Path) -> None:
    dictionary = tmp_path / "dict.txt"
    dictionary.write_text("\n".join(["Ala", "BALA", "LAMA", "MALA", "ALAM"]), encoding="utf-8")

    csv_path = tmp_path / "extensions.csv"
    subprocess.run(
        [
            sys.executable,
            "generate_extensions.py",
            "--input",
            str(dictionary),
            "--dict-name",
            "TEST",
            "--csv-out",
            str(csv_path),
            "--min-length",
            "2",
            "--max-length",
            "5",
        ],
        check=True,
        cwd=Path(__file__).resolve().parents[1],
    )

    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    assert rows
    by_word = {row["word"]: row for row in rows}
    assert by_word["ALA"]["left_extensions"] == "B M"
    assert by_word["ALA"]["right_extensions"] == "M"
    assert by_word["BALA"]["left_extensions"] == ""
    assert by_word["BALA"]["right_extensions"] == ""
