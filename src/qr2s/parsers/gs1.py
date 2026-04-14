'''GS1 Application Identifier parser for QR code payloads.

Parses raw QR strings that follow the GS1 encoding format, extracting
structured fields like GTIN-14, serial number, lot/batch, and expiry date.

Key class:
    GS1Parser: stateless parser with a single `parse()` method.

Example:
    >>> parser = GS1Parser()
    >>> record = parser.parse('0108681301013184215BaZG4vZh1Qf<')
    >>> record.gtin
    '08681301013184'
    >>> record.serial
    '5BaZG4vZh1Qf'
'''

import logging
from dataclasses import dataclass

from qr2s.constants import GS1_AI_MAP, GS1_FNC1_CHARS, GS1_VARIABLE_MAX_LEN
from qr2s.models.result import GS1Record

logger = logging.getLogger(__name__)

__all__ = ['GS1Parser']

# Group separator used internally after normalising FNC1 characters
_GS = '\x1d'


def _normalize_fnc1(raw: str) -> str:
    '''Replace FNC1 text representations with the standard GS character.

    Only substitutes ``<`` when the string contains no real GS (0x1d) bytes,
    indicating a text-representation where ``<`` stands in for FNC1.
    If 0x1d is already present (e.g. DataMatrix payloads), ``<`` is treated
    as a literal character.

    Args:
        raw: The raw QR/DataMatrix code string.

    Returns:
        String with FNC1 variants replaced by ASCII 0x1d.
    '''
    has_real_gs = _GS in raw
    result = raw
    for char in GS1_FNC1_CHARS:
        if char == _GS:
            continue
        if has_real_gs:
            continue
        result = result.replace(char, _GS)
    return result


def _try_match_ai(data: str, pos: int) -> tuple[str, str, int | None] | None:
    '''Try to match a known AI at the current position.

    Checks 2-digit AIs first (covers 01, 10, 17, 21). Can be extended
    to 3- and 4-digit AIs by adding them to GS1_AI_MAP.

    Args:
        data: Normalised QR string.
        pos: Current character position.

    Returns:
        Tuple of (ai_code, field_name, fixed_length) if matched, else None.
    '''
    for ai_len in (2, 3, 4):
        ai_code = data[pos:pos + ai_len]
        if ai_code in GS1_AI_MAP:
            field_name, fixed_len = GS1_AI_MAP[ai_code]
            return ai_code, field_name, fixed_len
    return None


def _extract_value(data: str, pos: int, fixed_len: int | None) -> tuple[str, int]:
    '''Extract a field value starting at pos.

    For fixed-length fields, reads exactly that many characters.
    For variable-length fields, reads until GS separator or end of string.

    Args:
        data: Normalised QR string.
        pos: Position immediately after the AI code.
        fixed_len: Number of characters to read, or None for variable.

    Returns:
        Tuple of (extracted_value, new_position_after_value).
    '''
    if fixed_len is not None:
        value = data[pos:pos + fixed_len]
        return value, pos + fixed_len

    # Variable length: read until GS or end
    gs_pos = data.find(_GS, pos)
    if gs_pos == -1:
        value = data[pos:]
        return value[:GS1_VARIABLE_MAX_LEN], len(data)

    value = data[pos:gs_pos]
    return value[:GS1_VARIABLE_MAX_LEN], gs_pos + 1


def _parse_ais(data: str) -> dict[str, str]:
    '''Walk the string left-to-right extracting AI → value pairs.

    Unknown AI sequences cause the parser to stop (remaining data is lost).

    Args:
        data: Normalised QR string (FNC1 chars replaced with GS).

    Returns:
        Dictionary of {ai_code: value} for all recognised AIs.
    '''
    pos = 0
    fields: dict[str, str] = {}

    while pos < len(data):
        # Skip any GS separators between fields
        if data[pos] == _GS:
            pos += 1
            continue

        match = _try_match_ai(data, pos)
        if match is None:
            logger.debug('Unknown AI at position %d in %r, stopping parse', pos, data)
            break

        ai_code, _field_name, fixed_len = match
        pos += len(ai_code)
        value, pos = _extract_value(data, pos, fixed_len)
        fields[ai_code] = value

    return fields


@dataclass(slots=True)
class GS1Parser:
    '''Stateless parser for GS1-encoded QR code strings.

    Never raises exceptions. Returns None if the string cannot be parsed
    as GS1 data (e.g. does not start with a known AI).

    Example:
        >>> parser = GS1Parser()
        >>> record = parser.parse('0108681301013184215BaZG4vZh1Qf<')
        >>> record.gtin
        '08681301013184'
    '''

    def parse(self, raw: str) -> GS1Record | None:
        '''Parse a raw QR string into a GS1Record.

        Args:
            raw: The decoded QR code string.

        Returns:
            GS1Record with extracted fields, or None if parsing fails
            (string is empty, or no known AI is found at position 0).
        '''
        if not raw:
            return None

        normalised = _normalize_fnc1(raw)
        fields = _parse_ais(normalised)

        if not fields:
            return None

        known_ais = set(GS1_AI_MAP.keys())
        extra = {k: v for k, v in fields.items() if k not in known_ais}

        return GS1Record(
            gtin=fields.get('01'),
            serial=fields.get('21'),
            lot=fields.get('10'),
            expiry=fields.get('17'),
            extra=extra,
            raw=raw,
        )
