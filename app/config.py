"""Typed application configuration."""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_PORT = 5001
DEFAULT_LOG_LEVEL = logging.INFO


def default_log_dir() -> Path:
    """Return the default log directory under the user's home.

    Returns:
        Path to ``~/.flask_sample_app``.
    """
    return Path(os.path.expanduser("~")) / ".flask_sample_app"


@dataclass(frozen=True)
class Config:
    """Application settings.

    Attributes:
        port: TCP port the development server listens on.
        log_dir: Directory holding the rotating log file.
        log_level: Logging level for the application logger.
    """

    port: int = DEFAULT_PORT
    log_dir: Path = field(default_factory=default_log_dir)
    log_level: int = DEFAULT_LOG_LEVEL

    @property
    def log_file(self) -> Path:
        """Path of the log file inside ``log_dir``."""
        return self.log_dir / "flask_sample_app.log"

    @classmethod
    def from_env(cls) -> Config:
        """Build a configuration from environment variables.

        Reads ``PORT``, ``LOG_DIR`` and ``LOG_LEVEL``; unset values fall back
        to the defaults.

        Returns:
            The populated configuration.
        """
        level_name = os.environ.get("LOG_LEVEL")
        level = DEFAULT_LOG_LEVEL
        if level_name:
            resolved = logging.getLevelName(level_name.upper())
            if isinstance(resolved, int):
                level = resolved
        log_dir = os.environ.get("LOG_DIR")
        return cls(
            port=int(os.environ.get("PORT", DEFAULT_PORT)),
            log_dir=Path(log_dir) if log_dir else default_log_dir(),
            log_level=level,
        )
