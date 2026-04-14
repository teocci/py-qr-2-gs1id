'''qr2s — CLI tool to decode GS1 QR codes from PDF pages and image files.

Optimized for AI agent consumption: structured JSON output, clean exit codes,
GS1 field parsing (GTIN, serial, lot, expiry).

Public API:
    PDFReader: yields (page_num, PIL.Image) from a PDF file.
    ImageReader: yields (1, PIL.Image) from an image file.
    QRDecoder: decodes a QR code from a PIL.Image.
    GS1Parser: parses a GS1-encoded QR string into a GS1Record.
    QRResult: dataclass representing one decoded result.
    GS1Record: dataclass representing parsed GS1 fields.
'''

__version__ = '0.1.0'
