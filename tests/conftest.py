'''Shared test fixtures for qr2s tests.'''

import pytest

from qr2s.models.result import GS1Record, QRResult


@pytest.fixture()
def sample_gs1_record():
    '''A typical GS1Record from a decoded QR code.'''
    return GS1Record(
        gtin='08681301013184',
        serial='5BaZG4vZh1Qf',
        lot=None,
        expiry=None,
        extra={},
        raw='0108681301013184215BaZG4vZh1Qf',
    )


@pytest.fixture()
def sample_qr_result(sample_gs1_record):
    '''A successful QRResult with GS1 data.'''
    return QRResult(
        source='M55 50ml.pdf',
        page=1,
        success=True,
        raw_data='0108681301013184215BaZG4vZh1Qf',
        data_type='QRCODE',
        gs1=sample_gs1_record,
    )


@pytest.fixture()
def failed_qr_result():
    '''A failed QRResult with no barcode found.'''
    return QRResult(
        source='M55 50ml.pdf',
        page=2,
        success=False,
        raw_data='',
        data_type='',
        gs1=None,
        error='no barcode found',
    )


@pytest.fixture()
def mixed_results(sample_qr_result, failed_qr_result):
    '''A list with one success and one failure.'''
    return [sample_qr_result, failed_qr_result]
