"""Run the Flask development server."""

from __future__ import annotations

from app import Config, create_app


def main() -> None:
    """Start the development server on the configured port."""
    config = Config.from_env()
    create_app(config).run(host="0.0.0.0", port=config.port)  # noqa: S104


if __name__ == "__main__":
    main()
