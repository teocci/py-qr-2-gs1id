'''Tests for output formatters.'''

import json

import pytest

import csv as csv_module

from qr2s.formatters import (
    format_csv,
    format_gs1,
    format_gs1_csv,
    format_gs1_table,
    format_json,
    format_ndjson,
    format_results,
    format_table,
)


class TestFormatJson:
    '''Tests for format_json().'''

    def test_empty_list(self):
        result = format_json([])
        assert json.loads(result) == []

    def test_single_result(self, sample_qr_result):
        result = format_json([sample_qr_result])
        data = json.loads(result)
        assert len(data) == 1
        assert data[0]['source'] == 'M55 50ml.pdf'
        assert data[0]['page'] == 1
        assert data[0]['success'] is True
        assert data[0]['gs1']['gtin'] == '08681301013184'

    def test_failed_result(self, failed_qr_result):
        result = format_json([failed_qr_result])
        data = json.loads(result)
        assert data[0]['success'] is False
        assert data[0]['gs1'] is None
        assert data[0]['error'] == 'no barcode found'

    def test_mixed_results(self, mixed_results):
        result = format_json(mixed_results)
        data = json.loads(result)
        assert len(data) == 2
        assert data[0]['success'] is True
        assert data[1]['success'] is False

    def test_pretty_printed(self, sample_qr_result):
        result = format_json([sample_qr_result])
        assert '\n' in result
        assert '  ' in result


class TestFormatNdjson:
    '''Tests for format_ndjson().'''

    def test_empty_list(self):
        result = format_ndjson([])
        assert result == ''

    def test_single_result(self, sample_qr_result):
        result = format_ndjson([sample_qr_result])
        lines = result.strip().split('\n')
        assert len(lines) == 1
        data = json.loads(lines[0])
        assert data['source'] == 'M55 50ml.pdf'

    def test_mixed_results(self, mixed_results):
        result = format_ndjson(mixed_results)
        lines = result.strip().split('\n')
        assert len(lines) == 2
        assert json.loads(lines[0])['success'] is True
        assert json.loads(lines[1])['success'] is False

    def test_each_line_is_valid_json(self, mixed_results):
        result = format_ndjson(mixed_results)
        for line in result.strip().split('\n'):
            json.loads(line)


class TestFormatCsv:
    '''Tests for format_csv().'''

    def test_empty_list(self):
        result = format_csv([])
        lines = result.strip().split('\n')
        assert len(lines) == 1
        assert 'source' in lines[0]

    def test_header_row(self, sample_qr_result):
        result = format_csv([sample_qr_result])
        header = result.split('\n')[0]
        assert 'source' in header
        assert 'gtin' in header
        assert 'serial' in header

    def test_single_result(self, sample_qr_result):
        result = format_csv([sample_qr_result])
        lines = result.strip().split('\n')
        assert len(lines) == 2
        assert 'M55 50ml.pdf' in lines[1]
        assert '08681301013184' in lines[1]

    def test_mixed_results(self, mixed_results):
        result = format_csv(mixed_results)
        lines = result.strip().split('\n')
        assert len(lines) == 3


class TestFormatTable:
    '''Tests for format_table().'''

    def test_empty_list(self):
        result = format_table([])
        assert 'Source' in result
        assert 'Page' in result

    def test_single_result(self, sample_qr_result):
        result = format_table([sample_qr_result])
        assert 'M55 50ml.pdf' in result
        assert '08681301013184' in result

    def test_success_shows_ok(self, sample_qr_result):
        result = format_table([sample_qr_result])
        assert 'OK' in result

    def test_failure_shows_fail(self, failed_qr_result):
        result = format_table([failed_qr_result])
        assert 'FAIL' in result


class TestFormatGs1:
    '''Tests for format_gs1().'''

    def test_empty_list(self):
        result = format_gs1([])
        assert result == ''

    def test_single_result(self, sample_qr_result):
        result = format_gs1([sample_qr_result])
        assert result == '0108681301013184215BaZG4vZh1Qf'

    def test_failed_result_omitted(self, failed_qr_result):
        result = format_gs1([failed_qr_result])
        assert result == ''

    def test_mixed_results(self, mixed_results):
        result = format_gs1(mixed_results)
        lines = result.strip().split('\n')
        assert len(lines) == 1
        assert lines[0] == '0108681301013184215BaZG4vZh1Qf'


class TestFormatGs1Table:
    '''Tests for format_gs1_table().'''

    def test_empty_list(self):
        result = format_gs1_table([])
        assert 'Source' in result
        assert 'Page' in result
        assert 'GS1-ID' in result

    def test_single_result_default_gs1_id(self, sample_qr_result):
        result = format_gs1_table([sample_qr_result])
        assert 'M55 50ml.pdf' in result
        assert 'OK' in result
        assert '0108681301013184215BaZG4vZh1Qf' in result

    def test_full_gs1_column(self, sample_qr_result):
        cols = ['Source', 'Page', 'Status', 'GS1']
        result = format_gs1_table([sample_qr_result], columns=cols)
        assert 'GS1' in result
        # raw field is the same as compact for this fixture
        assert '0108681301013184215BaZG4vZh1Qf' in result

    def test_failed_result_empty_gs1(self, failed_qr_result):
        result = format_gs1_table([failed_qr_result])
        assert 'FAIL' in result
        assert 'Error' not in result.split('\n')[0]

    def test_with_error_column(self, failed_qr_result):
        cols = ['Source', 'Page', 'Status', 'GS1-ID', 'Error']
        result = format_gs1_table([failed_qr_result], columns=cols)
        assert 'Error' in result
        assert 'no barcode found' in result

    def test_custom_columns(self, sample_qr_result):
        cols = ['Page', 'GS1-ID']
        result = format_gs1_table([sample_qr_result], columns=cols)
        assert 'Page' in result
        assert 'GS1-ID' in result
        header_line = result.split('\n')[0]
        assert 'Source' not in header_line
        assert 'Status' not in header_line

    def test_mixed_results(self, mixed_results):
        result = format_gs1_table(mixed_results)
        assert 'OK' in result
        assert 'FAIL' in result
        assert '0108681301013184215BaZG4vZh1Qf' in result

    def test_gtin_column(self, sample_qr_result):
        cols = ['Source', 'GTIN', 'Serial']
        result = format_gs1_table([sample_qr_result], columns=cols)
        assert '08681301013184' in result
        assert '5BaZG4vZh1Qf' in result


class TestFormatResults:
    '''Tests for format_results() dispatch.'''

    def test_json_dispatch(self, sample_qr_result):
        result = format_results([sample_qr_result], 'json')
        assert json.loads(result)

    def test_ndjson_dispatch(self, sample_qr_result):
        result = format_results([sample_qr_result], 'ndjson')
        assert json.loads(result.strip())

    def test_csv_dispatch(self, sample_qr_result):
        result = format_results([sample_qr_result], 'csv')
        assert 'source' in result

    def test_table_dispatch(self, sample_qr_result):
        result = format_results([sample_qr_result], 'table')
        assert 'Source' in result

    def test_gs1_dispatch(self, sample_qr_result):
        result = format_results([sample_qr_result], 'gs1')
        assert '0108681301013184' in result

    def test_gs1_table_dispatch(self, sample_qr_result):
        result = format_results([sample_qr_result], 'gs1-table')
        assert 'Source' in result
        assert 'GS1-ID' in result
        assert '0108681301013184215BaZG4vZh1Qf' in result

    def test_gs1_table_dispatch_with_columns(self, sample_qr_result):
        result = format_results(
            [sample_qr_result], 'gs1-table', columns=['Page', 'GS1'],
        )
        assert 'Page' in result
        assert 'GS1' in result

    def test_gs1_csv_dispatch(self, sample_qr_result):
        result = format_results([sample_qr_result], 'gs1-csv')
        assert 'Source' in result
        assert 'GS1-ID' in result
        assert '0108681301013184215BaZG4vZh1Qf' in result

    def test_gs1_csv_dispatch_with_columns(self, sample_qr_result):
        result = format_results(
            [sample_qr_result], 'gs1-csv', columns=['Page', 'GS1-ID'],
        )
        assert 'Page' in result
        assert 'GS1-ID' in result

    def test_unknown_format_raises(self, sample_qr_result):
        with pytest.raises(KeyError):
            format_results([sample_qr_result], 'xml')


class TestFormatGs1Csv:
    '''Tests for format_gs1_csv().'''

    def test_empty_list(self):
        result = format_gs1_csv([])
        lines = result.split('\n')
        assert lines[0] == 'Source,Page,Status,GS1-ID'
        assert len(lines) == 1

    def test_default_columns(self, sample_qr_result):
        result = format_gs1_csv([sample_qr_result])
        rows = list(csv_module.reader(result.splitlines()))
        assert rows[0] == ['Source', 'Page', 'Status', 'GS1-ID']
        assert len(rows) == 2

    def test_custom_columns_page_gs1id(self, sample_qr_result):
        result = format_gs1_csv([sample_qr_result], columns=['Page', 'GS1-ID'])
        rows = list(csv_module.reader(result.splitlines()))
        assert rows[0] == ['Page', 'GS1-ID']
        assert rows[1][0] == '1'
        assert rows[1][1] == '0108681301013184215BaZG4vZh1Qf'

    def test_failed_result_empty_gs1(self, failed_qr_result):
        result = format_gs1_csv([failed_qr_result])
        rows = list(csv_module.reader(result.splitlines()))
        assert rows[1][3] == ''  # GS1-ID empty for failures

    def test_with_error_column(self, failed_qr_result):
        cols = ['Source', 'Page', 'Status', 'GS1-ID', 'Error']
        result = format_gs1_csv([failed_qr_result], columns=cols)
        rows = list(csv_module.reader(result.splitlines()))
        assert rows[0][-1] == 'Error'
        assert rows[1][-1] == 'no barcode found'

    def test_mixed_results(self, mixed_results):
        result = format_gs1_csv(mixed_results)
        rows = list(csv_module.reader(result.splitlines()))
        assert len(rows) == 3  # header + 2 data rows
        statuses = [r[2] for r in rows[1:]]
        assert 'OK' in statuses
        assert 'FAIL' in statuses

    def test_output_is_parseable_csv(self, mixed_results):
        result = format_gs1_csv(mixed_results)
        rows = list(csv_module.reader(result.splitlines()))
        assert all(len(row) == 4 for row in rows)  # default 4 columns

    def test_no_trailing_newline(self, sample_qr_result):
        result = format_gs1_csv([sample_qr_result])
        assert not result.endswith('\n')
        assert not result.endswith('\r')
