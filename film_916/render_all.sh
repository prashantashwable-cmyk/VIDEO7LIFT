#!/usr/bin/env bash
# Renders the whole film in parallel chunks, then concatenates.  usage: ./render_all.sh [parallel=4] [chunks=8]
set -e
cd "$(dirname "$0")"
P=${1:-4}; N=${2:-8}
TOTAL=$(python3 -c "import json,math;print(math.ceil(json.load(open('build/timeline.json'))['total']*24))")
mkdir -p build/chunks; rm -f build/chunks/c_*.mp4
seq 0 $((N-1)) | xargs -P "$P" -I{} bash -c "a=\$(( {} * $TOTAL / $N )); b=\$(( ({} + 1) * $TOTAL / $N )); node capture.js video \$a \$b build/chunks/c_\$(printf %02d {}).mp4 2>&1 | grep -v '^page:'"
ls build/chunks/c_*.mp4 | sed "s#^#file '$(pwd)/#; s#\$#'#" > build/chunks/list.txt
ffmpeg -y -v error -f concat -safe 0 -i build/chunks/list.txt -c copy build/video.mp4
echo "video done: $(ffprobe -v error -show_entries format=duration -of csv=p=0 build/video.mp4)s"
