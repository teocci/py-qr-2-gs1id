'''Processors for reading source files and decoding QR codes.

Key classes and functions:
    PDFReader: renders PDF pages to PIL images.
    ImageReader: loads image files as PIL images.
    decode_image: decodes a QR code from a PIL image.
    iter_source: routes a file path to the correct reader.
'''

from qr2s.processors.dispatcher import iter_source
from qr2s.processors.image_reader import ImageReader
from qr2s.processors.pdf_reader import PDFReader
from qr2s.processors.qr_decoder import decode_image

__all__ = ['PDFReader', 'ImageReader', 'decode_image', 'iter_source']
