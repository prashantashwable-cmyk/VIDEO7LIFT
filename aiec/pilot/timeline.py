# -*- coding: utf-8 -*-
"""Synthesize the pilot voices and lock the shot timeline to exactly 180 s @ 24 fps.

  python aiec/pilot/timeline.py          -> aiec/build/pilot/timeline.json

reuse shots keep the length of their rendered frames (A13 is cut to what it needs);
every other shot gets max(min, lead + lines + tail); the finale absorbs the rest.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
from pilot_script import SHOTS, TOTAL_SECONDS, FPS  # noqa: E402
from voice import synthesize  # noqa: E402

BUILD = os.path.join(ROOT, "aiec", "build", "pilot")
TAIL = 0.45


def frames_in(d):
    d = os.path.join(ROOT, d)
    return len([f for f in os.listdir(d) if f.startswith("f_") and f.endswith(".jpg")]) if os.path.isdir(d) else 0


def main():
    all_lines = [ln for s in SHOTS for ln in s.get("lines", [])]
    synthesize(all_lines, os.path.join(BUILD, "voice"))

    plan = []
    for s in SHOTS:
        cur = s.get("lead", 0.5)
        placed = []
        for k, ln in enumerate(s.get("lines", [])):
            if "fixed_lines" in s:
                cur = s["fixed_lines"][k]
            placed.append({"who": ln["who"], "text": ln["sub"] or ln["text"], "tts": ln["text"],
                           "src": ln["src"], "ch": ln["ch"], "vo": ln["vo"],
                           "rel": round(cur, 3), "dur": ln["dur"], "wav": os.path.relpath(ln["wav"], ROOT)})
            cur += ln["dur"] + ln["gap"]
        need = max(s.get("min", 0), cur + TAIL if placed else 0)
        n = int(round(need * FPS))
        if s["kind"] == "reuse":
            have = frames_in(s["frames_dir"])
            if not s.get("min"):
                n = have
            if have < n:
                raise SystemExit(f"{s['id']}: needs {n} frames, only {have} rendered")
        plan.append((s, placed, n))

    total = int(round(TOTAL_SECONDS * FPS))
    used = sum(n for _, _, n in plan)
    if used > total:
        raise SystemExit(f"pilot runs long: {used / FPS:.2f}s > {TOTAL_SECONDS}s — trim mins or lines")
    s, placed, n = plan[-1]
    plan[-1] = (s, placed, n + total - used)  # finale absorbs the remainder

    shots, frame = [], 0
    for s, placed, n in plan:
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
        speech = sum(l["dur"] for l in s["lines"])
        print(f"{s['id']:<20} {s['kind']:<5} {s['start']:7.2f}s {s['dur']:6.2f}s {s['frames']:5d}f  speech {speech:5.2f}s")
    print("total", frame, "frames =", frame / FPS, "s;  finale extra", round((total - used) / FPS, 2), "s")


if __name__ == "__main__":
    main()
