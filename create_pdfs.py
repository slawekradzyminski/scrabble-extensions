#!/usr/bin/env python3
from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path
import sys
from typing import Dict, List

from extensions_core import Row, build_rows_for_dictionary, normalize_inputs

HEADER_LEFT = "przedłużki lewe"
HEADER_WORD = "słowo"
HEADER_RIGHT = "przedłużki prawe"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build PDF extension tables from dictionary word lists."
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
        "--pdf-out-dir",
        default="pdf_out",
        help="Directory for generated PDF files.",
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
    parser.add_argument(
        "--rows-per-page",
        type=int,
        default=58,
        help="Rows per page in the PDF table.",
    )
    parser.add_argument(
        "--font-path",
        default=None,
        help="Optional path to a TTF font with Polish glyphs.",
    )
    parser.add_argument(
        "--font-name",
        default="Helvetica",
        help="Font name to use in the PDF (registers --font-path if given).",
    )
    return parser.parse_args()


def ensure_reportlab():
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
    except ImportError as exc:
        raise RuntimeError(
            "Missing reportlab. Install it with `uv sync` or `python3 -m pip install reportlab`."
        ) from exc
    return canvas, A4, pdfmetrics, TTFont


def resolve_font(font_path: str | None, font_name: str) -> str:
    _, _, pdfmetrics, TTFont = ensure_reportlab()
    if font_path:
        pdfmetrics.registerFont(TTFont(font_name, font_path))
        return font_name

    candidates = [
        ("DejaVuSans", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        ("DejaVuSans", "/Library/Fonts/DejaVuSans.ttf"),
        ("DejaVuSans", "/System/Library/Fonts/Supplemental/DejaVuSans.ttf"),
        ("ArialUnicodeMS", "/Library/Fonts/Arial Unicode.ttf"),
        ("ArialUnicodeMS", "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"),
    ]

    for candidate_name, candidate_path in candidates:
        if Path(candidate_path).exists():
            pdfmetrics.registerFont(TTFont(candidate_name, candidate_path))
            return candidate_name

    print(
        "warning: no Polish-capable TTF font found; falling back to Helvetica",
        file=sys.stderr,
    )
    return "Helvetica"


def draw_grid(c, row_count: int, include_header: bool) -> None:
    x_left = 88.3
    x_mid = 227.77
    x_right = 367.23
    col_width = 139.47
    row_height = 13
    header_y = 793

    if include_header:
        c.setLineWidth(2)
        c.setFillColorRGB(0.75294, 0.75294, 0.75294)
        for x in (x_left, x_mid, x_right):
            c.rect(x, header_y, col_width, row_height, stroke=1, fill=1)

    c.setLineWidth(0.5)
    c.setFillColorRGB(1, 1, 1)
    grid_top = 780 if include_header else 793
    for i in range(row_count):
        y = grid_top - i * row_height
        for x in (x_left, x_mid, x_right):
            c.rect(x, y, col_width, row_height, stroke=1, fill=0)


def render_pdf(rows: List[Row], output_path: Path, rows_per_page: int, font_name: str, font_size: int) -> None:
    canvas, A4, _, _ = ensure_reportlab()
    c = canvas.Canvas(str(output_path), pagesize=A4)

    x_left_text = 90.3
    x_mid_text = 229.77
    x_right_text = 369.23
    row_height = 13
    text_offset = 2
    data_top_with_header = 780
    data_top_no_header = 793
    header_text_y = 795

    for page_index, page_start in enumerate(range(0, len(rows), rows_per_page)):
        include_header = page_index == 0
        # `showPage()` resets graphics state, so the font must be set on each page.
        c.setFont(font_name, font_size)
        page_rows = rows[page_start : page_start + rows_per_page]
        draw_grid(c, len(page_rows), include_header)
        c.setFillColorRGB(0, 0, 0)
        if include_header:
            c.drawString(x_left_text, header_text_y, HEADER_LEFT)
            c.drawString(x_mid_text, header_text_y, HEADER_WORD)
            c.drawString(x_right_text, header_text_y, HEADER_RIGHT)
        data_top = data_top_with_header if include_header else data_top_no_header
        for i, (word, left_text, right_text) in enumerate(page_rows):
            y = data_top - i * row_height + text_offset
            if left_text:
                c.drawString(x_left_text, y, left_text)
            c.drawString(x_mid_text, y, word)
            if right_text:
                c.drawString(x_right_text, y, right_text)
        c.showPage()
    c.save()


def main() -> int:
    args = parse_args()
    try:
        inputs = normalize_inputs(args.input, args.dict_name)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    output_dir = Path(args.pdf_out_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    font_name = resolve_font(args.font_path, args.font_name)

    for input_path, dict_name in inputs:
        path = Path(input_path)
        print(f"Loading {path}...")
        print(f"Computing extensions for {dict_name}...")
        rows = build_rows_for_dictionary(
            path=path,
            min_len=args.min_length,
            max_len=args.max_length,
        )
        by_length: Dict[int, List[Row]] = defaultdict(list)
        for row in rows:
            by_length[len(row[0])].append(row)
        for length in sorted(by_length):
            output_path = output_dir / f"{dict_name}{length}.pdf"
            print(f"Writing {output_path}...")
            render_pdf(
                rows=by_length[length],
                output_path=output_path,
                rows_per_page=args.rows_per_page,
                font_name=font_name,
                font_size=9,
            )
    print("Done.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
