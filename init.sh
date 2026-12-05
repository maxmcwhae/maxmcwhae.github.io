#!/usr/bin/env bash
# init.sh — idempotent project setup (core.md §1). Safe to re-run.
set -euo pipefail
cd "$(dirname "$0")"

command -v uv >/dev/null 2>&1 || {
    echo "init: uv not found; install it first (macOS: brew install uv)" >&2
    exit 1
}
uv sync --frozen

if [ -d "/Applications/Google Chrome.app" ] || command -v google-chrome >/dev/null 2>&1; then
    echo "init: browser tests will drive the installed Google Chrome"
else
    uv run --frozen playwright install chromium
fi
echo "init: ok"
