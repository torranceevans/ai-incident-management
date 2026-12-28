"""Local operator control plane, deliberately not exposed over HTTP."""

import argparse
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Literal

Downstream = Literal["inventory", "payment"]
MODES: dict[str, tuple[str, ...]] = {
    "inventory": ("healthy", "unavailable", "slow"),
    "payment": ("healthy", "timeout", "malformed"),
}


def control_dir() -> Path:
    return Path(os.environ.get("LAB_CONTROL_DIR", ".lab-control")).resolve()


def read_mode(directory: Path, service: Downstream) -> str:
    try:
        mode = (directory / f"{service}.mode").read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        return "healthy"
    if mode not in MODES[service]:
        raise ValueError("Invalid local fault configuration")
    return mode


def set_mode(directory: Path, service: str, mode: str) -> None:
    if service not in MODES or mode not in MODES[service]:
        raise ValueError("Unsupported service or mode")
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    # A same-directory atomic rename keeps readers from seeing partial writes.
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=directory, delete=False) as file:
        temporary = Path(file.name)
        try:
            file.write(mode + "\n")
            file.flush()
            os.replace(temporary, directory / f"{service}.mode")
        finally:
            temporary.unlink(missing_ok=True)


def reset(directory: Path) -> None:
    for service in MODES:
        set_mode(directory, service, "healthy")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    setter = commands.add_parser("set")
    setter.add_argument("service", choices=tuple(MODES))
    setter.add_argument("mode")
    commands.add_parser("reset")
    args = parser.parse_args()
    try:
        if args.command == "reset":
            reset(control_dir())
        else:
            set_mode(control_dir(), args.service, args.mode)
    except ValueError as exc:
        parser.error(str(exc))
    print("Local control updated; new requests use the selected configuration.")


if __name__ == "__main__":
    main()
