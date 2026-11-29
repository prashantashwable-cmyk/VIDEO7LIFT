#!/usr/bin/env bash
# Verify every chunk has exactly the expected number of frames; re-render broken ones; re-concat.
# usage: [SCALE=2 CRF=15 JPEGQ=97] ./repair_chunks.sh [chunks=16] [out=build/video_4k.mp4] [parallel=3]
set -e
cd "$(dirname "$0")"
N=${1:-16}; OUTV=${2:-build/video_4k.mp4}; P=${3:-3}
TOTAL=$(python3 -c "import json,math;print(math.ceil(json.load(open('build/timeline.json'))['total']*24))")
BAD=()
for i in $(seq 0 $((N-1))); do
  a=$(( i * TOTAL / N )); b=$(( (i + 1) * TOTAL / N )); f=$(printf build/chunks/c_%02d.mp4 $i)
  got=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 "$f" 2>/dev/null || echo 0)
  [ "$got" = "$((b - a))" ] || { echo "chunk $i: $got/$((b - a)) frames -> re-render"; BAD+=("$i"); }
done
if [ ${#BAD[@]} -gt 0 ]; then
  printf "%s\n" "${BAD[@]}" | xargs -P "$P" -I{} bash -c "a=\$(( {} * $TOTAL / $N )); b=\$(( ({} + 1) * $TOTAL / $N )); node capture.js video \$a \$b build/chunks/c_\$(printf %02d {}).mp4 2>&1 | grep -v '^page:'"
  exec "$0" "$@"
fi
ls build/chunks/c_*.mp4 | sed "s#^#file '$(pwd)/#; s#\$#'#" > build/chunks/list.txt
ffmpeg -y -v error -f concat -safe 0 -i build/chunks/list.txt -c copy "$OUTV"
echo "all $N chunks OK -> $OUTV $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 "$OUTV") frames (expected $TOTAL)"
