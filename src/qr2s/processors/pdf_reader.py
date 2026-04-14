'''PDF page renderer using PyMuPDF (fitz).

Yields (page_number, PIL.Image) tuples for each page in a PDF file,
optionally filtered to a specific set of pages.

Key class:
    PDFReader: opens a PDF and iterates over rendered page images.
'''

import logging
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import fitz
from PIL import Image

from qr2s.constants import DEFAULT_COLORSPACE, DEFAULT_DPI
from qr2s.exceptions import PDFError

logger = logging.getLogger(__name__)

__all__ = ['PDFReader']


@dataclass(slots=True)
class PDFReader:
    '''Renders PDF pages to PIL images via PyMuPDF.

    Attributes:
        dpi: Resolution for rendering pages.
    '''

    dpi: int = DEFAULT_DPI

    def iter_pages(
        self,
        path: Path,
        pages: set[int] | None = None,
    ) -> Iterator[tuple[int, Image.Image]]:
        '''Yield (page_number, image) for each page in the PDF.

        Args:
            path: Path to the PDF file.
            pages: Optional set of 1-based page numbers to include.
                None means all pages.

        Yields:
            Tuples of (1-based page number, PIL.Image in RGB mode).

        Raises:
            PDFError: If the PDF cannot be opened or a page cannot be rendered.
        '''
        str_path = str(path)
        try:
            doc = fitz.open(str_path)
        except Exception as exc:
            raise PDFError(str_path, f'cannot open PDF: {exc}') from exc

        try:
            page_count = len(doc)
            logger.debug('Opened %s (%d pages, dpi=%d)', path.name, page_count, self.dpi)

            for page_idx in range(page_count):
                page_num = page_idx + 1
                if pages is not None and page_num not in pages:
                    logger.debug('Skipping page %d (not in filter)', page_num)
                    continue

                yield self._render_page(doc, page_idx, page_num, str_path)
        finally:
            doc.close()

    def _render_page(
        self,
        doc: fitz.Document,
        page_idx: int,
        page_num: int,
        str_path: str,
    ) -> tuple[int, Image.Image]:
        '''Render a single page to a PIL Image.

        Args:
            doc: Open fitz document.
            page_idx: 0-based page index.
            page_num: 1-based page number (for logging/errors).
            str_path: File path string (for error messages).

        Returns:
            Tuple of (page_num, PIL.Image).

        Raises:
            PDFError: If the page cannot be rendered.
        '''
        try:
            page = doc.load_page(page_idx)
            zoom = self.dpi / 72.0
            matrix = fitz.Matrix(zoom, zoom)
            pix = page.get_pixmap(matrix=matrix, colorspace=fitz.csRGB)
            img = Image.frombytes(
                DEFAULT_COLORSPACE.upper(),
                (pix.width, pix.height),
                pix.samples,
            )
            logger.debug('Rendered page %d (%dx%d)', page_num, pix.width, pix.height)
            return page_num, img
        except PDFError:
            raise
        except Exception as exc:
            raise PDFError(str_path, f'cannot render page {page_num}: {exc}') from exc
