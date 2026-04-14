'''2D barcode decoder using pyzbar (QR) and pylibdmtx (DataMatrix).

Tries pyzbar first for QR codes, then falls back to pylibdmtx for
DataMatrix codes. Never raises exceptions.

Key function:
    decode_image: decode a 2D barcode from a PIL image, returning a QRResult.
'''

import logging

from PIL import Image
from pylibdmtx.pylibdmtx import decode as dmtx_decode
from pyzbar import pyzbar

from qr2s.constants import DECODE_ENCODING_FALLBACK, DECODE_ENCODING_PRIMARY, DMTX_FALLBACK_SCALES
from qr2s.models.result import GS1Record, QRResult
from qr2s.parsers.gs1 import GS1Parser

logger = logging.getLogger(__name__)

__all__ = ['decode_image']

_parser = GS1Parser()

DATAMATRIX_TYPE = 'DATAMATRIX'


def _decode_bytes(raw: bytes) -> str:
    '''Decode raw bytes into a string.

    Tries UTF-8 first, then falls back to Latin-1.

    Args:
        raw: Raw bytes from barcode symbol data.

    Returns:
        Decoded string.
    '''
    try:
        return raw.decode(DECODE_ENCODING_PRIMARY)
    except UnicodeDecodeError:
        return raw.decode(DECODE_ENCODING_FALLBACK)


def _try_pyzbar(image: Image.Image) -> tuple[str, str] | None:
    '''Try decoding with pyzbar (QR codes, EAN, Code128, etc.).

    Args:
        image: PIL image to scan.

    Returns:
        Tuple of (raw_data, data_type) if found, else None.
    '''
    try:
        symbols = pyzbar.decode(image)
    except Exception as exc:
        logger.debug('pyzbar failed: %s', exc)
        return None

    if not symbols:
        return None

    symbol = symbols[0]
    if len(symbols) > 1:
        logger.debug('pyzbar: multiple symbols, using first')
    return _decode_bytes(symbol.data), symbol.type


def _try_dmtx(image: Image.Image) -> tuple[str, str] | None:
    '''Try decoding with pylibdmtx (DataMatrix codes).

    Attempts the image at its original size first, then retries at each scale
    in DMTX_FALLBACK_SCALES. pylibdmtx can fail at certain exact pixel
    dimensions, and rescaling reliably recovers those cases.

    Args:
        image: PIL image to scan.

    Returns:
        Tuple of (raw_data, DATAMATRIX_TYPE) if found, else None.
    '''
    candidates = [image] + [
        image.resize(
            (max(1, int(image.width * s)), max(1, int(image.height * s))),
            Image.LANCZOS,
        )
        for s in DMTX_FALLBACK_SCALES
    ]
    for candidate in candidates:
        try:
            results = dmtx_decode(candidate)
        except Exception as exc:
            logger.debug('pylibdmtx failed: %s', exc)
            continue
        if not results:
            continue
        if len(results) > 1:
            logger.debug('pylibdmtx: multiple symbols, using first')
        return _decode_bytes(results[0].data), DATAMATRIX_TYPE
    return None


def decode_image(
    source: str,
    page: int,
    image: Image.Image,
    *,
    no_gs1: bool = False,
) -> QRResult:
    '''Decode a 2D barcode from a PIL image.

    Tries pyzbar (QR codes) first, then pylibdmtx (DataMatrix).
    Never raises exceptions. Returns a QRResult with success=False on failure.

    Args:
        source: Basename of the input file (for result metadata).
        page: 1-based page number (for result metadata).
        image: PIL image to scan for barcodes.
        no_gs1: If True, skip GS1 parsing and leave gs1=None.

    Returns:
        QRResult with decoded data, or a failure result if nothing found.
    '''
    decoded = _try_pyzbar(image)
    if decoded is None:
        decoded = _try_dmtx(image)

    if decoded is None:
        logger.debug('No barcode found on %s page %d', source, page)
        return _failure(source, page, 'no barcode found')

    raw_data, data_type = decoded

    gs1: GS1Record | None = None
    if not no_gs1:
        gs1 = _parser.parse(raw_data)

    logger.debug('Decoded %s page %d: type=%s, len=%d', source, page, data_type, len(raw_data))

    return QRResult(
        source=source,
        page=page,
        success=True,
        raw_data=raw_data,
        data_type=data_type,
        gs1=gs1,
    )


def _failure(source: str, page: int, error: str) -> QRResult:
    '''Build a failure QRResult.

    Args:
        source: Basename of the input file.
        page: 1-based page number.
        error: Human-readable error description.

    Returns:
        QRResult with success=False.
    '''
    return QRResult(
        source=source,
        page=page,
        success=False,
        raw_data='',
        data_type='',
        gs1=None,
        error=error,
    )
