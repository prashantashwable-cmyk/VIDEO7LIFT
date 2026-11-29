#!/usr/bin/env bash
# wait for the 4K render, repair chunks, build the HQ mix, and write the deliverables
cd "$(dirname "$0")"
while pgrep -f render_all.sh >/dev/null; do sleep 20; done
SCALE=2 CRF=15 JPEGQ=97 ./repair_chunks.sh 16 build/video_4k.mp4 3
TIMELINE=build/timeline_hq.json python3 build_audio.py | tail -1
./make_final.sh build/video_4k.mp4 ../out
echo FINISHED
