#!/usr/bin/env bash
# Full render -> repair -> HQ mix -> deliverables.  usage: [SCALE=1 CRF=16 JPEGQ=95] ./finish.sh [chunks=8] [parallel=4]
cd "$(dirname "$0")"
N=${1:-8}; P=${2:-4}; V=build/video.mp4
./render_all.sh "$P" "$N" "$V" || true
./repair_chunks.sh "$N" "$V" 3
TIMELINE=build/timeline_hq.json python3 build_audio.py | tail -1
./make_final.sh "$V" ../out
echo FINISHED
