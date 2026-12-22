from pathlib import Path

import pytest
from pydantic import ValidationError

from incident_intelligence.core.config import Settings


def test_defaults() -> None:
    settings = Settings()
    assert settings.environment == "local"
    assert settings.log_level == "INFO"


def test_environment_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("INCIDENT_LOG_LEVEL", "DEBUG")
    settings = Settings()
    assert settings.log_level == "DEBUG"


def test_invalid_environment_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("INCIDENT_ENVIRONMENT", "invalid")
    with pytest.raises(ValidationError):
        Settings()


def test_invalid_log_level_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("INCIDENT_LOG_LEVEL", "invalid")
    with pytest.raises(ValidationError):
        Settings()


def test_env_file_and_precedence(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    (tmp_path / ".env").write_text("INCIDENT_LOG_LEVEL=WARNING\n", encoding="utf-8")
    assert Settings().log_level == "WARNING"
    monkeypatch.setenv("INCIDENT_LOG_LEVEL", "DEBUG")
    assert Settings().log_level == "DEBUG"
