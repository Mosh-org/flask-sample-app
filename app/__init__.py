"""Flask sample application package."""

from __future__ import annotations

import logging
import platform
from logging.handlers import RotatingFileHandler

from flask import Flask

from app.config import Config

__all__ = ["Config", "app", "create_app"]

_LOG_FORMAT = "%(asctime)s %(levelname)s [%(name)s] %(message)s"
_default_app: Flask | None = None


def configure_logging(flask_app: Flask, config: Config) -> None:
    """Attach a rotating file handler to the application logger.

    Args:
        flask_app: Application whose logger is configured.
        config: Settings providing the log directory and level.
    """
    config.log_dir.mkdir(parents=True, exist_ok=True)
    handler = RotatingFileHandler(
        config.log_file, maxBytes=1_048_576, backupCount=5
    )
    handler.setFormatter(logging.Formatter(_LOG_FORMAT))
    handler.setLevel(config.log_level)
    flask_app.logger.addHandler(handler)
    flask_app.logger.setLevel(config.log_level)
    flask_app.logger.info(
        "Application starting — host=%s, platform=%s, log_file=%s",
        platform.node(),
        platform.system(),
        config.log_file,
    )


def create_app(config: Config | None = None) -> Flask:
    """Application factory.

    Args:
        config: Settings to use; defaults to ``Config.from_env()``.

    Returns:
        A new Flask app with its own item store and logging configured.
    """
    from app.routes import bp

    config = config or Config.from_env()
    flask_app = Flask(__name__)
    flask_app.extensions["items"] = []
    flask_app.extensions["app_config"] = config
    configure_logging(flask_app, config)
    flask_app.register_blueprint(bp)
    return flask_app


def __getattr__(name: str) -> Flask:
    """Lazily create the module-level ``app`` on first access.

    Args:
        name: Attribute being looked up.

    Returns:
        The shared default Flask app when ``name`` is ``"app"``.

    Raises:
        AttributeError: For any other attribute name.
    """
    global _default_app
    if name == "app":
        if _default_app is None:
            _default_app = create_app()
        return _default_app
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
