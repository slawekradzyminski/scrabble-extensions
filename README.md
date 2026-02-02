# Scrabble Extensions Generator

This project generates:
- a combined CSV with left/right word extensions,
- PDF tables split by dictionary and word length (2-15).

## Files
- `generate_extensions.py` - CSV generation.
- `create_pdfs.py` - PDF generation.
- `extensions_core.py` - shared extension computation logic.
- `osps.txt` - OSPS dictionary input (one word per line, UTF-8).
- `sjp.txt` - SJP dictionary input (one word per line, UTF-8).

## Dictionary sources
- `sjp.txt` source: https://sjp.pl/sl/growy/
- `osps.txt` source: https://github.com/nathell/psps

## Requirements
- Python 3.10+
- `uv` (recommended) or `pip`

## Install dependencies

Using `uv`:

```bash
uv sync
```

Using `pip`:

```bash
python3 -m pip install reportlab
```

## Generate CSV

```bash
uv run python generate_extensions.py \
  --input osps.txt --dict-name OSPS \
  --input sjp.txt --dict-name SJP \
  --csv-out extensions.csv
```

## Generate PDFs

```bash
uv run python create_pdfs.py \
  --input osps.txt --dict-name OSPS \
  --input sjp.txt --dict-name SJP \
  --pdf-out-dir pdf_out
```

## Useful options
- `--min-length` / `--max-length` - word length range (default `2..15`)
- `--rows-per-page` - PDF density (default `58`)
- `--font-path` and `--font-name` - use a custom TTF font

## Run tests

```bash
uv run --group dev pytest
```
