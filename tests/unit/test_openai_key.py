import resource
import secrets
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from incident_intelligence.core import openai_key
from incident_intelligence.core.config import Settings
from incident_intelligence.main import create_app


def synthetic() -> str:
    return "sk-" + secrets.token_hex(24)


def test_environment_is_private_and_precedes_dotenv(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    marker = synthetic()
    (tmp_path / ".env").write_text("OPENAI_API_KEY=" + synthetic())
    monkeypatch.setenv("OPENAI_API_KEY", marker)
    with patch.object(openai_key, "_stored") as lookup:
        settings = Settings()
        assert openai_key.resolve(settings) == SecretStr(marker)
        assert "openai_api_key" not in settings.model_dump()
        with TestClient(create_app(settings)) as client:
            output = client.get("/health").text + client.get("/openapi.json").text
        lookup.assert_not_called()
    captured = capsys.readouterr()
    assert marker not in (repr(settings) + settings.model_dump_json() + output)
    assert marker not in captured.out + captured.err


def test_missing_key_is_optional_and_invalid_override_fails_closed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with patch.object(openai_key, "_stored") as lookup:
        assert Settings().openai_api_key is None
        create_app()
        lookup.assert_not_called()
        monkeypatch.setenv("OPENAI_API_KEY", "invalid\nvalue")
        with pytest.raises(openai_key.CredentialError):
            openai_key.resolve(Settings())
        lookup.assert_not_called()


def test_keyring_store_and_check_use_private_pipes(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    value = synthetic().encode()
    with (
        patch.object(resource, "setrlimit"),
        patch.object(subprocess, "run") as run,
    ):
        run.side_effect = [
            subprocess.CompletedProcess([], 0, value + b"\n"),
            subprocess.CompletedProcess([], 0, b""),
            subprocess.CompletedProcess([], 0, value),
            subprocess.CompletedProcess([], 0, value),
        ]
        for action in ("store", "check"):
            monkeypatch.setattr(sys, "argv", ["openai_key", action])
            openai_key.main()
        assert run.call_count == 4
        assert "--password" in run.call_args_list[0].args[0]
        assert run.call_args_list[1].kwargs["input"] == value
        for call in run.call_args_list:
            assert value not in repr(call.args).encode()
            assert call.kwargs["stdout"] == subprocess.PIPE
            assert call.kwargs["stderr"] == subprocess.DEVNULL
    output = capsys.readouterr()
    assert value not in (output.out + output.err).encode()


def test_cancelled_prompt_never_writes() -> None:
    with patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 1)) as pipe:
        with pytest.raises(openai_key.CredentialError):
            openai_key.store()
        pipe.assert_called_once()


def test_helper_failure_hides_output() -> None:
    marker = synthetic()
    failure = subprocess.CompletedProcess([], 1, marker.encode(), marker.encode())
    with patch.object(subprocess, "run", return_value=failure):
        with pytest.raises(openai_key.CredentialError) as exc:
            openai_key.resolve(Settings())
        assert marker not in str(exc.value)
