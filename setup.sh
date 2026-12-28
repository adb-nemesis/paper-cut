#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WITH_TTS=0
SKIP_SKILL=0
for arg in "$@"; do
  case "$arg" in
    --with-tts) WITH_TTS=1 ;;
    --skip-skill) SKIP_SKILL=1 ;;
    -h|--help)
      echo "Usage: ./setup.sh [--with-tts] [--skip-skill]"
      echo "  --with-tts    Also create .venv-tts with Apple Silicon MLX Qwen3-TTS + mlx-whisper"
      echo "  --skip-skill  Do not install SKILL.md into ~/.gemini/config/skills/paper-cut-story"
      exit 0
      ;;
  esac
done

echo "==> Paper-Cut Story Studio setup ($ROOT)"

# 1. Check native deps (ffmpeg + cairo)
missing=()
command -v ffmpeg >/dev/null 2>&1 || missing+=("ffmpeg")
command -v ffprobe >/dev/null 2>&1 || missing+=("ffmpeg")
if [[ "$(uname -s)" == "Darwin" ]]; then
  if [[ ! -f /opt/homebrew/opt/cairo/lib/libcairo.2.dylib && ! -f /usr/local/opt/cairo/lib/libcairo.2.dylib ]]; then
    missing+=("cairo")
  fi
else
  ldconfig -p 2>/dev/null | grep -q libcairo.so || missing+=("libcairo2")
fi
if (( ${#missing[@]} > 0 )); then
  echo "[!] Missing system packages: ${missing[*]}"
  if [[ "$(uname -s)" == "Darwin" ]]; then
    echo "    Install with:  brew install cairo ffmpeg"
  else
    echo "    Install with:  sudo apt-get install -y libcairo2 ffmpeg"
  fi
  exit 1
fi

# 2. Pick Python >= 3.11
PY_BIN=""
for cand in python3.11 python3.12 python3.13 python3; do
  if command -v "$cand" >/dev/null 2>&1; then
    if "$cand" -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)"; then
      PY_BIN="$cand"; break
    fi
  fi
done
if [[ -z "$PY_BIN" ]]; then
  echo "[!] Python 3.11+ is required (brew install python@3.11)" >&2
  exit 1
fi
echo "==> Using $PY_BIN ($("$PY_BIN" --version))"

pip_install() {
  local venv_py="$1"
  local req="$2"
  if "$venv_py" -m pip --version >/dev/null 2>&1; then
    "$venv_py" -m pip install --upgrade pip -q
    "$venv_py" -m pip install -r "$req" -q
  elif command -v uv >/dev/null 2>&1; then
    uv pip install --python "$venv_py" -r "$req" -q
  else
    "$venv_py" -m ensurepip --upgrade >/dev/null 2>&1
    "$venv_py" -m pip install -r "$req" -q
  fi
}

# 3. Render venv (.venv)
if [[ ! -x "$ROOT/.venv/bin/python3" ]]; then
  echo "==> Creating render virtualenv (.venv)..."
  "$PY_BIN" -m venv "$ROOT/.venv"
fi
echo "==> Installing render dependencies..."
pip_install "$ROOT/.venv/bin/python3" "$ROOT/requirements.txt"

# 4. Optional local TTS + Whisper venv (.venv-tts)
if [[ "$WITH_TTS" -eq 1 ]]; then
  if [[ ! -x "$ROOT/.venv-tts/bin/python3" ]]; then
    echo "==> Creating Apple Silicon MLX TTS virtualenv (.venv-tts)..."
    "$PY_BIN" -m venv "$ROOT/.venv-tts"
  fi
  echo "==> Installing Qwen3-TTS + mlx-whisper dependencies..."
  pip_install "$ROOT/.venv-tts/bin/python3" "$ROOT/requirements-tts.txt"
fi

chmod +x "$ROOT/bin/render.sh" "$ROOT/bin/voice.sh" "$ROOT/setup.sh"

# 5. Install Antigravity skill into ~/.gemini/config/skills/paper-cut-story
if [[ "$SKIP_SKILL" -eq 0 ]]; then
  SKILL_DIR="$HOME/.gemini/config/skills/paper-cut-story"
  mkdir -p "$SKILL_DIR"
  cp "$ROOT/SKILL.md" "$SKILL_DIR/SKILL.md"
  printf '%s\n' "$ROOT" > "$SKILL_DIR/studio_root.txt"
  echo "==> Installed skill -> $SKILL_DIR/SKILL.md (studio_root -> $ROOT)"
fi

# 6. Smoke-test engine against the locked golden frames
echo "==> Running golden-frame regression test..."
"$ROOT/bin/render.sh" "$ROOT/engine/toon_regress.py" | tail -n 3
echo "==> Done! You are ready to create paper-cut stories."
