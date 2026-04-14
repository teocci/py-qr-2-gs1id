'''Tests for PDFReader.'''

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from PIL import Image

from qr2s.exceptions import PDFError
from qr2s.processors.pdf_reader import PDFReader


@pytest.fixture()
def reader():
    return PDFReader(dpi=300)


def _make_mock_page(width=100, height=100):
    '''Create a mock fitz page that returns a valid pixmap.'''
    pix = MagicMock()
    pix.width = width
    pix.height = height
    # 3 bytes per pixel (RGB) * width * height
    pix.samples = b'\xff' * (width * height * 3)
    page = MagicMock()
    page.get_pixmap.return_value = pix
    return page


def _make_mock_doc(page_count=3):
    '''Create a mock fitz document with N pages.'''
    doc = MagicMock()
    doc.__len__ = MagicMock(return_value=page_count)
    doc.load_page.side_effect = lambda idx: _make_mock_page()
    return doc


class TestPDFReaderIterPages:
    '''Tests for PDFReader.iter_pages().'''

    @patch('qr2s.processors.pdf_reader.fitz')
    def test_yields_all_pages(self, mock_fitz, reader):
        mock_fitz.open.return_value = _make_mock_doc(3)
        mock_fitz.Matrix = MagicMock()
        mock_fitz.csRGB = 'rgb'

        results = list(reader.iter_pages(Path('test.pdf')))

        assert len(results) == 3
        assert [r[0] for r in results] == [1, 2, 3]
        for _, img in results:
            assert isinstance(img, Image.Image)

    @patch('qr2s.processors.pdf_reader.fitz')
    def test_filters_pages(self, mock_fitz, reader):
        mock_fitz.open.return_value = _make_mock_doc(5)
        mock_fitz.Matrix = MagicMock()
        mock_fitz.csRGB = 'rgb'

        results = list(reader.iter_pages(Path('test.pdf'), pages={2, 4}))

        assert [r[0] for r in results] == [2, 4]

    @patch('qr2s.processors.pdf_reader.fitz')
    def test_empty_page_filter_yields_nothing(self, mock_fitz, reader):
        mock_fitz.open.return_value = _make_mock_doc(3)
        mock_fitz.Matrix = MagicMock()
        mock_fitz.csRGB = 'rgb'

        results = list(reader.iter_pages(Path('test.pdf'), pages={10}))

        assert results == []

    @patch('qr2s.processors.pdf_reader.fitz')
    def test_none_pages_yields_all(self, mock_fitz, reader):
        mock_fitz.open.return_value = _make_mock_doc(2)
        mock_fitz.Matrix = MagicMock()
        mock_fitz.csRGB = 'rgb'

        results = list(reader.iter_pages(Path('test.pdf'), pages=None))

        assert len(results) == 2

    @patch('qr2s.processors.pdf_reader.fitz')
    def test_open_failure_raises_pdf_error(self, mock_fitz, reader):
        mock_fitz.open.side_effect = RuntimeError('corrupted file')

        with pytest.raises(PDFError, match='cannot open PDF'):
            list(reader.iter_pages(Path('bad.pdf')))

    @patch('qr2s.processors.pdf_reader.fitz')
    def test_render_failure_raises_pdf_error(self, mock_fitz, reader):
        doc = _make_mock_doc(1)
        bad_page = MagicMock()
        bad_page.get_pixmap.side_effect = RuntimeError('render failed')
        doc.load_page.side_effect = None
        doc.load_page.return_value = bad_page
        mock_fitz.open.return_value = doc
        mock_fitz.Matrix = MagicMock()
        mock_fitz.csRGB = 'rgb'

        with pytest.raises(PDFError, match='cannot render page 1'):
            list(reader.iter_pages(Path('test.pdf')))

    @patch('qr2s.processors.pdf_reader.fitz')
    def test_doc_closed_after_iteration(self, mock_fitz, reader):
        doc = _make_mock_doc(1)
        mock_fitz.open.return_value = doc
        mock_fitz.Matrix = MagicMock()
        mock_fitz.csRGB = 'rgb'

        list(reader.iter_pages(Path('test.pdf')))

        doc.close.assert_called_once()

    @patch('qr2s.processors.pdf_reader.fitz')
    def test_doc_closed_on_error(self, mock_fitz, reader):
        doc = _make_mock_doc(1)
        bad_page = MagicMock()
        bad_page.get_pixmap.side_effect = RuntimeError('boom')
        doc.load_page.side_effect = None
        doc.load_page.return_value = bad_page
        mock_fitz.open.return_value = doc
        mock_fitz.Matrix = MagicMock()
        mock_fitz.csRGB = 'rgb'

        with pytest.raises(PDFError):
            list(reader.iter_pages(Path('test.pdf')))

        doc.close.assert_called_once()

    def test_custom_dpi(self):
        reader = PDFReader(dpi=300)
        assert reader.dpi == 300

    def test_default_dpi(self):
        reader = PDFReader()
        assert reader.dpi == 300
