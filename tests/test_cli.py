'''Tests for the qr-decode CLI.'''

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from click.testing import CliRunner

from qr2s.cli import main, _resolve_columns, _resolve_pages
from qr2s.exceptions import AppError, PageRangeError, SourceError
from qr2s.models.result import GS1Record, QRResult


@pytest.fixture()
def runner():
    return CliRunner()


def _make_qr_result(source='test.pdf', page=1, success=True):
    '''Build a QRResult for test use.'''
    if success:
        return QRResult(
            source=source,
            page=page,
            success=True,
            raw_data='0108681301013184215BaZG4vZh1Qf',
            data_type='QRCODE',
            gs1=GS1Record(
                gtin='08681301013184',
                serial='5BaZG4vZh1Qf',
                lot=None,
                expiry=None,
                extra={},
                raw='0108681301013184215BaZG4vZh1Qf',
            ),
        )
    return QRResult(
        source=source,
        page=page,
        success=False,
        raw_data='',
        data_type='',
        gs1=None,
        error='no barcode found',
    )


class TestResolvePages:
    '''Tests for _resolve_pages().'''

    def test_page_takes_precedence(self):
        result = _resolve_pages(page=3, pages='1-5')
        assert result == {3}

    def test_pages_string(self):
        result = _resolve_pages(page=None, pages='1-3')
        assert result == {1, 2, 3}

    def test_all_returns_none(self):
        result = _resolve_pages(page=None, pages='all')
        assert result is None

    def test_both_none(self):
        result = _resolve_pages(page=None, pages=None)
        assert result is None

    def test_invalid_pages_raises(self):
        with pytest.raises(PageRangeError):
            _resolve_pages(page=None, pages='abc')


class TestResolveColumns:
    '''Tests for _resolve_columns().'''

    def test_default_columns(self):
        result = _resolve_columns(None, False, 'gs1-table')
        assert result == ['Source', 'Page', 'Status', 'GS1-ID']

    def test_show_error_adds_column(self):
        result = _resolve_columns(None, True, 'gs1-table')
        assert result == ['Source', 'Page', 'Status', 'GS1-ID', 'Error']

    def test_custom_columns(self):
        result = _resolve_columns('Page,GS1,Error', False, 'gs1-table')
        assert result == ['Page', 'GS1', 'Error']

    def test_custom_columns_override_show_error(self):
        result = _resolve_columns('Page,GS1', True, 'gs1-table')
        assert result == ['Page', 'GS1']

    def test_invalid_column_raises(self):
        with pytest.raises(AppError, match='Invalid column'):
            _resolve_columns('Page,BadCol', False, 'gs1-table')

    def test_non_gs1_table_returns_none(self):
        result = _resolve_columns(None, False, 'json')
        assert result is None

    def test_non_gs1_table_ignores_flags(self):
        result = _resolve_columns('Page,GS1', True, 'csv')
        assert result is None


class TestCLIExitCodes:
    '''Tests for CLI exit codes.'''

    @patch('qr2s.cli.iter_source')
    @patch('qr2s.cli.decode_image')
    def test_exit_0_all_success(self, mock_decode, mock_iter, runner, tmp_path):
        pdf = tmp_path / 'test.pdf'
        pdf.write_bytes(b'fake')
        img = MagicMock()
        mock_iter.return_value = iter([(1, img)])
        mock_decode.return_value = _make_qr_result(success=True)

        result = runner.invoke(main, [str(pdf), '--quiet'])

        assert result.exit_code == 0

    @patch('qr2s.cli.iter_source')
    @patch('qr2s.cli.decode_image')
    def test_exit_1_partial_failure(self, mock_decode, mock_iter, runner, tmp_path):
        pdf = tmp_path / 'test.pdf'
        pdf.write_bytes(b'fake')
        img = MagicMock()
        mock_iter.return_value = iter([(1, img), (2, img)])
        mock_decode.side_effect = [
            _make_qr_result(page=1, success=True),
            _make_qr_result(page=2, success=False),
        ]

        result = runner.invoke(main, [str(pdf), '--quiet'])

        assert result.exit_code == 1

    @patch('qr2s.cli.iter_source')
    def test_exit_2_source_error(self, mock_iter, runner, tmp_path):
        pdf = tmp_path / 'test.pdf'
        pdf.write_bytes(b'fake')
        mock_iter.side_effect = SourceError(str(pdf), 'bad file')

        result = runner.invoke(main, [str(pdf), '--quiet'])

        assert result.exit_code == 2

    def test_exit_2_missing_file(self, runner):
        result = runner.invoke(main, ['nonexistent.pdf'])

        assert result.exit_code == 2


class TestCLIOutputFormats:
    '''Tests for --output-format option.'''

    @patch('qr2s.cli.iter_source')
    @patch('qr2s.cli.decode_image')
    def test_json_output(self, mock_decode, mock_iter, runner, tmp_path):
        pdf = tmp_path / 'test.pdf'
        pdf.write_bytes(b'fake')
        img = MagicMock()
        mock_iter.return_value = iter([(1, img)])
        mock_decode.return_value = _make_qr_result()

        result = runner.invoke(main, [str(pdf), '--output-format', 'json', '--quiet'])

        data = json.loads(result.output)
        assert isinstance(data, list)
        assert data[0]['success'] is True

    @patch('qr2s.cli.iter_source')
    @patch('qr2s.cli.decode_image')
    def test_ndjson_output(self, mock_decode, mock_iter, runner, tmp_path):
        pdf = tmp_path / 'test.pdf'
        pdf.write_bytes(b'fake')
        img = MagicMock()
        mock_iter.return_value = iter([(1, img)])
        mock_decode.return_value = _make_qr_result()

        result = runner.invoke(main, [str(pdf), '--output-format', 'ndjson', '--quiet'])

        data = json.loads(result.output.strip())
        assert data['success'] is True

    @patch('qr2s.cli.iter_source')
    @patch('qr2s.cli.decode_image')
    def test_csv_output(self, mock_decode, mock_iter, runner, tmp_path):
        pdf = tmp_path / 'test.pdf'
        pdf.write_bytes(b'fake')
        img = MagicMock()
        mock_iter.return_value = iter([(1, img)])
        mock_decode.return_value = _make_qr_result()

        result = runner.invoke(main, [str(pdf), '--output-format', 'csv', '--quiet'])

        assert 'source' in result.output
        assert 'gtin' in result.output


class TestCLIOptions:
    '''Tests for CLI option handling.'''

    @patch('qr2s.cli.iter_source')
    @patch('qr2s.cli.decode_image')
    def test_page_option(self, mock_decode, mock_iter, runner, tmp_path):
        pdf = tmp_path / 'test.pdf'
        pdf.write_bytes(b'fake')
        img = MagicMock()
        mock_iter.return_value = iter([(3, img)])
        mock_decode.return_value = _make_qr_result(page=3)

        result = runner.invoke(main, [str(pdf), '--page', '3', '--quiet'])

        call_kwargs = mock_iter.call_args
        assert call_kwargs.kwargs['pages'] == {3}

    @patch('qr2s.cli.iter_source')
    @patch('qr2s.cli.decode_image')
    def test_pages_option(self, mock_decode, mock_iter, runner, tmp_path):
        pdf = tmp_path / 'test.pdf'
        pdf.write_bytes(b'fake')
        img = MagicMock()
        mock_iter.return_value = iter([(1, img)])
        mock_decode.return_value = _make_qr_result()

        result = runner.invoke(main, [str(pdf), '--pages', '1-3', '--quiet'])

        call_kwargs = mock_iter.call_args
        assert call_kwargs.kwargs['pages'] == {1, 2, 3}

    @patch('qr2s.cli.iter_source')
    @patch('qr2s.cli.decode_image')
    def test_no_gs1_option(self, mock_decode, mock_iter, runner, tmp_path):
        pdf = tmp_path / 'test.pdf'
        pdf.write_bytes(b'fake')
        img = MagicMock()
        mock_iter.return_value = iter([(1, img)])
        mock_decode.return_value = _make_qr_result()

        result = runner.invoke(main, [str(pdf), '--no-gs1', '--quiet'])

        call_kwargs = mock_decode.call_args
        assert call_kwargs.kwargs['no_gs1'] is True

    @patch('qr2s.cli.iter_source')
    @patch('qr2s.cli.decode_image')
    def test_output_file(self, mock_decode, mock_iter, runner, tmp_path):
        pdf = tmp_path / 'test.pdf'
        pdf.write_bytes(b'fake')
        out = tmp_path / 'out.json'
        img = MagicMock()
        mock_iter.return_value = iter([(1, img)])
        mock_decode.return_value = _make_qr_result()

        result = runner.invoke(main, [str(pdf), '--output-file', str(out), '--quiet'])

        assert out.exists()
        data = json.loads(out.read_text(encoding='utf-8'))
        assert isinstance(data, list)

    @patch('qr2s.cli.iter_source')
    @patch('qr2s.cli.decode_image')
    def test_multiple_files(self, mock_decode, mock_iter, runner, tmp_path):
        f1 = tmp_path / 'a.pdf'
        f2 = tmp_path / 'b.pdf'
        f1.write_bytes(b'fake')
        f2.write_bytes(b'fake')
        img = MagicMock()
        mock_iter.return_value = iter([(1, img)])
        mock_decode.return_value = _make_qr_result()

        result = runner.invoke(main, [str(f1), str(f2), '--quiet'])

        assert mock_iter.call_count == 2

    @patch('qr2s.cli.iter_source')
    @patch('qr2s.cli.decode_image')
    def test_gs1_table_output(self, mock_decode, mock_iter, runner, tmp_path):
        pdf = tmp_path / 'test.pdf'
        pdf.write_bytes(b'fake')
        img = MagicMock()
        mock_iter.return_value = iter([(1, img)])
        mock_decode.return_value = _make_qr_result()

        result = runner.invoke(main, [str(pdf), '--output-format', 'gs1-table', '--quiet'])

        assert result.exit_code == 0
        assert 'GS1-ID' in result.output
        assert '0108681301013184215BaZG4vZh1Qf' in result.output

    @patch('qr2s.cli.iter_source')
    @patch('qr2s.cli.decode_image')
    def test_gs1_table_show_error(self, mock_decode, mock_iter, runner, tmp_path):
        pdf = tmp_path / 'test.pdf'
        pdf.write_bytes(b'fake')
        img = MagicMock()
        mock_iter.return_value = iter([(1, img)])
        mock_decode.return_value = _make_qr_result(success=False)

        result = runner.invoke(
            main, [str(pdf), '--output-format', 'gs1-table', '--show-error', '--quiet'],
        )

        assert result.exit_code == 1
        assert 'Error' in result.output
        assert 'no barcode found' in result.output

    @patch('qr2s.cli.iter_source')
    @patch('qr2s.cli.decode_image')
    def test_gs1_table_custom_columns(self, mock_decode, mock_iter, runner, tmp_path):
        pdf = tmp_path / 'test.pdf'
        pdf.write_bytes(b'fake')
        img = MagicMock()
        mock_iter.return_value = iter([(1, img)])
        mock_decode.return_value = _make_qr_result()

        result = runner.invoke(
            main, [str(pdf), '--output-format', 'gs1-table', '--columns', 'Page,GS1', '--quiet'],
        )

        assert result.exit_code == 0
        assert 'Page' in result.output
        assert 'GS1' in result.output

    def test_gs1_table_invalid_column(self, runner, tmp_path):
        pdf = tmp_path / 'test.pdf'
        pdf.write_bytes(b'fake')

        result = runner.invoke(
            main, [str(pdf), '--output-format', 'gs1-table', '--columns', 'Page,BadCol', '--quiet'],
        )

        assert result.exit_code == 2


class TestOutputDir:
    '''Tests for --output-dir option.'''

    @patch('qr2s.cli.iter_source')
    @patch('qr2s.cli.decode_image')
    def test_output_dir_creates_files(self, mock_decode, mock_iter, runner, tmp_path):
        f1 = tmp_path / 'a.pdf'
        f2 = tmp_path / 'b.pdf'
        f1.write_bytes(b'fake')
        f2.write_bytes(b'fake')
        out_dir = tmp_path / 'outputs'
        img = MagicMock()
        mock_iter.side_effect = [iter([(1, img)]), iter([(1, img)])]
        mock_decode.side_effect = [
            _make_qr_result(source='a.pdf'),
            _make_qr_result(source='b.pdf'),
        ]

        result = runner.invoke(
            main, [str(f1), str(f2), '--output-dir', str(out_dir), '--quiet'],
        )

        assert result.exit_code == 0
        assert (out_dir / 'a.json').exists()
        assert (out_dir / 'b.json').exists()

    @patch('qr2s.cli.iter_source')
    @patch('qr2s.cli.decode_image')
    def test_output_dir_filename_matches_source(self, mock_decode, mock_iter, runner, tmp_path):
        pdf = tmp_path / 'M55 50ml.pdf'
        pdf.write_bytes(b'fake')
        out_dir = tmp_path / 'outputs'
        img = MagicMock()
        mock_iter.return_value = iter([(1, img)])
        mock_decode.return_value = _make_qr_result(source='M55 50ml.pdf')

        runner.invoke(
            main, [str(pdf), '--output-dir', str(out_dir), '--quiet'],
        )

        assert (out_dir / 'M55 50ml.json').exists()

    @patch('qr2s.cli.iter_source')
    @patch('qr2s.cli.decode_image')
    def test_output_dir_created_if_missing(self, mock_decode, mock_iter, runner, tmp_path):
        pdf = tmp_path / 'test.pdf'
        pdf.write_bytes(b'fake')
        out_dir = tmp_path / 'new' / 'subdir'
        img = MagicMock()
        mock_iter.return_value = iter([(1, img)])
        mock_decode.return_value = _make_qr_result()

        result = runner.invoke(
            main, [str(pdf), '--output-dir', str(out_dir), '--quiet'],
        )

        assert result.exit_code == 0
        assert out_dir.is_dir()

    def test_output_dir_mutual_exclusive_with_output_file(self, runner, tmp_path):
        pdf = tmp_path / 'test.pdf'
        pdf.write_bytes(b'fake')
        out_file = tmp_path / 'out.json'
        out_dir = tmp_path / 'outputs'

        result = runner.invoke(
            main, [str(pdf), '--output-file', str(out_file), '--output-dir', str(out_dir), '--quiet'],
        )

        assert result.exit_code == 2

    @patch('qr2s.cli.iter_source')
    @patch('qr2s.cli.decode_image')
    def test_output_dir_gs1_csv_two_columns(self, mock_decode, mock_iter, runner, tmp_path):
        pdf = tmp_path / 'test.pdf'
        pdf.write_bytes(b'fake')
        out_dir = tmp_path / 'outputs'
        img = MagicMock()
        mock_iter.return_value = iter([(1, img)])
        mock_decode.return_value = _make_qr_result()

        result = runner.invoke(
            main,
            [str(pdf), '--output-format', 'gs1-csv', '--columns', 'Page,GS1-ID',
             '--output-dir', str(out_dir), '--quiet'],
        )

        assert result.exit_code == 0
        csv_file = out_dir / 'test.csv'
        assert csv_file.exists()
        content = csv_file.read_text(encoding='utf-8')
        assert content.startswith('Page,GS1-ID')
