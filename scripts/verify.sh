#!/usr/bin/env bash
# Local engineering checks. Run from any directory inside or outside the checkout.
set -euo pipefail
unset OPENAI_API_KEY INCIDENT_LOCAL_MODEL INCIDENT_PROVIDER
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."

step() {
    printf '\n==> %s\n' "$1"
    shift
    "$@"
}

work=$(mktemp -d "${TMPDIR:-/tmp}/incident-verify.XXXXXXXX")
test_group=
cleanup() {
    local status=$?
    trap - EXIT
    trap '' INT TERM HUP
    # Only signal the isolated test group created below. Leave operator labs alone.
    if [[ -n "$test_group" ]] && kill -0 -- "-$test_group" 2>/dev/null; then
        printf 'Stopping remaining verification processes\n' >&2
        kill -TERM -- "-$test_group" 2>/dev/null || true
        for _ in {1..50}; do
            kill -0 -- "-$test_group" 2>/dev/null || break
            sleep 0.1
        done
        kill -KILL -- "-$test_group" 2>/dev/null || true
        wait "$test_group" 2>/dev/null || true
        if (( status == 0 )); then status=1; fi
    fi
    if [[ -f "$work/db/.owned" ]] && ! INCIDENT_DB_DIR="$work/db" ./scripts/db.sh stop; then
        printf 'Database shutdown failed. Preserving verification directory %s\n' "$work" >&2
        exit 1
    fi
    rm -rf -- "$work"
    if (( status == 0 )); then printf '\nAll verification checks passed.\n'; fi
    exit "$status"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
trap 'exit 129' HUP

for private_file in .env .env.local .env.openai; do
    step "Git excludes $private_file" git check-ignore -q -- "$private_file"
done
step "Dependency lock" uv lock --check
step "Locked environment" uv sync --locked
step "Dependency compatibility" uv run --locked uv pip check
step "Lint" uv run --locked ruff check .
step "Formatting" uv run --locked ruff format --check .
step "Strict types" uv run --locked mypy src tests evaluation/live.py
step "Loopback access" uv run --locked python -c '
import socket
with socket.socket() as probe:
    probe.bind(("127.0.0.1", 0))
'

step "Locked frontend install" npm --prefix console ci --no-audit --no-fund --ignore-scripts
step "TypeScript and production bundle" npm --prefix console run build
export INCIDENT_DB_DIR="$work/db"
export INCIDENT_TEST_DB=1
step "Isolated PostgreSQL and migrations" ./scripts/db.sh start

# One full collection includes the S02 loopback tests and their subprocess coverage.
# The lab fixture normally owns shutdown. The EXIT trap covers interrupted runs.
printf '\n==> Unit, API, distributed HTTP, browser and offline evaluation tests with coverage\n'
COVERAGE_FILE="$work/.coverage" setsid uv run --locked pytest -v --capture=tee-sys \
    --basetemp="$work/pytest" --cov=incident_intelligence --cov-report=term-missing &
test_group=$!
wait "$test_group"
if kill -0 -- "-$test_group" 2>/dev/null; then
    printf 'Test processes survived normal teardown\n' >&2
    exit 1
fi
test_group=

# Add named checks here as approved components become executable.
step "Staged whitespace" git diff --cached --check
step "Unstaged whitespace" git diff --check
