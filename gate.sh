#!/usr/bin/env bash
# gate.sh — the project's gate (core.md §1).
#   --fast  ruff format check, ruff lint, manage.py check, makemigrations --check, unit tests
#   --full  fast + freeze to _site/ + browser tests against that exact export
# One line per step: "ok <step>" or "ERROR <step> <log>"; stops at the first red.
# Ends with "ALL GREEN" (exit 0) or "FAILED: <steps>" (exit 1). Logs: artifacts/gate/.
set -uo pipefail
cd "$(dirname "$0")"

mode="${1:---fast}"
case "$mode" in
    --fast | --full) ;;
    *) echo "usage: ./gate.sh --fast|--full" >&2; exit 2 ;;
esac

logs=artifacts/gate
mkdir -p "$logs"
failed=()

step() {
    local name="$1"
    shift
    if "$@" >"$logs/$name.log" 2>&1; then
        echo "ok    $name"
    else
        echo "ERROR $name $logs/$name.log"
        tail -n 20 "$logs/$name.log" | sed 's/^/      /'
        failed+=("$name")
        return 1
    fi
}

run() { uv run --frozen "$@"; }

chrome_channel() {
    if [ -d "/Applications/Google Chrome.app" ] || command -v google-chrome >/dev/null 2>&1; then
        echo "--browser-channel=chrome"
    fi
}

fast() {
    step format run ruff format --check . &&
        step lint run ruff check . &&
        step django-check run python manage.py check &&
        step migrations run python manage.py makemigrations --check --dry-run &&
        step tests run pytest -x -q --tb=short -m "not browser"
}

full() {
    fast &&
        step freeze run python manage.py freeze --out _site &&
        step browser env FROZEN_SITE_DIR="$PWD/_site" \
            uv run --frozen pytest -x -q --tb=short -m browser $(chrome_channel)
}

if [ "$mode" = "--fast" ]; then fast; else full; fi

if [ ${#failed[@]} -eq 0 ]; then
    echo "ALL GREEN"
else
    echo "FAILED: ${failed[*]}"
    exit 1
fi
