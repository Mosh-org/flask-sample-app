"""Tests for configuration, logging setup and the lazy module-level app."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest
from flask import Flask

import app as app_pkg
from app import Config, create_app


def _clear_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Remove configuration environment variables."""
    for var in ("PORT", "LOG_DIR", "LOG_LEVEL"):
        monkeypatch.delenv(var, raising=False)


def test_logging_creates_file_in_temp_home(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The default log dir lives under the (patched) home directory."""
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    _clear_env(monkeypatch)
    flask_app = create_app()
    for handler in flask_app.logger.handlers:
        handler.flush()
    log_file = tmp_path / ".flask_sample_app" / "flask_sample_app.log"
    assert log_file.exists()
    assert "Application starting" in log_file.read_text(encoding="utf-8")


def test_create_app_honours_config(tmp_path: Path) -> None:
    """Creating an app uses the configured log dir and level."""
    config = Config(log_dir=tmp_path / "x", log_level=logging.DEBUG)
    flask_app = create_app(config)
    assert flask_app.logger.level == logging.DEBUG
    assert (tmp_path / "x" / "flask_sample_app.log").exists()


def test_config_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    """Defaults: port 5001, INFO level."""
    _clear_env(monkeypatch)
    config = Config.from_env()
    assert config.port == 5001
    assert config.log_level == logging.INFO
    assert config.log_file.name == "flask_sample_app.log"


def test_config_from_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Environment variables override defaults."""
    monkeypatch.setenv("PORT", "8080")
    monkeypatch.setenv("LOG_DIR", str(tmp_path))
    monkeypatch.setenv("LOG_LEVEL", "debug")
    config = Config.from_env()
    assert config.port == 8080
    assert config.log_dir == tmp_path
    assert config.log_level == logging.DEBUG


def test_config_invalid_level_falls_back(monkeypatch: pytest.MonkeyPatch) -> None:
    """An unknown level name falls back to INFO."""
    monkeypatch.setenv("LOG_LEVEL", "nonsense")
    assert Config.from_env().log_level == logging.INFO


def test_module_level_app(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The module-level ``app`` is created lazily and cached."""
    monkeypatch.setenv("LOG_DIR", str(tmp_path))
    monkeypatch.setattr(app_pkg, "_default_app", None)
    first = app_pkg.app  # type: ignore[attr-defined]
    assert isinstance(first, Flask)
    assert app_pkg.app is first  # type: ignore[attr-defined]


def test_unknown_module_attribute() -> None:
    """Unknown attributes raise AttributeError."""
    with pytest.raises(AttributeError):
        getattr(app_pkg, "nonexistent")  # noqa: B009
