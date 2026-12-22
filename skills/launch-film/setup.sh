#!/usr/bin/env bash
# One-time setup: a Python env with the Kokoro voice, and its model files.
# Also needs ffmpeg and Node with Playwright (npm i playwright && npx playwright install chromium).
set -euo pipefail
base=${LAUNCH_FILM_HOME:-$HOME/.cache/launch-film}
mkdir -p "$base/kokoro"
python3 -m venv "$base/venv"
"$base/venv/bin/pip" install -q kokoro-onnx soundfile numpy
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  [ -f "$base/kokoro/$f" ] || curl -fL -o "$base/kokoro/$f" "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f"
done
command -v ffmpeg >/dev/null || echo "Install ffmpeg too."
echo "Voice ready. Run voice scripts with: $base/venv/bin/python"
