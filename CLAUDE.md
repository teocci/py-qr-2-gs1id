# qr2s — Agent Operating Guide

## Quick Status Dashboard

| Field       | Value                        |
|-------------|------------------------------|
| Phase       | 5 / 5                        |
| Status      | DONE                         |
| Next action | Project complete              |
| Docs        | [DESIGN.md](DESIGN.md) · [PROGRESS.md](PROGRESS.md) |

---

## Commands

```bash
# Resolve venv once (Windows)
VENV=".venv/Scripts"

# Install / reinstall
$VENV/pip install -e ".[dev]"

# Run CLI
$VENV/qr-decode "qrcodes/M55 50ml.pdf" --quiet
$VENV/qr-decode "qrcodes/M55 50ml.pdf" --page 1 --quiet
$VENV/qr-decode FILE [FILE...] --output-format ndjson --quiet
$VENV/qr-decode FILE [FILE...] --output-format gs1 --quiet
$VENV/qr-decode FILE --output-format gs1 --output-file output.txt --quiet
$VENV/qr-decode FILE --output-format gs1-table --quiet
$VENV/qr-decode FILE --output-format gs1-table --show-error --quiet
$VENV/qr-decode FILE --output-format gs1-table --columns "Page,GS1-ID,Error" --quiet
$VENV/qr-decode FILE --output-format gs1-table --columns "Source,Page,Status,GS1" --quiet

# Run tests
$VENV/python -m pytest tests/ -v --tb=short
```

---

## Rules (summary)

Full rules: [.claude/rules/](.claude/rules/)

- Python 3.11.9 · single quotes · f-strings · `X | Y` unions · no `typing` module
- `list[str]` not `List[str]` · `@dataclass(slots=True)` for data objects
- Functions ≤30 lines · max 3 indent levels · Google-style docstrings
- No hardcoding: env vars → config files → dataclass defaults
- `logging` module only (no `print`) · custom exceptions in `exceptions.py`
- No bare `except:` · use `raise X from e` chaining

---

## Exit Codes

| Code | Meaning |
|------|---------|
| 0    | All pages decoded successfully |
| 1    | One or more pages failed |
| 2    | Fatal error (bad file, bad args) |

## Version Scheme

Phase naming: `N` = core implementation · `NA` = sub-phase of N · `F-N` = fix · `I-N` = improvement

## Commit Style

- Never add `Co-Authored-By` trailers to commit messages.
