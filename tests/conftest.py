from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def isolated_settings(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Never read the developer's .env or application settings during tests."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("INCIDENT_ENVIRONMENT", raising=False)
    monkeypatch.delenv("INCIDENT_LOG_LEVEL", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("INCIDENT_PROVIDER", raising=False)
    monkeypatch.delenv("INCIDENT_LOCAL_MODEL", raising=False)
