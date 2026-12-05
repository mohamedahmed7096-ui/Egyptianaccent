#!/bin/bash
# One-time per session: venv with Chatterbox VC, Whisper and Resemblyzer; then check the Gemini key.
set -e
V="${EGY_VENV:-$HOME/.cache/egy-voice/venv}"
if [ ! -x "$V/bin/python" ] || ! "$V/bin/python" -c "import chatterbox.vc,faster_whisper,resemblyzer" 2>/dev/null; then
  mkdir -p "$(dirname "$V")"
  uv venv -q -p 3.11 "$V"
  VIRTUAL_ENV="$V" uv pip install -q chatterbox-tts "setuptools<81" faster-whisper resemblyzer numpy soundfile
fi
"$V/bin/python" -c "import chatterbox.vc,faster_whisper,resemblyzer; print('venv ok:', '$V')"
code=$(curl -s -o /dev/null -w '%{http_code}' "https://generativelanguage.googleapis.com/v1beta/models?pageSize=1")
if [ "$code" = "200" ]; then echo "gemini ok"; else echo "gemini NOT reachable (HTTP $code): the user must add a network secret on this environment: host generativelanguage.googleapis.com, header x-goog-api-key"; exit 2; fi
