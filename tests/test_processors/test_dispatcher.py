'''Tests for iter_source() dispatcher.'''

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from PIL import Image

from qr2s.exceptions import SourceError
from qr2s.processors.dispatcher import iter_source


def _make_image():
    '''Create a small real PIL image for testing.'''
    return Image.new('RGB', (10, 10), color='white')


class TestIterSource:
    '''Tests for iter_source().'''

    @patch('qr2s.processors.dispatcher.PDFReader')
    def test_pdf_dispatches_to_pdf_reader(self, mock_cls, tmp_path):
        pdf_file = tmp_path / 'test.pdf'
        pdf_file.write_bytes(b'fake pdf')
        img = _make_image()
        mock_reader = MagicMock()
        mock_reader.iter_pages.return_value = iter([(1, img), (2, img)])
        mock_cls.return_value = mock_reader

        results = list(iter_source(pdf_file, dpi=200))

        mock_cls.assert_called_once_with(dpi=200)
        mock_reader.iter_pages.assert_called_once_with(pdf_file, None)
        assert len(results) == 2

    @patch('qr2s.processors.dispatcher.ImageReader')
    def test_png_dispatches_to_image_reader(self, mock_cls, tmp_path):
        png_file = tmp_path / 'photo.png'
        png_file.write_bytes(b'fake png')
        img = _make_image()
        mock_reader = MagicMock()
        mock_reader.iter_pages.return_value = iter([(1, img)])
        mock_cls.return_value = mock_reader

        results = list(iter_source(png_file))

        mock_cls.assert_called_once()
        assert len(results) == 1

    @pytest.mark.parametrize('ext', ['.jpg', '.jpeg', '.tiff', '.tif', '.bmp', '.webp'])
    @patch('qr2s.processors.dispatcher.ImageReader')
    def test_image_extensions_dispatch(self, mock_cls, ext, tmp_path):
        img_file = tmp_path / f'photo{ext}'
        img_file.write_bytes(b'fake')
        mock_reader = MagicMock()
        mock_reader.iter_pages.return_value = iter([])
        mock_cls.return_value = mock_reader

        list(iter_source(img_file))

        mock_cls.assert_called_once()

    def test_unsupported_extension_raises(self, tmp_path):
        txt_file = tmp_path / 'notes.txt'
        txt_file.write_text('hello')

        with pytest.raises(SourceError, match='unsupported extension'):
            list(iter_source(txt_file))

    def test_missing_file_raises(self, tmp_path):
        missing = tmp_path / 'nope.pdf'

        with pytest.raises(SourceError, match='file does not exist'):
            list(iter_source(missing))

    @patch('qr2s.processors.dispatcher.PDFReader')
    def test_pages_filter_passed_to_reader(self, mock_cls, tmp_path):
        pdf_file = tmp_path / 'test.pdf'
        pdf_file.write_bytes(b'fake pdf')
        mock_reader = MagicMock()
        mock_reader.iter_pages.return_value = iter([])
        mock_cls.return_value = mock_reader

        list(iter_source(pdf_file, pages={1, 3}))

        mock_reader.iter_pages.assert_called_once_with(pdf_file, {1, 3})

    @patch('qr2s.processors.dispatcher.ImageReader')
    def test_pages_filter_passed_to_image_reader(self, mock_cls, tmp_path):
        img_file = tmp_path / 'photo.png'
        img_file.write_bytes(b'fake')
        mock_reader = MagicMock()
        mock_reader.iter_pages.return_value = iter([])
        mock_cls.return_value = mock_reader

        list(iter_source(img_file, pages={1}))

        mock_reader.iter_pages.assert_called_once_with(img_file, {1})

    def test_case_insensitive_extension(self, tmp_path):
        pdf_file = tmp_path / 'test.PDF'
        pdf_file.write_bytes(b'fake pdf')

        with patch('qr2s.processors.dispatcher.PDFReader') as mock_cls:
            mock_reader = MagicMock()
            mock_reader.iter_pages.return_value = iter([])
            mock_cls.return_value = mock_reader

            list(iter_source(pdf_file))

            mock_cls.assert_called_once()
