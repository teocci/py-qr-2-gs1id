'''Data models for QR decode results and GS1 parsed records.

Key classes:
    GS1Record: structured representation of GS1-encoded data.
    QRResult: full decode result for one page/image, including GS1 fields.
'''

from dataclasses import dataclass, field

__all__ = ['GS1Record', 'QRResult']


@dataclass(slots=True)
class GS1Record:
    '''Parsed GS1 Application Identifier fields from a QR code string.

    Attributes:
        gtin: AI 01 — GTIN-14 product identifier (14 digits).
        serial: AI 21 — serial number (variable length).
        lot: AI 10 — lot/batch number (variable length).
        expiry: AI 17 — expiry date in YYMMDD format (6 digits).
        extra: Any other AIs found, as {ai_code: value}.
        raw: The original unmodified QR string.
    '''

    gtin: str | None
    serial: str | None
    lot: str | None
    expiry: str | None
    extra: dict[str, str]
    raw: str

    def as_dict(self) -> dict[str, str | None | dict[str, str]]:
        '''Return a plain dictionary for JSON serialisation.

        Returns:
            Dictionary with all GS1 fields.
        '''
        return {
            'gtin': self.gtin,
            'serial': self.serial,
            'lot': self.lot,
            'expiry': self.expiry,
            'extra': self.extra,
            'raw': self.raw,
        }


@dataclass(slots=True)
class QRResult:
    '''Decode result for one page of a PDF or one image file.

    Attributes:
        source: Basename of the input file (e.g. 'M55 50ml.pdf').
        page: 1-based page number within the source.
        success: True if a QR code was found and decoded.
        raw_data: Decoded QR string. Empty string on failure.
        data_type: Symbol type from pyzbar, e.g. 'QRCODE'. Empty on failure.
        gs1: Parsed GS1 fields, or None if parsing failed or was skipped.
        error: Human-readable error message if success is False, else None.
    '''

    source: str
    page: int
    success: bool
    raw_data: str
    data_type: str
    gs1: GS1Record | None
    error: str | None = None

    def as_dict(self) -> dict[str, str | int | bool | None | dict]:
        '''Return a plain dictionary for JSON serialisation.

        Returns:
            Dictionary matching the agent-facing JSON contract.
        '''
        return {
            'source': self.source,
            'page': self.page,
            'success': self.success,
            'raw_data': self.raw_data,
            'data_type': self.data_type,
            'gs1': self.gs1.as_dict() if self.gs1 else None,
            'error': self.error,
        }

    def flat_dict(self) -> dict[str, str | int | bool | None]:
        '''Return a flat dictionary for CSV serialisation.

        GS1 fields are inlined as top-level keys (gtin, serial, lot, expiry).

        Returns:
            Flat dictionary suitable for csv.DictWriter.
        '''
        row: dict[str, str | int | bool | None] = {
            'source': self.source,
            'page': self.page,
            'success': self.success,
            'data_type': self.data_type,
            'raw_data': self.raw_data,
            'gtin': self.gs1.gtin if self.gs1 else None,
            'serial': self.gs1.serial if self.gs1 else None,
            'lot': self.gs1.lot if self.gs1 else None,
            'expiry': self.gs1.expiry if self.gs1 else None,
            'error': self.error,
        }
        return row
