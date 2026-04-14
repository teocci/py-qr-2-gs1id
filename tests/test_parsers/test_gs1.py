'''Tests for the GS1 Application Identifier parser.'''

import pytest

from qr2s.parsers.gs1 import GS1Parser, _normalize_fnc1, _parse_ais


@pytest.fixture
def parser() -> GS1Parser:
    return GS1Parser()


class TestNormalizeFnc1:
    '''Tests for FNC1 character normalisation.'''

    def test_replaces_angle_bracket(self):
        assert _normalize_fnc1('abc<def') == 'abc\x1ddef'

    def test_replaces_gs_char_unchanged(self):
        assert _normalize_fnc1('abc\x1ddef') == 'abc\x1ddef'

    def test_no_fnc1_chars(self):
        assert _normalize_fnc1('abcdef') == 'abcdef'

    def test_multiple_brackets(self):
        result = _normalize_fnc1('a<b<c')
        assert result == 'a\x1db\x1dc'

    def test_bracket_preserved_when_real_gs_present(self):
        # DataMatrix payloads use real 0x1d; '<' is a literal character
        result = _normalize_fnc1('0108681301013184215<pRIlYfjt3wm\x1d91EE11')
        assert '<' in result

    def test_bracket_replaced_when_no_real_gs(self):
        # Text-representation QR strings use '<' as FNC1 substitute
        result = _normalize_fnc1('0108681301013184215BaZG4vZh1Qf<')
        assert '<' not in result
        assert '\x1d' in result


class TestParseAis:
    '''Tests for the low-level AI extraction function.'''

    def test_single_fixed_ai(self):
        fields = _parse_ais('0108681301013184')
        assert fields == {'01': '08681301013184'}

    def test_two_ais_gtin_serial(self):
        fields = _parse_ais('0108681301013184215BaZG4vZh1Qf')
        assert fields == {'01': '08681301013184', '21': '5BaZG4vZh1Qf'}

    def test_variable_ai_with_gs_separator(self):
        fields = _parse_ais('0108681301013184215BaZG4\x1d10LOT123')
        assert fields['21'] == '5BaZG4'
        assert fields['10'] == 'LOT123'

    def test_unknown_ai_stops_parse(self):
        # '99' is not in GS1_AI_MAP
        fields = _parse_ais('99UNKNOWNDATA')
        assert fields == {}

    def test_empty_string(self):
        assert _parse_ais('') == {}


class TestGS1Parser:
    '''Tests for the GS1Parser.parse() method.'''

    def test_sample_qr_string(self, parser):
        '''Test with actual sample from the M55 50ml PDF.'''
        record = parser.parse('0108681301013184215BaZG4vZh1Qf<')
        assert record is not None
        assert record.gtin == '08681301013184'
        assert record.serial == '5BaZG4vZh1Qf'
        assert record.lot is None
        assert record.expiry is None
        assert record.extra == {}
        assert record.raw == '0108681301013184215BaZG4vZh1Qf<'

    @pytest.mark.parametrize('raw,expected_serial', [
        ('0108681301013184215BaZG4vZh1Qf<', '5BaZG4vZh1Qf'),
        ('0108681301013184215CNMRf%\'WmV%L', "5CNMRf%'WmV%L"),
        ('0108681301013184215d!CjA*Qd"MK2', '5d!CjA*Qd"MK2'),
        ('0108681301013184215epX>D,wQHokt', '5epX>D,wQHokt'),
    ])
    def test_various_sample_serials(self, parser, raw, expected_serial):
        '''Test with multiple sample strings from the dataset.'''
        record = parser.parse(raw)
        assert record is not None
        assert record.gtin == '08681301013184'
        assert record.serial == expected_serial

    def test_gtin_serial_lot(self, parser):
        raw = '010868130101318421SERIAL1\x1d10BATCH42'
        record = parser.parse(raw)
        assert record is not None
        assert record.gtin == '08681301013184'
        assert record.serial == 'SERIAL1'
        assert record.lot == 'BATCH42'

    def test_gtin_expiry(self, parser):
        raw = '010868130101318417260630'
        record = parser.parse(raw)
        assert record is not None
        assert record.gtin == '08681301013184'
        assert record.expiry == '260630'

    def test_all_fields(self, parser):
        raw = '01086813010131841726063010LOT99\x1d21SER001'
        record = parser.parse(raw)
        assert record is not None
        assert record.gtin == '08681301013184'
        assert record.expiry == '260630'
        assert record.lot == 'LOT99'
        assert record.serial == 'SER001'

    def test_empty_string_returns_none(self, parser):
        assert parser.parse('') is None

    def test_non_gs1_string_returns_none(self, parser):
        assert parser.parse('https://example.com') is None

    def test_raw_preserved(self, parser):
        raw = '0108681301013184215ABC'
        record = parser.parse(raw)
        assert record is not None
        assert record.raw == raw

    def test_as_dict_output(self, parser):
        record = parser.parse('0108681301013184215XYZ')
        assert record is not None
        d = record.as_dict()
        assert d['gtin'] == '08681301013184'
        assert d['serial'] == '5XYZ'
        assert d['lot'] is None
        assert d['expiry'] is None
        assert d['extra'] == {}
        assert d['raw'] == '0108681301013184215XYZ'


class TestQRResultSerialization:
    '''Tests for QRResult.as_dict() and flat_dict().'''

    def test_as_dict_with_gs1(self, parser):
        from qr2s.models.result import QRResult

        gs1 = parser.parse('0108681301013184215ABC')
        result = QRResult(
            source='test.pdf',
            page=1,
            success=True,
            raw_data='0108681301013184215ABC',
            data_type='QRCODE',
            gs1=gs1,
        )
        d = result.as_dict()
        assert d['source'] == 'test.pdf'
        assert d['page'] == 1
        assert d['success'] is True
        assert d['gs1']['gtin'] == '08681301013184'
        assert d['error'] is None

    def test_as_dict_without_gs1(self):
        from qr2s.models.result import QRResult

        result = QRResult(
            source='test.png',
            page=1,
            success=False,
            raw_data='',
            data_type='',
            gs1=None,
            error='No QR code detected',
        )
        d = result.as_dict()
        assert d['gs1'] is None
        assert d['error'] == 'No QR code detected'

    def test_flat_dict_for_csv(self, parser):
        from qr2s.models.result import QRResult

        gs1 = parser.parse('0108681301013184215SER1')
        result = QRResult(
            source='test.pdf',
            page=3,
            success=True,
            raw_data='0108681301013184215SER1',
            data_type='QRCODE',
            gs1=gs1,
        )
        flat = result.flat_dict()
        assert flat['gtin'] == '08681301013184'
        assert flat['serial'] == '5SER1'
        assert flat['lot'] is None
        assert flat['page'] == 3
