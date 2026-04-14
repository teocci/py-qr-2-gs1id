# PROGRESS — qr2s Implementation Tracker

## Quick Status Dashboard

| Field       | Value                        |
|-------------|------------------------------|
| Phase       | 5 / 5                        |
| Status      | DONE                         |
| Last update | 2026-04-14                   |
| Next action | Project complete              |
| Blocked by  | None                         |

---

## Phase Summary

| # | Name                        | Status | Files created |
|---|-----------------------------|--------|---------------|
| 1 | Scaffold                    | DONE   | `pyproject.toml`, `src/qr2s/__init__.py`, `constants.py`, `exceptions.py`, `CLAUDE.md`, `DESIGN.md`, `PROGRESS.md` |
| 2 | Data Models & GS1 Parser    | DONE    | `models/result.py`, `parsers/gs1.py`, `tests/test_parsers/test_gs1.py` |
| 3 | Config & Page Range         | DONE    | `config.py`, `page_range.py`, `tests/test_page_range.py`, `tests/test_config.py` |
| 4 | Processors                  | DONE   | `processors/pdf_reader.py`, `image_reader.py`, `qr_decoder.py`, `dispatcher.py` + tests |
| 5 | Formatters, CLI & E2E       | DONE   | `formatters.py`, `cli.py`, `tests/conftest.py`, `test_formatters.py`, `test_cli.py`, E2E smoke test |

---

## Phase 1 — Scaffold (DONE)

**Goal:** Bare project structure + dependencies installed.

### Completed
- [x] `pyproject.toml` — build system, dependencies, entry point `qr-decode`
- [x] `src/qr2s/__init__.py` — package marker + version
- [x] `src/qr2s/constants.py` — all project-wide constants (DPI, GS1 AI map, extensions, env vars)
- [x] `src/qr2s/exceptions.py` — AppError hierarchy (ConfigError, PageRangeError, SourceError, PDFError, ImageError)
- [x] Dependencies installed via `pip install -e ".[dev]"`
- [x] `CLAUDE.md`, `DESIGN.md`, `PROGRESS.md` created

### Dependencies installed
- `pymupdf>=1.24.0` — PDF rendering (no external binary)
- `pyzbar>=0.1.9` — QR code decoding (zbar bundled on Windows)
- `pylibdmtx>=0.1.10` — DataMatrix decoding
- `pillow>=10.3.0` — image I/O
- `click>=8.1.7` — CLI framework
- `rich>=13.7.1` — terminal output
- `pytest`, `pytest-cov`, `pytest-mock` — testing

---

## Phase 2 — Data Models & GS1 Parser (DONE)

**Goal:** Core data structures + GS1 string parser with full test coverage.

### Completed
- [x] `src/qr2s/models/__init__.py` — re-exports `GS1Record`, `QRResult`
- [x] `src/qr2s/models/result.py` — `GS1Record` + `QRResult` @dataclass(slots=True), with `as_dict()` and `flat_dict()`
- [x] `src/qr2s/parsers/__init__.py` — re-exports `GS1Parser`
- [x] `src/qr2s/parsers/gs1.py` — `GS1Parser.parse()` (never raises, returns None on failure)
- [x] `tests/test_parsers/test_gs1.py` — 24 tests, all passing

### Test results
- 24/24 passed · 97% coverage on `parsers/gs1.py` · 100% on `models/result.py`
- Validated against real sample data from `M55 50ml.pdf`

---

## Phase 3 — Config & Page Range (DONE)

**Goal:** Environment-driven config + page range parser with tests.

### Completed
- [x] `src/qr2s/config.py` — `AppConfig` @dataclass(slots=True), reads `QR2S_DPI`, `QR2S_OUTPUT_FORMAT`, `QR2S_LOG_LEVEL`
- [x] `src/qr2s/page_range.py` — `parse_pages()` supports "all", "N", "N-M", "N,M", mixed
- [x] `tests/test_page_range.py` — 17 tests (14 parametrized valid/invalid + 3 edge cases)
- [x] `tests/test_config.py` — 12 tests (defaults, env overrides, effective_log_level)

### Test results
- 39/39 passed · 100% coverage on `config.py` and `page_range.py`

---

## Phase 4 — Processors (DONE)

**Goal:** PDF/image readers + QR decoder + source dispatcher.

### Completed
- [x] `src/qr2s/processors/__init__.py` — re-exports `PDFReader`, `ImageReader`, `decode_image`, `iter_source`
- [x] `src/qr2s/processors/pdf_reader.py` — `PDFReader.iter_pages()` renders PDF pages via PyMuPDF, yields `(page_num, Image)`
- [x] `src/qr2s/processors/image_reader.py` — `ImageReader.iter_pages()` loads image files via Pillow, yields `(1, Image)`
- [x] `src/qr2s/processors/qr_decoder.py` — `decode_image()` decodes QR (pyzbar) + DataMatrix (pylibdmtx), optionally parses GS1; never raises
- [x] `src/qr2s/processors/dispatcher.py` — `iter_source()` routes files to correct reader by extension
- [x] `tests/test_processors/` — 4 test files (pdf_reader, image_reader, qr_decoder, dispatcher)

### Test results
- 103/103 passed · 99% overall coverage
- New processor tests: 40 tests (10 pdf_reader, 7 image_reader, 10 qr_decoder, 13 dispatcher)

---

## Phase 5 — Formatters, CLI & E2E (DONE)

**Goal:** Complete CLI wiring, all output formats, end-to-end smoke test.

### Completed
- [x] `src/qr2s/formatters.py` — `format_results()` dispatches to `format_json/ndjson/csv/table/gs1/gs1_table`
- [x] `src/qr2s/cli.py` — Click CLI with `--page`, `--pages`, `--output-format`, `--output-file`, `--quiet`, `--verbose`, `--no-gs1`, `--show-error`, `--columns`
- [x] `tests/conftest.py` — shared fixtures (`sample_gs1_record`, `sample_qr_result`, `failed_qr_result`, `mixed_results`)
- [x] `tests/test_formatters.py` — 22 tests (json, ndjson, csv, table, dispatch)
- [x] `tests/test_cli.py` — 17 tests (exit codes, output formats, options)
- [x] Added `pylibdmtx>=0.1.10` for DataMatrix support (real PDF uses DataMatrix, not QR)
- [x] Raised default DPI from 150 → 300 (small label pages need higher resolution)
- [x] E2E smoke test: `qr-decode "qrcodes/M55 50ml.pdf" --page 1 --quiet` — exit 0, GTIN + serial decoded

### Post-phase additions
- [x] Added `gs1` output format — compact `01{gtin}21{serial}` per line
- [x] Fixed FNC1 parser: `<` is only treated as FNC1 substitute when no real `\x1d` is present (DataMatrix payloads use real `\x1d`, so `<` is literal)
- [x] Added `gs1-table` output format — Rich table with customizable columns
  - Default columns: `Source | Page | Status | GS1-ID` (compact `01{gtin}21{serial}`)
  - `--show-error` flag appends Error column
  - `--columns` option for full column control (Source, Page, Status, GS1-ID, GS1, GTIN, Serial, Lot, Expiry, Error)
  - `GS1-ID` = compact `01{gtin}21{serial}`, `GS1` = full raw barcode string with all AIs

### Test results
- 174/174 passed · 98% overall coverage
- E2E verified: JSON, NDJSON, CSV, table, GS1, GS1-table output formats all working
- DataMatrix decoding confirmed on all 96 pages of `M55 50ml.pdf`

### Smoke test output
```
qr-decode "qrcodes/M55 50ml.pdf" --page 1 --output-format table --quiet
┌──────────────┬──────┬────────┬────────────────┬───────────────┬───────┐
│ Source       │ Page │ Status │ GTIN           │ Serial        │ Error │
├──────────────┼──────┼────────┼────────────────┼───────────────┼───────┤
│ M55 50ml.pdf │ 1    │ OK     │ 08681301013184 │ 5fp>4xU)a(D(Y │       │
└──────────────┴──────┴────────┴────────────────┴───────────────┴───────┘

qr-decode "qrcodes/M55 50ml.pdf" --page 1 --output-format gs1-table --quiet
┌──────────────┬──────┬────────┬─────────────────────────────────┐
│ Source       │ Page │ Status │ GS1-ID                          │
├──────────────┼──────┼────────┼─────────────────────────────────┤
│ M55 50ml.pdf │ 1    │ OK     │ 0108681301013184215fp>4xU)a(D(Y │
└──────────────┴──────┴────────┴─────────────────────────────────┘

qr-decode "qrcodes/M55 50ml.pdf" --page 9 --output-format gs1 --quiet
0108681301013184215J97Si4C96tee
```
