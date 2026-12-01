#!/usr/bin/env bash
# AIEC Elevator OS film — Linux workstation setup (blueprint §7).
#   bash aiec/tools/setup_project.sh [ROOT=~/AIEC_MOVIE]
# Prerequisites: Blender 5.2 LTS+ (or `pip install bpy`), git, python3.11+, ffmpeg, kdenlive, audacity.
set -euo pipefail
ROOT="${1:-$HOME/AIEC_MOVIE}"
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
for f in 00_MASTER_DOCUMENTS 01_SCRIPT_MARATHI 02_CHARACTER_BIBLE 03_CHARACTER_MODELS 04_ENVIRONMENTS \
         05_ELEVATOR_ASSETS 06_ANIMATION 07_CAMERA_SHOTS 08_AUDIO_MALE 09_AUDIO_FEMALE 10_MUSIC_SFX \
         11_RENDER_TEMP 12_RENDER_FINAL 13_SUBTITLES 14_EDIT_PROJECT 15_EXPORT 16_LICENSES_AND_CREDITS; do
  mkdir -p "$ROOT/$f"
done
for t in git python3 ffmpeg blender; do command -v "$t" >/dev/null || echo "WARN: $t not on PATH"; done
python3 -m pip install --user numpy scipy edge-tts fonttools brotli
cp "$REPO/aiec/production/generated/SCREENPLAY_MARATHI.md" "$ROOT/01_SCRIPT_MARATHI/"
cp "$REPO"/aiec/production/generated/manifest.* "$ROOT/00_MASTER_DOCUMENTS/"
cp "$REPO/aiec/production/generated/AIEC_MARATHI_SUBTITLES.srt" "$ROOT/13_SUBTITLES/"
echo "Project ready in $ROOT"
echo "Next: python3 aiec/tools/build_manifest.py --tts && python3 aiec/blender/render_queue.py --project $ROOT --status"
