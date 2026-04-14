'''Utilities for parsing --pages CLI arguments into sets of page numbers.

Supported formats:
    "all"          → None (process all pages)
    "5"            → {5}
    "1-10"         → {1, 2, ..., 10}
    "1,3,5"        → {1, 3, 5}
    "1-5,8,10-12"  → {1, 2, 3, 4, 5, 8, 10, 11, 12}

Key function:
    parse_pages: parse a page range string into a set or None.
'''

from qr2s.exceptions import PageRangeError

__all__ = ['parse_pages']


def _parse_segment(segment: str) -> set[int]:
    '''Parse one comma-separated segment into a set of integers.

    Args:
        segment: Either "N" or "N-M" (whitespace-trimmed).

    Returns:
        Set of 1-based page numbers.

    Raises:
        PageRangeError: If the segment cannot be parsed.
    '''
    segment = segment.strip()
    if not segment:
        raise PageRangeError(segment)

    if '-' in segment:
        parts = segment.split('-', 1)
        try:
            start, end = int(parts[0]), int(parts[1])
        except ValueError:
            raise PageRangeError(segment) from None
        if start < 1 or end < start:
            raise PageRangeError(segment)
        return set(range(start, end + 1))

    try:
        value = int(segment)
    except ValueError:
        raise PageRangeError(segment) from None
    if value < 1:
        raise PageRangeError(segment)
    return {value}


def parse_pages(raw: str) -> set[int] | None:
    '''Parse a page range string into a set of 1-based page numbers.

    Args:
        raw: Page range string. Use "all" or omit to mean all pages.

    Returns:
        Set of 1-based page numbers, or None if all pages are requested.

    Raises:
        PageRangeError: If the string cannot be parsed.

    Example:
        >>> parse_pages('1-3,5')
        {1, 2, 3, 5}
        >>> parse_pages('all') is None
        True
    '''
    if raw.strip().lower() == 'all':
        return None

    pages: set[int] = set()
    for segment in raw.split(','):
        pages |= _parse_segment(segment)
    return pages
