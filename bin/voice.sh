#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

find_tts_python() {
  if [[ -n "${PAPER_CUT_TTS_PYTHON:-}" && -x "${PAPER_CUT_TTS_PYTHON}" ]]; then
    echo "$PAPER_CUT_TTS_PYTHON"; return
  fi
  for cand in \
    "$ROOT/.venv-tts/bin/python3" \
    "$ROOT/.venv/bin/python3" \
    "$HOME/Documents/adb/.venv/bin/python3"
  do
    if [[ -x "$cand" ]] && "$cand" -c "import mlx_audio, mlx_whisper" >/dev/null 2>&1; then
      echo "$cand"; return
    fi
  done
  return 1
}

PY="$(find_tts_python || true)"
if [[ -z "$PY" ]]; then
  cat >&2 <<'EOF'
[paper-cut] No Python environment with mlx_audio + mlx_whisper found.
  On Apple Silicon macOS, install the local TTS venv with:
      ./setup.sh --with-tts
  Or point to an existing venv via:
      export PAPER_CUT_TTS_PYTHON=/path/to/.venv/bin/python3
EOF
  exit 1
fi

exec "$PY" "$ROOT/engine/voice_studio.py" "$@"
