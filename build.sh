#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

if ! command -v uv >/dev/null 2>&1; then
    echo "uv is required. Install uv, then run bash build.sh again." >&2
    exit 1
fi

uv sync --frozen --inexact
uv pip install --python .venv/bin/python pyinstaller
uv run --no-sync python tools/build_binary.py
