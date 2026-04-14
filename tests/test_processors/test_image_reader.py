'''Tests for ImageReader.'''

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from PIL import Image

from qr2s.exceptions import ImageError
from qr2s.processors.image_reader import ImageReader


@pytest.fixture()
def reader():
    return ImageReader()


class TestImageReaderIterPages:
    '''Tests for ImageReader.iter_pages().'''

    @patch('qr2s.processors.image_reader.Image')
    def test_yields_single_page(self, mock_pil, reader):
        img = MagicMock(spec=Image.Image)
        img.convert.return_value = img
        img.width = 100
        img.height = 100
        mock_pil.open.return_value = img

        results = list(reader.iter_pages(Path('photo.png')))

        assert len(results) == 1
        assert results[0][0] == 1
        assert results[0][1] is img

    @patch('qr2s.processors.image_reader.Image')
    def test_converts_to_rgb(self, mock_pil, reader):
        img = MagicMock(spec=Image.Image)
        rgb_img = MagicMock(spec=Image.Image)
        rgb_img.width = 100
        rgb_img.height = 100
        img.convert.return_value = rgb_img
        mock_pil.open.return_value = img

        results = list(reader.iter_pages(Path('photo.png')))

        img.convert.assert_called_once_with('RGB')
        assert results[0][1] is rgb_img

    @patch('qr2s.processors.image_reader.Image')
    def test_page_filter_includes_page_1(self, mock_pil, reader):
        img = MagicMock(spec=Image.Image)
        img.convert.return_value = img
        img.width = 100
        img.height = 100
        mock_pil.open.return_value = img

        results = list(reader.iter_pages(Path('photo.png'), pages={1, 2, 3}))

        assert len(results) == 1

    def test_page_filter_excludes_page_1(self, reader):
        results = list(reader.iter_pages(Path('photo.png'), pages={2, 3}))

        assert results == []

    @patch('qr2s.processors.image_reader.Image')
    def test_none_pages_yields(self, mock_pil, reader):
        img = MagicMock(spec=Image.Image)
        img.convert.return_value = img
        img.width = 100
        img.height = 100
        mock_pil.open.return_value = img

        results = list(reader.iter_pages(Path('photo.png'), pages=None))

        assert len(results) == 1

    @patch('qr2s.processors.image_reader.Image')
    def test_open_failure_raises_image_error(self, mock_pil, reader):
        mock_pil.open.side_effect = FileNotFoundError('not found')

        with pytest.raises(ImageError, match='cannot open image'):
            list(reader.iter_pages(Path('missing.png')))

    @patch('qr2s.processors.image_reader.Image')
    def test_convert_failure_raises_image_error(self, mock_pil, reader):
        img = MagicMock(spec=Image.Image)
        img.convert.side_effect = OSError('bad format')
        mock_pil.open.return_value = img

        with pytest.raises(ImageError, match='cannot open image'):
            list(reader.iter_pages(Path('bad.bmp')))
