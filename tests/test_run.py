"""Tests for run.py and compile_all.py."""

from __future__ import annotations

from pathlib import Path

import pytest
from flask import Flask

import compile_all
import run


def _capture_run(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, int]]:
    """Replace ``Flask.run`` with a recorder.

    Args:
        monkeypatch: The pytest monkeypatch fixture.

    Returns:
        List that receives ``(host, port)`` for each call.
    """
    calls: list[tuple[str, int]] = []

    def fake_run(self: Flask, host: str, port: int) -> None:
        calls.append((host, port))

    monkeypatch.setattr(Flask, "run", fake_run)
    return calls


def test_run_main_uses_default_port(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Without PORT the server starts on 5001."""
    monkeypatch.delenv("PORT", raising=False)
    monkeypatch.setenv("LOG_DIR", str(tmp_path))
    calls = _capture_run(monkeypatch)
    run.main()
    assert calls == [("0.0.0.0", 5001)]


def test_run_main_honours_port_env(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """PORT overrides the default."""
    monkeypatch.setenv("PORT", "6123")
    monkeypatch.setenv("LOG_DIR", str(tmp_path))
    calls = _capture_run(monkeypatch)
    run.main()
    assert calls == [("0.0.0.0", 6123)]


def _make_project(root: Path, bad: bool = False) -> None:
    """Create a minimal project tree.

    Args:
        root: Directory to populate.
        bad: Whether ``run.py`` should contain a syntax error.
    """
    (root / "app").mkdir()
    (root / "app" / "__pycache__").mkdir()
    (root / "app" / "a.py").write_text("x = 1\n", encoding="utf-8")
    (root / "run.py").write_text(
        "def broken(:\n" if bad else "y = 2\n", encoding="utf-8"
    )


def test_compile_all_success(tmp_path: Path) -> None:
    """A valid tree compiles with exit code 0."""
    _make_project(tmp_path)
    assert compile_all.main(tmp_path) == 0


def test_compile_all_reports_errors(tmp_path: Path) -> None:
    """A syntax error yields exit code 1."""
    _make_project(tmp_path, bad=True)
    assert compile_all.main(tmp_path) == 1


def test_compile_python_files_collects_errors(tmp_path: Path) -> None:
    """Directory compilation collects syntax errors."""
    (tmp_path / "bad.py").write_text("def (:\n", encoding="utf-8")
    compiled, errors = compile_all.compile_python_files(str(tmp_path))
    assert compiled == 0
    assert len(errors) == 1
