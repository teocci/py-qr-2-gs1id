'''Source file dispatcher.

Routes input files to the appropriate reader based on file extension.

Key function:
    iter_source: yields (page_number, PIL.Image) from any supported file.
'''

import logging
from collections.abc import Iterator
from pathlib import Path

from PIL import Image

from qr2s.constants import IMAGE_EXTENSIONS, PDF_EXTENSIONS
from qr2s.exceptions import SourceError
from qr2s.processors.image_reader import ImageReader
from qr2s.processors.pdf_reader import PDFReader

logger = logging.getLogger(__name__)

__all__ = ['iter_source']


def iter_source(
    path: Path,
    *,
    dpi: int = 150,
    pages: set[int] | None = None,
) -> Iterator[tuple[int, Image.Image]]:
    '''Yield (page_number, image) for each page in the source file.

    Routes to PDFReader or ImageReader based on file extension.

    Args:
        path: Path to the input file.
        dpi: Rendering DPI (applies to PDFs only).
        pages: Optional set of 1-based page numbers to include.

    Yields:
        Tuples of (1-based page number, PIL.Image in RGB mode).

    Raises:
        SourceError: If the file does not exist or has an unsupported extension.
    '''
    if not path.is_file():
        raise SourceError(str(path), 'file does not exist')

    ext = path.suffix.lower()

    if ext in PDF_EXTENSIONS:
        logger.debug('Dispatching %s to PDFReader', path.name)
        reader = PDFReader(dpi=dpi)
        yield from reader.iter_pages(path, pages)
    elif ext in IMAGE_EXTENSIONS:
        logger.debug('Dispatching %s to ImageReader', path.name)
        reader = ImageReader()
        yield from reader.iter_pages(path, pages)
    else:
        supported = sorted(PDF_EXTENSIONS | IMAGE_EXTENSIONS)
        raise SourceError(str(path), f'unsupported extension {ext!r} (expected {supported})')
