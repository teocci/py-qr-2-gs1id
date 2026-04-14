'''Command-line interface for qr2s.

Entry point for the ``qr-decode`` command. Orchestrates file reading,
QR decoding, GS1 parsing, and output formatting.

Exit codes:
    0: All pages decoded successfully.
    1: One or more pages failed to decode.
    2: Fatal error (bad file, bad arguments, unrecoverable).
'''

import logging
import sys
from pathlib import Path

import click

from qr2s.config import AppConfig
from qr2s.constants import (
    FORMAT_EXTENSIONS,
    GS1_TABLE_DEFAULT_COLUMNS,
    GS1_TABLE_VALID_COLUMNS,
    VALID_OUTPUT_FORMATS,
)
from qr2s.exceptions import AppError
from qr2s.formatters import format_results
from qr2s.models.result import QRResult
from qr2s.page_range import parse_pages
from qr2s.processors.dispatcher import iter_source
from qr2s.processors.qr_decoder import decode_image

logger = logging.getLogger(__name__)

__all__ = ['main']

EXIT_SUCCESS = 0
EXIT_PARTIAL = 1
EXIT_FATAL = 2


def _configure_logging(config: AppConfig) -> None:
    '''Set up root logger based on config.

    Args:
        config: Application configuration.
    '''
    level = config.effective_log_level()
    logging.basicConfig(
        level=level,
        format='%(levelname)s: %(message)s',
        stream=sys.stderr,
        force=True,
    )


def _resolve_pages(page: int | None, pages: str | None) -> set[int] | None:
    '''Resolve --page and --pages into a page filter set.

    --page takes precedence over --pages.

    Args:
        page: Single page number from --page, or None.
        pages: Page range string from --pages, or None.

    Returns:
        Set of 1-based page numbers, or None for all pages.
    '''
    if page is not None:
        return {page}
    if pages is not None:
        return parse_pages(pages)
    return None


def _resolve_columns(
    columns_str: str | None,
    show_error: bool,
    output_format: str,
) -> list[str] | None:
    '''Resolve --columns and --show-error into a column list.

    Args:
        columns_str: Comma-separated column names from --columns, or None.
        show_error: Whether --show-error flag was set.
        output_format: The selected output format.

    Returns:
        List of column names for gs1-table, or None for other formats.

    Raises:
        AppError: If an invalid column name is provided.
    '''
    if output_format not in ('gs1-table', 'gs1-csv'):
        if columns_str is not None:
            logger.warning('--columns is only used with --output-format gs1-table or gs1-csv')
        if show_error:
            logger.warning('--show-error is only used with --output-format gs1-table or gs1-csv')
        return None

    if columns_str is not None:
        cols = [c.strip() for c in columns_str.split(',')]
        invalid = [c for c in cols if c not in GS1_TABLE_VALID_COLUMNS]
        if invalid:
            valid_list = ', '.join(sorted(GS1_TABLE_VALID_COLUMNS))
            raise AppError(f'Invalid column(s): {", ".join(invalid)}. Valid: {valid_list}')
        return cols

    if show_error:
        return GS1_TABLE_DEFAULT_COLUMNS + ['Error']

    return GS1_TABLE_DEFAULT_COLUMNS


def _process_file(
    file_path: Path,
    config: AppConfig,
) -> list[QRResult]:
    '''Process a single input file and return results.

    Args:
        file_path: Path to the input file.
        config: Application configuration.

    Returns:
        List of QRResult objects (one per page).
    '''
    results: list[QRResult] = []
    source = file_path.name

    for page_num, image in iter_source(file_path, dpi=config.dpi, pages=config.pages):
        result = decode_image(source, page_num, image, no_gs1=config.no_gs1)
        results.append(result)
        if result.success:
            logger.info('Decoded %s page %d', source, page_num)
        else:
            logger.warning('Failed %s page %d: %s', source, page_num, result.error)

    return results


def _write_output(text: str, output_file: str | None) -> None:
    '''Write formatted output to stdout or a file.

    Args:
        text: Formatted output string.
        output_file: Path to write to, or None for stdout.
    '''
    if output_file:
        Path(output_file).write_text(text + '\n', encoding='utf-8')
        logger.info('Output written to %s', output_file)
    else:
        click.echo(text)


def _write_output_dir(
    all_results: list[QRResult],
    output_dir: str,
    fmt: str,
    columns: list[str] | None,
) -> None:
    '''Write one formatted output file per source into a directory.

    Args:
        all_results: All decoded results across all source files.
        output_dir: Path to the output directory (created if absent).
        fmt: Output format name.
        columns: Optional column list for gs1-table / gs1-csv formats.
    '''
    ext = FORMAT_EXTENSIONS[fmt]
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    sources = dict.fromkeys(r.source for r in all_results)  # preserves insertion order
    for source in sources:
        group = [r for r in all_results if r.source == source]
        text = format_results(group, fmt, columns=columns)
        dest = out_path / (Path(source).stem + ext)
        dest.write_text(text + '\n', encoding='utf-8')
        logger.info('Wrote %s (%d records)', dest, len(group))


@click.command()
@click.argument('files', nargs=-1, required=True, type=click.Path(exists=True))
@click.option('--page', type=int, default=None, help='Single page number (overrides --pages).')
@click.option('--pages', type=str, default=None, help='Page range: "1-10", "1,3,5", "all".')
@click.option(
    '--output-format', 'output_format',
    type=click.Choice(sorted(VALID_OUTPUT_FORMATS), case_sensitive=False),
    default=None,
    help='Output format.',
)
@click.option('--output-file', type=click.Path(), default=None, help='Write output to file.')
@click.option(
    '--output-dir', 'output_dir',
    type=click.Path(file_okay=False),
    default=None,
    help='Write one output file per source into this directory.',
)
@click.option('--quiet', is_flag=True, default=False, help='Suppress all stderr output.')
@click.option('--verbose', is_flag=True, default=False, help='Enable debug logging to stderr.')
@click.option('--no-gs1', is_flag=True, default=False, help='Skip GS1 parsing.')
@click.option('--show-error', is_flag=True, default=False,
              help='Add Error column to gs1-table output.')
@click.option('--columns', 'columns_str', type=str, default=None,
              help='Comma-separated columns for gs1-table (e.g. "Source,Page,Status,GS1,Error").')
def main(
    files: tuple[str, ...],
    page: int | None,
    pages: str | None,
    output_format: str | None,
    output_file: str | None,
    output_dir: str | None,
    quiet: bool,
    verbose: bool,
    no_gs1: bool,
    show_error: bool,
    columns_str: str | None,
) -> None:
    '''Decode GS1 QR codes from PDF pages and image files.

    Reads one or more FILEs (PDF or image), decodes QR codes on each page,
    and outputs structured results as JSON, NDJSON, CSV, or a table.
    '''
    try:
        if output_file and output_dir:
            raise AppError('--output-file and --output-dir are mutually exclusive.')

        page_filter = _resolve_pages(page, pages)

        config = AppConfig(
            pages=page_filter,
            output_file=output_file,
            output_dir=output_dir,
            verbose=verbose,
            quiet=quiet,
            no_gs1=no_gs1,
            show_error=show_error,
        )

        if output_format is not None:
            config.output_format = output_format

        config.columns = _resolve_columns(
            columns_str, show_error, config.output_format,
        )

        _configure_logging(config)

        all_results: list[QRResult] = []
        for file_str in files:
            file_path = Path(file_str)
            results = _process_file(file_path, config)
            all_results.extend(results)

        if config.output_dir:
            _write_output_dir(all_results, config.output_dir, config.output_format, config.columns)
        else:
            output = format_results(all_results, config.output_format, columns=config.columns)
            _write_output(output, config.output_file)

        has_failures = any(not r.success for r in all_results)
        sys.exit(EXIT_PARTIAL if has_failures else EXIT_SUCCESS)

    except AppError as exc:
        logger.error('%s', exc)
        sys.exit(EXIT_FATAL)
    except Exception as exc:
        logger.error('Unexpected error: %s', exc)
        sys.exit(EXIT_FATAL)
