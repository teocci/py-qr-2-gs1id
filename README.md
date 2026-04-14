# qr-decode

Decode GS1 barcodes from PDFs and images. Outputs structured data for pipelines and automation.

## Install

```bash
pip install qr2s
```

## Usage

```
qr-decode FILE [FILE ...] [OPTIONS]
```

| Option | Default | Description |
|---|---|---|
| `--page INT` | — | Single page (PDFs only) |
| `--pages TEXT` | `all` | Page range: `1-5`, `1,3,5`, `1-5,8` |
| `--output-format` | `json` | See [Formats](#formats) |
| `--output-file PATH` | stdout | Write output to file |
| `--no-gs1` | — | Skip GS1 field parsing |
| `--show-error` | — | Include error column in tables |
| `--columns TEXT` | — | Custom columns for `gs1-table` |
| `--quiet` | — | Suppress stderr |
| `--verbose` | — | Enable debug logging |

## Formats

`json` · `ndjson` · `csv` · `table` · `gs1` · `gs1-table`

## Environment

| Variable | Default | Description |
|---|---|---|
| `QR2S_DPI` | `300` | PDF render resolution |
| `QR2S_OUTPUT_FORMAT` | `json` | Default output format |
| `QR2S_LOG_LEVEL` | `WARNING` | Logging verbosity |

## Exit codes

| Code | Meaning |
|---|---|
| `0` | All pages decoded |
| `1` | One or more pages failed |
| `2` | Fatal error |
