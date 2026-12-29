"""Local OpenAI credential setup. No network client or provider selection."""

import re
import resource
import subprocess
import sys
from hmac import compare_digest

from pydantic import SecretStr

from incident_intelligence.core.config import Settings

_TOOL = "/usr/bin/secret-tool"
_ATTRIBUTES = ("application", "ai-incident-management", "credential", "openai-api-key")


class CredentialError(RuntimeError):
    """Safe to report without subprocess output or input values."""


def _pipe(command: tuple[str, ...], data: bytes = b"", timeout: int = 30) -> bytes:
    # Keep both secret input and output on private pipes, never in argv or a shell.
    try:
        result = subprocess.run(
            command, input=data, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=timeout
        )
    except (OSError, subprocess.TimeoutExpired):
        raise CredentialError("Local credential helper unavailable or timed out.") from None
    if result.returncode:
        raise CredentialError("Desktop credential unavailable or prompt cancelled.")
    return result.stdout


def _checked(value: str) -> SecretStr:
    # Only a local format check. Provider permissions and validity are unknown.
    if not re.fullmatch(r"sk-[A-Za-z0-9_.-]{16,512}", value):
        raise CredentialError("Expected a single OpenAI secret key without spaces.")
    return SecretStr(value)


def _stored() -> SecretStr:
    return _checked(_pipe((_TOOL, "lookup", *_ATTRIBUTES)).decode("ascii", errors="replace"))


def resolve(settings: Settings) -> SecretStr:
    """Explicit use only. Starting the app must never unlock the desktop keyring."""
    if settings.openai_api_key is not None:
        return _checked(settings.openai_api_key.get_secret_value())
    return _stored()


def store() -> None:
    response = _pipe(
        (
            "/usr/bin/zenity",
            "--password",
            "--title=AI Incident Management — OpenAI API key",
            "--ok-label=Save to keyring",
        ),
        timeout=300,
    )
    value = _checked(
        response.removesuffix(b"\n").decode("ascii", errors="replace")
    ).get_secret_value()
    _pipe(
        (_TOOL, "store", "--label=AI Incident Management OpenAI API key", *_ATTRIBUTES),
        value.encode("ascii"),
    )
    if not compare_digest(value, _stored().get_secret_value()):
        raise CredentialError("Could not verify the saved entry.")


def main() -> None:
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    try:
        if sys.argv[1:] == ["store"]:
            store()
            print("Desktop keyring entry saved and verified locally.")
        elif sys.argv[1:] == ["check"]:
            resolve(Settings())
            print("OpenAI credential available locally. No API request sent.")
        else:
            raise SystemExit("Expected store or check. Never pass a key as an argument.")
    except CredentialError as exc:
        raise SystemExit(str(exc)) from None


if __name__ == "__main__":
    main()
