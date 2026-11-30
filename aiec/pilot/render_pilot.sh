#!/usr/bin/env bash
# Render the pilot's 3D shots in small, restartable chunks (blueprint: no single giant render).
#   bash aiec/pilot/render_pilot.sh [SHOT ...]        (default: all 3D shots, close-ups first)
# Env: PY=<python with bpy>  PCT_CU=50  PCT_WIDE=45  CHUNK=30
# Re-running resumes: render_shot.py skips frames that already exist and pass frame QC.
set -u
HERE="$(cd "$(dirname "$0")/../.." && pwd)"
PY="${PY:-python}"
PCT_CU="${PCT_CU:-50}"; PCT_WIDE="${PCT_WIDE:-45}"; CHUNK="${CHUNK:-30}"
B="$HERE/aiec/build/pilot"
LOG="$B/render.log"
SHOTS=("$@")
[ ${#SHOTS[@]} -eq 0 ] && SHOTS=(A03_POOJA_CU A06_VIKRAM_CU A10_SANTOSH_CU A12_DESHMUKH_CU A15_RAJESH_AM_CU \
                                 A02_LOBBY_CALL A09_LOBBY_OPEN)
frames_of() { python3 -c "import json;print([s['frames'] for s in json.load(open('$B/timeline.json'))['shots'] if s['id']=='$1'][0])"; }
for id in "${SHOTS[@]}"; do
  n=$(frames_of "$id"); pct=$PCT_CU; [[ $id == *LOBBY* ]] && pct=$PCT_WIDE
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
