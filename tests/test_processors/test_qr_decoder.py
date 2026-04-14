'''Tests for decode_image().'''

from unittest.mock import MagicMock, patch

import pytest
from PIL import Image

from qr2s.models.result import QRResult
from qr2s.processors.qr_decoder import DATAMATRIX_TYPE, _decode_bytes, decode_image


class TestDecodeBytes:
    '''Tests for _decode_bytes() encoding fallback.'''

    def test_utf8_string(self):
        assert _decode_bytes(b'hello') == 'hello'

    def test_latin1_fallback(self):
        # \xe9 is 'é' in latin-1 but invalid standalone UTF-8
        result = _decode_bytes(b'\xe9')
        assert result == 'é'

    def test_empty_bytes(self):
        assert _decode_bytes(b'') == ''


class TestDecodeImageQR:
    '''Tests for decode_image() with pyzbar (QR codes).'''

    @patch('qr2s.processors.qr_decoder.dmtx_decode')
    @patch('qr2s.processors.qr_decoder.pyzbar')
    def test_success_with_gs1(self, mock_pyzbar, mock_dmtx):
        symbol = MagicMock()
        symbol.data = b'0108681301013184215BaZG4vZh1Qf'
        symbol.type = 'QRCODE'
        mock_pyzbar.decode.return_value = [symbol]

        img = MagicMock(spec=Image.Image)
        result = decode_image('test.pdf', 1, img)

        assert isinstance(result, QRResult)
        assert result.success is True
        assert result.source == 'test.pdf'
        assert result.page == 1
        assert result.data_type == 'QRCODE'
        assert result.raw_data == '0108681301013184215BaZG4vZh1Qf'
        assert result.gs1 is not None
        assert result.gs1.gtin == '08681301013184'
        assert result.error is None
        mock_dmtx.assert_not_called()

    @patch('qr2s.processors.qr_decoder.dmtx_decode')
    @patch('qr2s.processors.qr_decoder.pyzbar')
    def test_success_no_gs1_flag(self, mock_pyzbar, mock_dmtx):
        symbol = MagicMock()
        symbol.data = b'0108681301013184'
        symbol.type = 'QRCODE'
        mock_pyzbar.decode.return_value = [symbol]

        img = MagicMock(spec=Image.Image)
        result = decode_image('test.pdf', 1, img, no_gs1=True)

        assert result.success is True
        assert result.gs1 is None

    @patch('qr2s.processors.qr_decoder.dmtx_decode')
    @patch('qr2s.processors.qr_decoder.pyzbar')
    def test_multiple_symbols_uses_first(self, mock_pyzbar, mock_dmtx):
        sym1 = MagicMock()
        sym1.data = b'first'
        sym1.type = 'QRCODE'
        sym2 = MagicMock()
        sym2.data = b'second'
        sym2.type = 'QRCODE'
        mock_pyzbar.decode.return_value = [sym1, sym2]

        img = MagicMock(spec=Image.Image)
        result = decode_image('test.pdf', 1, img)

        assert result.raw_data == 'first'

    @patch('qr2s.processors.qr_decoder.dmtx_decode')
    @patch('qr2s.processors.qr_decoder.pyzbar')
    def test_non_gs1_string(self, mock_pyzbar, mock_dmtx):
        symbol = MagicMock()
        symbol.data = b'https://example.com'
        symbol.type = 'QRCODE'
        mock_pyzbar.decode.return_value = [symbol]

        img = MagicMock(spec=Image.Image)
        result = decode_image('test.png', 1, img)

        assert result.success is True
        assert result.raw_data == 'https://example.com'
        assert result.gs1 is None

    @patch('qr2s.processors.qr_decoder.dmtx_decode')
    @patch('qr2s.processors.qr_decoder.pyzbar')
    def test_source_and_page_passthrough(self, mock_pyzbar, mock_dmtx):
        symbol = MagicMock()
        symbol.data = b'data'
        symbol.type = 'QRCODE'
        mock_pyzbar.decode.return_value = [symbol]

        img = MagicMock(spec=Image.Image)
        result = decode_image('my file.pdf', 42, img)

        assert result.source == 'my file.pdf'
        assert result.page == 42


class TestDecodeImageDataMatrix:
    '''Tests for decode_image() fallback to pylibdmtx.'''

    @patch('qr2s.processors.qr_decoder.dmtx_decode')
    @patch('qr2s.processors.qr_decoder.pyzbar')
    def test_dmtx_fallback_on_pyzbar_empty(self, mock_pyzbar, mock_dmtx):
        mock_pyzbar.decode.return_value = []
        dmtx_result = MagicMock()
        dmtx_result.data = b'0108681301013184215BaZG4vZh1Qf'
        mock_dmtx.return_value = [dmtx_result]

        img = MagicMock(spec=Image.Image)
        result = decode_image('test.pdf', 1, img)

        assert result.success is True
        assert result.data_type == DATAMATRIX_TYPE
        assert result.gs1 is not None
        assert result.gs1.gtin == '08681301013184'

    @patch('qr2s.processors.qr_decoder.dmtx_decode')
    @patch('qr2s.processors.qr_decoder.pyzbar')
    def test_dmtx_fallback_on_pyzbar_exception(self, mock_pyzbar, mock_dmtx):
        mock_pyzbar.decode.side_effect = RuntimeError('zbar crash')
        dmtx_result = MagicMock()
        dmtx_result.data = b'0108681301013184'
        mock_dmtx.return_value = [dmtx_result]

        img = MagicMock(spec=Image.Image)
        result = decode_image('test.pdf', 1, img)

        assert result.success is True
        assert result.data_type == DATAMATRIX_TYPE

    @patch('qr2s.processors.qr_decoder.dmtx_decode')
    @patch('qr2s.processors.qr_decoder.pyzbar')
    def test_both_fail_returns_failure(self, mock_pyzbar, mock_dmtx):
        mock_pyzbar.decode.return_value = []
        mock_dmtx.return_value = []

        img = MagicMock(spec=Image.Image)
        result = decode_image('test.pdf', 1, img)

        assert result.success is False
        assert result.error == 'no barcode found'

    @patch('qr2s.processors.qr_decoder.dmtx_decode')
    @patch('qr2s.processors.qr_decoder.pyzbar')
    def test_both_exceptions_returns_failure(self, mock_pyzbar, mock_dmtx):
        mock_pyzbar.decode.side_effect = RuntimeError('zbar crash')
        mock_dmtx.side_effect = RuntimeError('dmtx crash')

        img = MagicMock(spec=Image.Image)
        result = decode_image('test.pdf', 1, img)

        assert result.success is False
        assert result.error == 'no barcode found'

    @patch('qr2s.processors.qr_decoder.dmtx_decode')
    @patch('qr2s.processors.qr_decoder.pyzbar')
    def test_dmtx_multiple_symbols_uses_first(self, mock_pyzbar, mock_dmtx):
        mock_pyzbar.decode.return_value = []
        r1 = MagicMock()
        r1.data = b'first-dm'
        r2 = MagicMock()
        r2.data = b'second-dm'
        mock_dmtx.return_value = [r1, r2]

        img = MagicMock(spec=Image.Image)
        result = decode_image('test.pdf', 1, img)

        assert result.raw_data == 'first-dm'

    @patch('qr2s.processors.qr_decoder.dmtx_decode')
    @patch('qr2s.processors.qr_decoder.pyzbar')
    def test_dmtx_with_no_gs1_flag(self, mock_pyzbar, mock_dmtx):
        mock_pyzbar.decode.return_value = []
        dmtx_result = MagicMock()
        dmtx_result.data = b'0108681301013184'
        mock_dmtx.return_value = [dmtx_result]

        img = MagicMock(spec=Image.Image)
        result = decode_image('test.pdf', 1, img, no_gs1=True)

        assert result.success is True
        assert result.gs1 is None
