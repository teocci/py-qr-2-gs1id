'''Tests for page range parsing.'''

import pytest

from qr2s.exceptions import PageRangeError
from qr2s.page_range import parse_pages


class TestParsePages:
    '''Tests for parse_pages().'''

    @pytest.mark.parametrize('raw,expected', [
        ('all', None),
        ('ALL', None),
        (' All ', None),
        ('5', {5}),
        ('1', {1}),
        ('100', {100}),
        ('1-3', {1, 2, 3}),
        ('1-1', {1}),
        ('10-15', {10, 11, 12, 13, 14, 15}),
        ('1,3,5', {1, 3, 5}),
        ('1-3,5', {1, 2, 3, 5}),
        ('1-3,5,8-10', {1, 2, 3, 5, 8, 9, 10}),
        ('1, 3, 5', {1, 3, 5}),
        (' 1 - 3 , 5 ', {1, 2, 3, 5}),
    ])
    def test_valid_ranges(self, raw, expected):
        assert parse_pages(raw) == expected

    @pytest.mark.parametrize('raw', [
        '0',
        '-1',
        'abc',
        '1-',
        '1-a',
        '3-1',
        '',
        ',',
        '1,,3',
    ])
    def test_invalid_ranges(self, raw):
        with pytest.raises(PageRangeError):
            parse_pages(raw)

    def test_duplicate_pages_collapsed(self):
        result = parse_pages('1-3,2-4')
        assert result == {1, 2, 3, 4}

    def test_single_page_returns_set(self):
        result = parse_pages('42')
        assert isinstance(result, set)
        assert result == {42}

    def test_all_returns_none(self):
        assert parse_pages('all') is None
