from __future__ import annotations

from pathlib import Path
import subprocess
import sys


def test_create_pdfs_writes_pdf_files(tmp_path: Path) -> None:
    dictionary = tmp_path / "dict.txt"
    dictionary.write_text("\n".join(["kot", "koty", "kotem", "okot"]), encoding="utf-8")
    out_dir = tmp_path / "pdfs"

    subprocess.run(
        [
            sys.executable,
            "create_pdfs.py",
            "--input",
            str(dictionary),
            "--dict-name",
            "TEST",
            "--pdf-out-dir",
            str(out_dir),
            "--min-length",
            "2",
            "--max-length",
            "5",
        ],
        check=True,
        cwd=Path(__file__).resolve().parents[1],
    )

    produced = sorted(out_dir.glob("TEST*.pdf"))
    assert produced
    for pdf in produced:
        assert pdf.stat().st_size > 0
