#!/usr/bin/env bash
# Mux rendered video + mix with loudness normalisation (-16 LUFS, -1.5 dBTP) and write deliverables.
# usage: ./make_final.sh [video=build/video_4k.mp4] [outdir=../out]
set -e
cd "$(dirname "$0")"
V=${1:-build/video_4k.mp4}; OUT=${2:-../out}; mkdir -p "$OUT"
NAME=ratri_don_vajata_AIEC
# two-pass loudnorm for accurate levels
M=$(ffmpeg -hide_banner -i build/mix.wav -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g() { echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
LN="loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true"
ffmpeg -y -v error -i build/mix.wav -af "$LN" -ar 48000 build/mix_norm.wav
H=$(ffprobe -v error -select_streams v -show_entries stream=height -of csv=p=0 "$V")
if [ "$H" -gt 1920 ]; then
  ffmpeg -y -v error -i "$V" -i build/mix_norm.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart "$OUT/${NAME}_4K_2160x3840.mp4"
fi
if [ "$H" -gt 1920 ]; then
  ffmpeg -y -v error -i "$V" -i build/mix_norm.wav -map 0:v -map 1:a -vf "scale=1080:1920:flags=lanczos" -c:v libx264 -preset slow -crf 16 -profile:v high -pix_fmt yuv420p \
    -c:a aac -b:a 320k -shortest -movflags +faststart "$OUT/${NAME}_1080x1920_HQ.mp4"
else
  ffmpeg -y -v error -i "$V" -i build/mix_norm.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart "$OUT/${NAME}_1080x1920_HQ.mp4"
fi
ffmpeg -y -v error -i "$OUT/${NAME}_1080x1920_HQ.mp4" -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart "$OUT/${NAME}_1080x1920_share.mp4"
ls -la "$OUT"
