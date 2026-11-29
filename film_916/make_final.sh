#!/usr/bin/env bash
# Mux rendered video + mix, loudness-normalise for mobile (-16 LUFS), write master + share copies.
set -e
cd "$(dirname "$0")"
OUT=${1:-../out}; mkdir -p "$OUT"
ffmpeg -y -v error -i build/video.mp4 -i build/mix.wav -map 0:v -map 1:a -c:v copy \
  -af "loudnorm=I=-16:TP=-1.5:LRA=11" -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart \
  "$OUT/ratri_don_vajata_AIEC_9x16_master.mp4"
ffmpeg -y -v error -i "$OUT/ratri_don_vajata_AIEC_9x16_master.mp4" -c:v libx264 -preset slow -crf 25 -pix_fmt yuv420p \
  -c:a aac -b:a 128k -movflags +faststart "$OUT/ratri_don_vajata_AIEC_9x16_share.mp4"
ls -la "$OUT"
