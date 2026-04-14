'''Tests for AppConfig.'''

import os

import pytest

from qr2s.config import AppConfig
from qr2s.exceptions import ConfigError


class TestAppConfigDefaults:
    '''Tests for default AppConfig values.'''

    def test_default_dpi(self, monkeypatch):
        monkeypatch.delenv('QR2S_DPI', raising=False)
        monkeypatch.delenv('QR2S_OUTPUT_FORMAT', raising=False)
        monkeypatch.delenv('QR2S_LOG_LEVEL', raising=False)
        config = AppConfig()
        assert config.dpi == 300

    def test_default_output_format(self, monkeypatch):
        monkeypatch.delenv('QR2S_DPI', raising=False)
        monkeypatch.delenv('QR2S_OUTPUT_FORMAT', raising=False)
        monkeypatch.delenv('QR2S_LOG_LEVEL', raising=False)
        config = AppConfig()
        assert config.output_format == 'json'

    def test_default_log_level(self, monkeypatch):
        monkeypatch.delenv('QR2S_DPI', raising=False)
        monkeypatch.delenv('QR2S_OUTPUT_FORMAT', raising=False)
        monkeypatch.delenv('QR2S_LOG_LEVEL', raising=False)
        config = AppConfig()
        assert config.log_level == 'WARNING'


class TestAppConfigEnvOverrides:
    '''Tests for environment variable overrides.'''

    def test_dpi_from_env(self, monkeypatch):
        monkeypatch.setenv('QR2S_DPI', '300')
        monkeypatch.delenv('QR2S_OUTPUT_FORMAT', raising=False)
        monkeypatch.delenv('QR2S_LOG_LEVEL', raising=False)
        config = AppConfig()
        assert config.dpi == 300

    def test_dpi_invalid_raises(self, monkeypatch):
        monkeypatch.setenv('QR2S_DPI', 'abc')
        with pytest.raises(ConfigError, match='must be an integer'):
            AppConfig()

    def test_dpi_zero_raises(self, monkeypatch):
        monkeypatch.setenv('QR2S_DPI', '0')
        with pytest.raises(ConfigError, match='must be positive'):
            AppConfig()

    def test_output_format_from_env(self, monkeypatch):
        monkeypatch.delenv('QR2S_DPI', raising=False)
        monkeypatch.setenv('QR2S_OUTPUT_FORMAT', 'csv')
        monkeypatch.delenv('QR2S_LOG_LEVEL', raising=False)
        config = AppConfig()
        assert config.output_format == 'csv'

    def test_output_format_invalid_raises(self, monkeypatch):
        monkeypatch.delenv('QR2S_DPI', raising=False)
        monkeypatch.setenv('QR2S_OUTPUT_FORMAT', 'xml')
        with pytest.raises(ConfigError, match='must be one of'):
            AppConfig()

    def test_log_level_from_env(self, monkeypatch):
        monkeypatch.delenv('QR2S_DPI', raising=False)
        monkeypatch.delenv('QR2S_OUTPUT_FORMAT', raising=False)
        monkeypatch.setenv('QR2S_LOG_LEVEL', 'DEBUG')
        config = AppConfig()
        assert config.log_level == 'DEBUG'


class TestEffectiveLogLevel:
    '''Tests for effective_log_level() with verbose/quiet flags.'''

    def test_verbose_overrides(self, monkeypatch):
        monkeypatch.delenv('QR2S_DPI', raising=False)
        monkeypatch.delenv('QR2S_OUTPUT_FORMAT', raising=False)
        monkeypatch.delenv('QR2S_LOG_LEVEL', raising=False)
        config = AppConfig(verbose=True)
        assert config.effective_log_level() == 'DEBUG'

    def test_quiet_overrides(self, monkeypatch):
        monkeypatch.delenv('QR2S_DPI', raising=False)
        monkeypatch.delenv('QR2S_OUTPUT_FORMAT', raising=False)
        monkeypatch.delenv('QR2S_LOG_LEVEL', raising=False)
        config = AppConfig(quiet=True)
        assert config.effective_log_level() == 'CRITICAL'

    def test_quiet_wins_over_verbose(self, monkeypatch):
        monkeypatch.delenv('QR2S_DPI', raising=False)
        monkeypatch.delenv('QR2S_OUTPUT_FORMAT', raising=False)
        monkeypatch.delenv('QR2S_LOG_LEVEL', raising=False)
        config = AppConfig(verbose=True, quiet=True)
        assert config.effective_log_level() == 'CRITICAL'

    def test_default_level(self, monkeypatch):
        monkeypatch.delenv('QR2S_DPI', raising=False)
        monkeypatch.delenv('QR2S_OUTPUT_FORMAT', raising=False)
        monkeypatch.delenv('QR2S_LOG_LEVEL', raising=False)
        config = AppConfig()
        assert config.effective_log_level() == 'WARNING'
