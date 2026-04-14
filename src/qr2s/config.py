'''Application configuration loaded from environment variables and CLI options.

Key class:
    AppConfig: central config dataclass with all tuneable parameters.
'''

import os
from dataclasses import dataclass, field

from qr2s.constants import (
    DEFAULT_DPI,
    DEFAULT_LOG_LEVEL,
    DEFAULT_OUTPUT_FORMAT,
    DEBUG_LOG_LEVEL,
    ENV_DPI,
    ENV_LOG_LEVEL,
    ENV_OUTPUT_DIR,
    ENV_OUTPUT_FORMAT,
    VALID_OUTPUT_FORMATS,
)
from qr2s.exceptions import ConfigError

__all__ = ['AppConfig']


def _dpi_from_env() -> int:
    '''Read DPI from environment, falling back to the default.

    Returns:
        Integer DPI value.

    Raises:
        ConfigError: If the env var is set but not a valid positive integer.
    '''
    raw = os.getenv(ENV_DPI)
    if raw is None:
        return DEFAULT_DPI
    try:
        value = int(raw)
    except ValueError:
        raise ConfigError(f'{ENV_DPI} must be an integer, got {raw!r}') from None
    if value <= 0:
        raise ConfigError(f'{ENV_DPI} must be positive, got {value}')
    return value


def _output_format_from_env() -> str:
    '''Read output format from environment, falling back to the default.

    Returns:
        Output format string.

    Raises:
        ConfigError: If the env var is set but not a recognised format.
    '''
    raw = os.getenv(ENV_OUTPUT_FORMAT, DEFAULT_OUTPUT_FORMAT).lower()
    if raw not in VALID_OUTPUT_FORMATS:
        raise ConfigError(
            f'{ENV_OUTPUT_FORMAT} must be one of {sorted(VALID_OUTPUT_FORMATS)}, got {raw!r}'
        )
    return raw


def _log_level_from_env() -> str:
    '''Read log level from environment, falling back to the default.

    Returns:
        Python logging level name string.
    '''
    return os.getenv(ENV_LOG_LEVEL, DEFAULT_LOG_LEVEL)


@dataclass(slots=True)
class AppConfig:
    '''Central application configuration.

    Attributes:
        dpi: Rendering DPI for PDF pages.
        output_format: One of 'json', 'ndjson', 'csv', 'table', 'gs1', 'gs1-table', 'gs1-csv'.
        output_file: Optional path to write output; None means stdout.
        output_dir: Optional directory; one file per source written here.
        pages: Optional set of 1-based page numbers to process; None means all.
        log_level: Python logging level name.
        verbose: Whether debug logging is enabled (overrides log_level).
        quiet: Whether to suppress all stderr output.
        no_gs1: Whether to skip GS1 parsing.
    '''

    dpi: int = field(default_factory=_dpi_from_env)
    output_format: str = field(default_factory=_output_format_from_env)
    output_file: str | None = None
    output_dir: str | None = field(default_factory=lambda: os.getenv(ENV_OUTPUT_DIR))
    pages: set[int] | None = None
    log_level: str = field(default_factory=_log_level_from_env)
    verbose: bool = False
    quiet: bool = False
    no_gs1: bool = False
    show_error: bool = False
    columns: list[str] | None = None

    def effective_log_level(self) -> str:
        '''Return the log level to use, accounting for --verbose and --quiet.

        Returns:
            A logging level name string.
        '''
        if self.quiet:
            return 'CRITICAL'
        if self.verbose:
            return DEBUG_LOG_LEVEL
        return self.log_level
