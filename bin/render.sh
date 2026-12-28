#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY="${PAPER_CUT_RENDER_PYTHON:-$ROOT/.venv/bin/python3}"
if [[ ! -x "$PY" ]]; then
  echo "[paper-cut] Render venv not found at $PY. Run ./setup.sh first." >&2
  exit 1
fi
exec "$PY" "$@"
