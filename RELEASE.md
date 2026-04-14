# Release Guide — qr2s / qr-decode

## Quick Status Dashboard

| Field | Value |
|-------|-------|
| Current version | `0.1.0` |
| Version files | `pyproject.toml:7` · `src/qr2s/__init__.py:15` |
| Entry point | `qr2s.cli:main` → binary `qr-decode` |
| Release workflow | `.github/workflows/release.yml` |
| PyInstaller spec | `packaging/qr-decode.spec` |
| Trigger | Push tag `v*` OR `workflow_dispatch` |
| Artifacts | `qr-decode-{ver}-{os}-{arch}.zip` (single-file binary) |

---

## Version Bump

**Two files must stay in sync** — bump both atomically:

| File | Location | Pattern |
|------|----------|---------|
| `pyproject.toml` | line 7 | `version = '0.1.0'` |
| `src/qr2s/__init__.py` | line 15 | `__version__ = '0.1.0'` |

Bump → commit → tag → push tag (workflow auto-fires):

```bash
# 1. Edit both version files to NEW_VERSION
# 2. Commit
git add pyproject.toml src/qr2s/__init__.py
git commit -m "chore: bump version to NEW_VERSION"
# 3. Tag
git tag vNEW_VERSION
# 4. Push tag (triggers release workflow)
git push origin vNEW_VERSION
```

---

## Release Process

| Step | Action |
|------|--------|
| 1 | Bump version in both files (see above) |
| 2 | Run tests: `$VENV/python -m pytest tests/ -v` |
| 3 | Commit + tag + push tag |
| 4 | Monitor: Actions → Release → build matrix (3 jobs) |
| 5 | Verify release page has 3 zip attachments |

---

## Build Artifacts

| Platform | Runner | Binary | Archive |
|----------|--------|--------|---------|
| Windows | `windows-latest` | `qr-decode.exe` | `qr-decode-{ver}-windows-x64.zip` |
| Linux | `ubuntu-latest` | `qr-decode` | `qr-decode-{ver}-linux-x64.zip` |
| macOS | `macos-latest` | `qr-decode` | `qr-decode-{ver}-macos-arm64.zip` |

Build mode: **one-dir** (PyInstaller `--onedir`). No temp-dir extraction on launch — fast CLI startup. Native libs (`libzbar`, `libdmtx`) bundled via `collect_all` in spec.

---

## Manual Trigger (no tag)

```
GitHub → Actions → Release → Run workflow → branch: main
```

Produces artifacts only — skips the `release` job (requires `refs/tags/v*`).

---

## Local Build Test

```bash
# Windows
VENV=".venv/Scripts"
$VENV/pip install pyinstaller
$VENV/pyinstaller packaging/qr-decode.spec --noconfirm --clean
./dist/qr-decode.exe --help

# Linux / macOS
sudo apt-get install -y libzbar0 libdmtx0   # Linux
brew install zbar libdmtx                    # macOS
pyinstaller packaging/qr-decode.spec --noconfirm --clean
./dist/qr-decode --help
```

---

## Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| `OSError: Unable to find zbar shared library` | `libzbar` not installed | Install system lib (see above) |
| `OSError: Unable to find dmtx shared library` | `libdmtx` not installed | Install system lib (see above) |
| `ModuleNotFoundError: qr2s.*` | Hidden import missing | Add module to `hiddenimports` in `packaging/qr-decode.spec` |
| Smoke test exits non-zero | Binary broken | Check PyInstaller warnings in build log for missing hooks |
| macOS binary quarantined | Gatekeeper | `xattr -dr com.apple.quarantine ./qr-decode` |
