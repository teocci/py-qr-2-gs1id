'''Output formatters for QR decode results.

Converts lists of QRResult into JSON, NDJSON, CSV, table, or GS1 strings.

Key functions:
    format_results: dispatch to the correct formatter by name.
    format_json: pretty-printed JSON array.
    format_ndjson: newline-delimited JSON (one object per line).
    format_csv: CSV with header row.
    format_table: Rich-rendered table for terminal display.
    format_gs1: compact GS1 identifier strings (01+GTIN+21+Serial).
    format_gs1_csv: CSV with selectable GS1 columns (same set as gs1-table).
'''

import csv
import io
import json
import logging

from rich.console import Console
from rich.table import Table

from qr2s.constants import CSV_HEADER, GS1_TABLE_DEFAULT_COLUMNS, TABLE_COLUMNS
from qr2s.models.result import QRResult

logger = logging.getLogger(__name__)

__all__ = [
    'format_results', 'format_json', 'format_ndjson', 'format_csv',
    'format_table', 'format_gs1', 'format_gs1_table', 'format_gs1_csv',
]


def format_results(
    results: list[QRResult],
    fmt: str,
    columns: list[str] | None = None,
) -> str:
    '''Format results using the named formatter.

    Args:
        results: List of QRResult objects to format.
        fmt: One of 'json', 'ndjson', 'csv', 'table', 'gs1', 'gs1-table', 'gs1-csv'.
        columns: Optional column list for gs1-table and gs1-csv formats.

    Returns:
        Formatted string ready for output.
    '''
    if fmt == 'gs1-table':
        return format_gs1_table(results, columns=columns)
    if fmt == 'gs1-csv':
        return format_gs1_csv(results, columns=columns)

    formatters = {
        'json': format_json,
        'ndjson': format_ndjson,
        'csv': format_csv,
        'table': format_table,
        'gs1': format_gs1,
    }
    formatter = formatters[fmt]
    return formatter(results)


def format_json(results: list[QRResult]) -> str:
    '''Format results as a pretty-printed JSON array.

    Args:
        results: List of QRResult objects.

    Returns:
        JSON string with 2-space indentation.
    '''
    data = [r.as_dict() for r in results]
    return json.dumps(data, indent=2, ensure_ascii=False)


def format_ndjson(results: list[QRResult]) -> str:
    '''Format results as newline-delimited JSON.

    Args:
        results: List of QRResult objects.

    Returns:
        One JSON object per line, no trailing newline.
    '''
    lines = [json.dumps(r.as_dict(), ensure_ascii=False) for r in results]
    return '\n'.join(lines)


def format_csv(results: list[QRResult]) -> str:
    '''Format results as CSV with header row.

    Args:
        results: List of QRResult objects.

    Returns:
        CSV string including header.
    '''
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=CSV_HEADER, extrasaction='ignore', lineterminator='\n')
    writer.writeheader()
    for r in results:
        writer.writerow(r.flat_dict())
    return buf.getvalue().rstrip('\r\n')


def format_table(results: list[QRResult]) -> str:
    '''Format results as a Rich table for terminal display.

    Args:
        results: List of QRResult objects.

    Returns:
        Rendered table string.
    '''
    table = Table(show_header=True, header_style='bold')
    for col in TABLE_COLUMNS:
        table.add_column(col)

    for r in results:
        status = '[green]OK[/green]' if r.success else '[red]FAIL[/red]'
        gtin = r.gs1.gtin if r.gs1 and r.gs1.gtin else ''
        serial = r.gs1.serial if r.gs1 and r.gs1.serial else ''
        error = r.error or ''
        table.add_row(r.source, str(r.page), status, gtin, serial, error)

    console = Console(file=io.StringIO(), force_terminal=False, width=120)
    console.print(table)
    return console.file.getvalue().rstrip('\n')


def format_gs1(results: list[QRResult]) -> str:
    '''Format results as compact GS1 identifier strings.

    Each line is ``01{gtin}21{serial}`` for successful results with GS1 data.
    Failed results or results without GS1 are omitted.

    Args:
        results: List of QRResult objects.

    Returns:
        One GS1 identifier per line, no trailing newline.
    '''
    lines: list[str] = []
    for r in results:
        if not r.success or not r.gs1:
            continue
        gtin = r.gs1.gtin or ''
        serial = r.gs1.serial or ''
        lines.append(f'01{gtin}21{serial}')
    return '\n'.join(lines)


def _gs1_table_cell(result: QRResult, col: str, *, plain: bool = False) -> str:
    '''Return the cell value for a gs1-table or gs1-csv column.

    Args:
        result: A single QRResult.
        col: Column name (e.g. 'Source', 'GS1', 'Error').
        plain: If True, return plain text for Status (no Rich markup).

    Returns:
        String cell value.
    '''
    gs1 = result.gs1
    match col:
        case 'Source':
            return result.source
        case 'Page':
            return str(result.page)
        case 'Status':
            if plain:
                return 'OK' if result.success else 'FAIL'
            return '[green]OK[/green]' if result.success else '[red]FAIL[/red]'
        case 'GS1-ID':
            if not result.success or not gs1:
                return ''
            gtin = gs1.gtin or ''
            serial = gs1.serial or ''
            return f'01{gtin}21{serial}'
        case 'GS1':
            return gs1.raw if result.success and gs1 else ''
        case 'GTIN':
            return gs1.gtin if gs1 and gs1.gtin else ''
        case 'Serial':
            return gs1.serial if gs1 and gs1.serial else ''
        case 'Lot':
            return gs1.lot if gs1 and gs1.lot else ''
        case 'Expiry':
            return gs1.expiry if gs1 and gs1.expiry else ''
        case 'Error':
            return result.error or ''
        case _:
            return ''


def format_gs1_table(
    results: list[QRResult],
    columns: list[str] | None = None,
) -> str:
    '''Format results as a Rich table with configurable columns.

    Args:
        results: List of QRResult objects.
        columns: Column names to display. Defaults to GS1_TABLE_DEFAULT_COLUMNS.

    Returns:
        Rendered table string with Unicode box-drawing characters.
    '''
    cols = columns or GS1_TABLE_DEFAULT_COLUMNS
    table = Table(show_header=True, header_style='bold')
    for col in cols:
        table.add_column(col)

    for r in results:
        row = [_gs1_table_cell(r, col) for col in cols]
        table.add_row(*row)

    console = Console(file=io.StringIO(), force_terminal=False, width=120)
    console.print(table)
    return console.file.getvalue().rstrip('\n')


def format_gs1_csv(
    results: list[QRResult],
    columns: list[str] | None = None,
) -> str:
    '''Format results as CSV with selectable GS1 columns.

    Uses the same column names and cell logic as gs1-table, but outputs
    machine-readable CSV instead of a Rich-rendered table.

    Args:
        results: List of QRResult objects.
        columns: Column names to include. Defaults to GS1_TABLE_DEFAULT_COLUMNS.

    Returns:
        CSV string including header row, no trailing newline.
    '''
    cols = columns or GS1_TABLE_DEFAULT_COLUMNS
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow(cols)
    for r in results:
        writer.writerow([_gs1_table_cell(r, col, plain=True) for col in cols])
    return buf.getvalue().rstrip('\r\n')
