'''Custom exceptions for qr2s.

All exceptions inherit from AppError for unified catching at the CLI boundary.

Hierarchy:
    AppError
    ├── ConfigError
    ├── PageRangeError
    ├── SourceError
    ├── PDFError
    └── ImageError
'''

__all__ = [
    'AppError',
    'ConfigError',
    'PageRangeError',
    'SourceError',
    'PDFError',
    'ImageError',
]


class AppError(Exception):
    '''Base exception for all qr2s errors.'''


class ConfigError(AppError):
    '''Raised when configuration values are invalid or missing.'''


class PageRangeError(AppError):
    '''Raised when a --pages argument cannot be parsed.

    Args:
        raw: The raw string that could not be parsed.
    '''

    def __init__(self, raw: str) -> None:
        super().__init__(f'Invalid page range: {raw!r}')
        self.raw = raw


class SourceError(AppError):
    '''Raised when an input file has an unsupported extension or cannot be read.

    Args:
        path: The file path that caused the error.
        reason: Human-readable reason for the failure.
    '''

    def __init__(self, path: str, reason: str) -> None:
        super().__init__(f'Source error [{path}]: {reason}')
        self.path = path
        self.reason = reason


class PDFError(AppError):
    '''Raised when a PDF file cannot be opened or a page cannot be rendered.

    Args:
        path: The file path that caused the error.
        reason: Human-readable reason for the failure.
    '''

    def __init__(self, path: str, reason: str) -> None:
        super().__init__(f'PDF error [{path}]: {reason}')
        self.path = path
        self.reason = reason


class ImageError(AppError):
    '''Raised when an image file cannot be opened or processed.

    Args:
        path: The file path that caused the error.
        reason: Human-readable reason for the failure.
    '''

    def __init__(self, path: str, reason: str) -> None:
        super().__init__(f'Image error [{path}]: {reason}')
        self.path = path
        self.reason = reason
