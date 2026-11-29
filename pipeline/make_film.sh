#!/usr/bin/env bash
# Rebuild everything from script/ + assets/ into output/.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 pipeline/tts.py            # Marathi VO (cached in assets/audio/vo/raw)
python3 pipeline/score.py          # original score + SFX -> build/audio
python3 pipeline/overlays.py       # cards -> build/overlays
python3 pipeline/render.py         # picture -> build/video/picture.mp4
python3 pipeline/build.py          # subtitles, mix, full film, 5 parts, 720p delivery copy -> output/
