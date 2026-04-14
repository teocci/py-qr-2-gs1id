# DESIGN — qr2s Architecture Reference

## Quick Status Dashboard

| Field       | Value                        |
|-------------|------------------------------|
| Phase       | 5 / 5                        |
| Version     | 0.1.0                        |
| Last update | 2026-04-14 (post-5)          |

---

## Data Flow

```
CLI (click)
  └── AppConfig (env vars + CLI options)
        └── SourceDispatcher → per input file:
              ├── PDFReader (fitz)     → (page_num, PIL.Image)   [PDF files]
              └── ImageReader (Pillow) → (1, PIL.Image)           [image files]
                    └── QRDecoder (pyzbar → pylibdmtx) → raw barcode string
                          └── GS1Parser → GS1Record
                                └── Formatter → JSON / NDJSON / CSV / table / GS1 / GS1-table / GS1-CSV
```

---

## Module Map

| Module | Responsibility | Raises | Returns |
|--------|---------------|--------|---------|
| `constants.py` | All project constants | never | — |
| `exceptions.py` | Exception hierarchy | — | — |
| `config.py` | `AppConfig` from env+CLI | `ConfigError` | `AppConfig` |
| `page_range.py` | `parse_pages()` | `PageRangeError` | `set[int] \| None` |
| `models/result.py` | `QRResult`, `GS1Record` dataclasses | never | — |
| `parsers/gs1.py` | `GS1Parser.parse()` | **never** | `GS1Record \| None` |
| `processors/pdf_reader.py` | `PDFReader.iter_pages()` | `PDFError` | `(int, Image)` |
| `processors/image_reader.py` | `ImageReader.iter_pages()` | `ImageError` | `(int, Image)` |
| `processors/qr_decoder.py` | `decode_image()` (pyzbar → pylibdmtx) | **never** | `QRResult` |
| `processors/dispatcher.py` | `iter_source()` routes files | `SourceError` | `(int, Image)` |
| `formatters.py` | `format_json/ndjson/csv/table/gs1/gs1_table/gs1_csv` | never | `str` |
| `cli.py` | Orchestration + exit codes | catches all | — |

---

## Data Models

### `GS1Record` (`models/result.py`)

```python
@dataclass(slots=True)
class GS1Record:
    gtin: str | None        # AI 01: GTIN-14 (14 digits)
    serial: str | None      # AI 21: Serial Number (variable)
    lot: str | None         # AI 10: Lot/Batch Number (variable)
    expiry: str | None      # AI 17: Expiry date YYMMDD (6 digits)
    extra: dict[str, str]   # any other AIs found → {ai: value}
    raw: str                # original unmodified QR string
```

### `QRResult` (`models/result.py`)

```python
@dataclass(slots=True)
class QRResult:
    source: str             # basename of input file
    page: int               # 1-based page/image number
    success: bool
    raw_data: str           # decoded QR bytes as string (empty on failure)
    data_type: str          # symbol type: 'QRCODE' or 'DATAMATRIX'
    gs1: GS1Record | None   # parsed GS1 fields; None if not GS1
    error: str | None = None
```

### Agent JSON output shape

```json
{
  "source": "M55 50ml.pdf",
  "page": 1,
  "success": true,
  "data_type": "DATAMATRIX",
  "raw_data": "0108681301013184215fp>4xU)a(D(Y\u001d91EE11\u001d92Rjl4LL34Bq4...",
  "gs1": {
    "gtin": "08681301013184",
    "serial": "5fp>4xU)a(D(Y",
    "lot": null,
    "expiry": null,
    "extra": {},
    "raw": "0108681301013184215fp>4xU)a(D(Y\u001d91EE11\u001d92Rjl4LL34Bq4..."
  },
  "error": null
}
```

---

## GS1 Application Identifiers

| AI | Field   | Length   | Notes |
|----|---------|----------|-------|
| 01 | gtin    | 14 fixed | GTIN-14 product identifier |
| 17 | expiry  | 6 fixed  | YYMMDD format |
| 10 | lot     | variable | Terminated by FNC1 or end-of-string |
| 21 | serial  | variable | Terminated by FNC1 or end-of-string |

**FNC1 separator:** GS1 field separator is ASCII 0x1d (GS). In text-only QR representations it may appear as `<`. The parser only substitutes `<` → 0x1d when no real 0x1d bytes are present (DataMatrix payloads use real 0x1d, so `<` is literal).

**Sample decode:** `0108681301013184215fp>4xU)a(D(Y` (GS) `91EE11` (GS) `92Rjl4...`
- `01` + `08681301013184` → gtin
- `21` + `5fp>4xU)a(D(Y` → serial (`>` is a literal character, not FNC1)

---

## CLI Interface

```
qr-decode [OPTIONS] FILE [FILE...]

Options:
  --page INTEGER        Single page only (PDFs). Overrides --pages.
  --pages TEXT          Range: "1-10", "1,3,5", "1-5,8,10-12"
  --output-format TEXT  json|ndjson|csv|table|gs1|gs1-table|gs1-csv  [default: json]
  --output-file PATH    Write to file instead of stdout.
  --output-dir PATH     Write one output file per source into this directory.
                        Mutually exclusive with --output-file.
  --quiet               Suppress all stderr (for agent pipelines)
  --verbose             Debug logging to stderr
  --no-gs1              Skip GS1 parsing
  --show-error          Add Error column to gs1-table / gs1-csv output
  --columns TEXT        Comma-separated columns for gs1-table / gs1-csv
  --help
```

**Exit codes:** `0` all success · `1` partial failure · `2` fatal error

### File extension mapping for `--output-dir`

| Format | Extension |
|--------|-----------|
| `json` | `.json` |
| `ndjson` | `.ndjson` |
| `csv` | `.csv` |
| `table` | `.txt` |
| `gs1` | `.txt` |
| `gs1-table` | `.txt` |
| `gs1-csv` | `.csv` |

### `gs1-table` / `gs1-csv` Column Reference

Default columns: `Source`, `Page`, `Status`, `GS1-ID`

| Column | Content |
|--------|---------|
| `Source` | Input file basename |
| `Page` | 1-based page number |
| `Status` | OK / FAIL |
| `GS1-ID` | Compact `01{gtin}21{serial}` (default) |
| `GS1` | Full raw barcode string (all AIs) |
| `GTIN` | GTIN-14 only |
| `Serial` | Serial number only |
| `Lot` | Lot/batch number |
| `Expiry` | Expiry date (YYMMDD) |
| `Error` | Error message (empty on success) |

Use `--show-error` to append the Error column, or `--columns` for full control:

```bash
# Rich table (terminal display)
qr-decode file.pdf --output-format gs1-table --columns "Source,Page,Status,GS1,Error"

# Machine-readable CSV with same column selection
qr-decode file.pdf --output-format gs1-csv --columns "Page,GS1-ID"

# Batch: one CSV per PDF written to outputs/
qr-decode qrcodes/*.pdf --output-format gs1-csv --columns "Page,GS1-ID" --output-dir outputs/
```

---

## Environment Variables

| Variable             | Default   | Description |
|----------------------|-----------|-------------|
| `QR2S_DPI`           | `300`     | PDF rendering DPI |
| `QR2S_OUTPUT_FORMAT` | `json`    | Default output format |
| `QR2S_OUTPUT_DIR`    | —         | Default output directory (same as `--output-dir`) |
| `QR2S_LOG_LEVEL`     | `WARNING` | Python logging level |

---

## Supported Input Formats

| Extension | Reader | Notes |
|-----------|--------|-------|
| `.pdf` | `PDFReader` (fitz/pymupdf) | One barcode per page; `--pages` filter applies |
| `.png`, `.jpg`, `.jpeg` | `ImageReader` (Pillow) | Single barcode per file; page always = 1 |
| `.tiff`, `.tif`, `.bmp`, `.webp` | `ImageReader` (Pillow) | Same as above |

---

## Error Handling Contract

```
CLI boundary          catches AppError → stderr message + exit 2
                      counts results   → exit 1 if any success=False
Config/PageRange      → ConfigError, PageRangeError (exit 2)
SourceDispatcher      → SourceError for unknown extension (exit 2)
PDFReader             → PDFError (exit 2 — unrecoverable)
ImageReader           → ImageError → logged, QRResult(success=False) (exit 1)
QRDecoder             → NEVER raises → QRResult(success=False, error=...)
GS1Parser             → NEVER raises → gs1=None on any parse failure
```

---

## Dependency Rationale

| Package | Why chosen |
|---------|-----------|
| `pymupdf` | Self-contained PDF renderer; no Ghostscript/poppler needed |
| `pyzbar` | Fast QR code decoding; bundles zbar DLL in Windows wheel |
| `pylibdmtx` | DataMatrix decoding; fallback when pyzbar finds nothing |
| `pillow` | Universal image I/O; bridge between fitz pixmaps and pyzbar |
| `click` | Type-safe CLI; automatic help generation |
| `rich` | Tables, progress bar; auto-suppresses when not TTY |
