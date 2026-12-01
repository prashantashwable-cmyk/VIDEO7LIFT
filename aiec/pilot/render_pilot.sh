#!/usr/bin/env bash
# Render a sequence's 3D shots in small, restartable chunks (blueprint: no single giant render).
#   bash aiec/pilot/render_pilot.sh [SHOT ...]               (pilot; default: all 3D shots, close-ups first)
#   AIEC_SEQ=ch02 bash aiec/pilot/render_pilot.sh [SHOT ...] (a chapter)
# Env: PY=<python with bpy>  PCT_CU=50  PCT_WIDE=45  CHUNK=30   (a shot's "pct" in the script wins)
# Re-running resumes: render_shot.py skips frames that already exist and pass frame QC.
set -u
HERE="$(cd "$(dirname "$0")/../.." && pwd)"
PY="${PY:-python}"
PCT_CU="${PCT_CU:-50}"; PCT_WIDE="${PCT_WIDE:-45}"; CHUNK="${CHUNK:-30}"
SEQ="${AIEC_SEQ:-pilot}"
B="$HERE/aiec/build/$SEQ"
LOG="$B/render.log"
SHOTS=("$@")
if [ ${#SHOTS[@]} -eq 0 ]; then  # close-ups first, then scenes
  mapfile -t SHOTS < <(python3 -c "
import json; t=json.load(open('$B/timeline.json'))['shots']
print('\n'.join([s['id'] for s in t if s['kind']=='talk'] + [s['id'] for s in t if s['kind']=='scene']))")
fi
frames_of() { python3 -c "import json;print([s['frames'] for s in json.load(open('$B/timeline.json'))['shots'] if s['id']=='$1'][0])"; }
pct_of() { python3 -c "import json;print([s.get('pct','') for s in json.load(open('$B/timeline.json'))['shots'] if s['id']=='$1'][0])"; }
for id in "${SHOTS[@]}"; do
  n=$(frames_of "$id"); pct=$PCT_CU; [[ $id == *LOBBY* ]] && pct=$PCT_WIDE; p=$(pct_of "$id"); [ -n "$p" ] && pct=$p
  out="$B/frames/$id"; mkdir -p "$out"; prev=-1; stalls=0
  while true; do
    "$PY" "$HERE/aiec/blender/render_shot.py" --blend "$B/blend/$id.blend" --shot "$id" --out "$out" \
          --percent "$pct" --chunk "$CHUNK" >> "$LOG" 2>&1
    have=$(ls "$out" 2>/dev/null | grep -c '^f_.*\.jpg$')
    echo "$(date +%H:%M:%S) $id $have/$n" >> "$LOG"
    [ "$have" -ge "$n" ] && { echo "COMPLETE $id" >> "$LOG"; break; }
    [ "$have" -le "$prev" ] && stalls=$((stalls+1)) || stalls=0
    prev=$have
    [ $stalls -gt 3 ] && { echo "STALLED $id at $have/$n" >> "$LOG"; break; }
  done
done
echo "ALLDONE" >> "$LOG"
