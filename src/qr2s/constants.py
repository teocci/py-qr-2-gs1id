'''Project-wide constants for qr2s.

All magic numbers, string literals, and environment variable names live here.
'''

# PDF rendering
DEFAULT_DPI: int = 300
DEFAULT_COLORSPACE: str = 'rgb'

# Output formats
DEFAULT_OUTPUT_FORMAT: str = 'json'
VALID_OUTPUT_FORMATS: frozenset[str] = frozenset({
    'json', 'ndjson', 'csv', 'table', 'gs1', 'gs1-table', 'gs1-csv',
})

# GS1 decoding
GS1_FNC1_CHARS: frozenset[str] = frozenset({'<', '\x1d'})

# GS1 Application Identifier map: AI → (field_name, fixed_length | None for variable)
GS1_AI_MAP: dict[str, tuple[str, int | None]] = {
    '01': ('gtin', 14),
    '17': ('expiry', 6),
    '10': ('lot', None),
    '21': ('serial', None),
}

# Variable-length AI max lengths (GS1 spec)
GS1_VARIABLE_MAX_LEN: int = 20

# QR decode encoding
DECODE_ENCODING_PRIMARY: str = 'utf-8'
DECODE_ENCODING_FALLBACK: str = 'latin-1'

# DataMatrix fallback scales tried when primary decode fails.
# pylibdmtx is sensitive to exact pixel dimensions; rescaling often fixes it.
DMTX_FALLBACK_SCALES: tuple[float, ...] = (0.5, 0.67, 1.33)

# Supported file extensions
IMAGE_EXTENSIONS: frozenset[str] = frozenset({'.png', '.jpg', '.jpeg', '.tiff', '.tif', '.bmp', '.webp'})
PDF_EXTENSIONS: frozenset[str] = frozenset({'.pdf'})

# Maps output format name → file extension used by --output-dir
FORMAT_EXTENSIONS: dict[str, str] = {
    'json': '.json',
    'ndjson': '.ndjson',
    'csv': '.csv',
    'table': '.txt',
    'gs1': '.txt',
    'gs1-table': '.txt',
    'gs1-csv': '.csv',
}

# Environment variable names
ENV_DPI: str = 'QR2S_DPI'
ENV_OUTPUT_FORMAT: str = 'QR2S_OUTPUT_FORMAT'
ENV_OUTPUT_DIR: str = 'QR2S_OUTPUT_DIR'
ENV_LOG_LEVEL: str = 'QR2S_LOG_LEVEL'

# Logging
DEFAULT_LOG_LEVEL: str = 'WARNING'
DEBUG_LOG_LEVEL: str = 'DEBUG'

# CSV / table column definitions
CSV_HEADER: list[str] = ['source', 'page', 'success', 'data_type', 'raw_data',
                          'gtin', 'serial', 'lot', 'expiry', 'error']
TABLE_COLUMNS: list[str] = ['Source', 'Page', 'Status', 'GTIN', 'Serial', 'Error']

# GS1 table column definitions
GS1_TABLE_DEFAULT_COLUMNS: list[str] = ['Source', 'Page', 'Status', 'GS1-ID']
GS1_TABLE_VALID_COLUMNS: frozenset[str] = frozenset({
    'Source', 'Page', 'Status', 'GS1-ID', 'GS1', 'GTIN', 'Serial', 'Lot', 'Expiry', 'Error',
})
