#!/usr/bin/env bash
#
# Thin shim: forwards to the Python CLI (python3 -m llm_forge.cli).
# The bash implementation moved to src/llm_forge/ — see pyproject.toml.

set -euo pipefail

SOURCE="${BASH_SOURCE[0]}"
while [[ -L "$SOURCE" ]]; do
    SCRIPT_DIR="$(cd "$(dirname "$SOURCE")" && pwd)"
    SOURCE="$(readlink "$SOURCE")"
    [[ "$SOURCE" != /* ]] && SOURCE="$SCRIPT_DIR/$SOURCE"
done
SCRIPT_DIR="$(cd "$(dirname "$SOURCE")" && pwd)"

exec env PYTHONPATH="$SCRIPT_DIR/src:${PYTHONPATH:-}" python3 -m llm_forge.cli "$@"
