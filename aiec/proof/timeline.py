# -*- coding: utf-8 -*-
"""Synthesize proof voices and lock the shot timeline to exactly 60 s @ 24 fps.

  python aiec/proof/timeline.py        -> aiec/build/proof/timeline.json
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
from proof_script import SHOTS, TOTAL_SECONDS, FPS  # noqa: E402
from voice import synthesize  # noqa: E402

BUILD = os.path.join(HERE, "..", "build", "proof")


def main():
    all_lines = [ln for s in SHOTS for ln in s.get("lines", [])]
    synthesize(all_lines, os.path.join(BUILD, "voice"))

    total_frames = int(round(TOTAL_SECONDS * FPS))
    shots, frame = [], 0
    for i, s in enumerate(SHOTS):
        cur = s.get("lead", 0.5)
        placed = []
        for ln in s.get("lines", []):
            placed.append({"who": ln["who"], "text": ln["sub"] or ln["text"], "src": ln["src"],
                           "rel": round(cur, 3), "dur": ln["dur"], "wav": ln["wav"]})
            cur += ln["dur"] + ln["gap"]
        need = max(s["min"], cur + 0.3)
        n = int(round(need * FPS))
        if i == len(SHOTS) - 1:  # last shot absorbs the remainder so the cut is exactly 60 s
            n = total_frames - frame
            if n < int(round(need * FPS)) - 2:
                raise SystemExit(f"Proof runs long: need {frame / FPS + need:.2f}s > {TOTAL_SECONDS}s — trim lines")
        shots.append({**{k: v for k, v in s.items() if k != "lines"}, "frame_start": frame, "frames": n,
                      "start": round(frame / FPS, 3), "dur": round(n / FPS, 3),
                      "lines": [{**p, "start": round(frame / FPS + p["rel"], 3),
                                 "end": round(frame / FPS + p["rel"] + p["dur"], 3)} for p in placed]})
        frame += n
    tl = {"fps": FPS, "width": 1080, "height": 1920, "frames": frame, "total": frame / FPS, "shots": shots}
    os.makedirs(BUILD, exist_ok=True)
    with open(os.path.join(BUILD, "timeline.json"), "w", encoding="utf8") as f:
        json.dump(tl, f, ensure_ascii=False, indent=1)
    for s in shots:
        print(f"{s['id']:<22} {s['start']:6.2f}s  {s['dur']:5.2f}s  {s['frames']:4d}f  lines={len(s['lines'])}")
    print("total", frame, "frames =", frame / FPS, "s")


if __name__ == "__main__":
    main()
