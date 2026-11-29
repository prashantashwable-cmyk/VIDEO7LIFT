"""Shared timeline: turns script/shots.json + measured VO durations into
absolute shot and voice-line times. Every other stage imports this."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEAD = 0.22        # silence before the first line of a shot
LEAD_AFTER_DIP = 0.55
GAP = 0.24         # between lines inside a shot
TAIL = 0.36        # after the last line
MIN_VO = 2.6       # minimum length of a shot that has voice
MIN_SILENT = 3.4   # minimum length of a shot without voice
DISSOLVE = 0.45    # default visual cross-dissolve
DIP = 0.9          # dip-to-black total length (half out, half in)


def load():
    data = json.load(open(ROOT / "script/shots.json"))
    chars = json.load(open(ROOT / "script/characters.json"))
    durs = json.load(open(ROOT / "assets/audio/vo/durations.json"))
    return data, chars, durs


def build(data=None, chars=None, durs=None):
    if data is None:
        data, chars, durs = load()
    t = 0.0
    shots, lines = [], []
    for s in data["shots"]:
        tr = s.get("tr", "dissolve")
        lead = LEAD_AFTER_DIP if tr in ("dip", "fade") else LEAD
        vo = s.get("vo", [])
        cur = t + lead
        sl = []
        for i, v in enumerate(vo):
            d = durs[f"{s['id']}_{i}"]
            opt = v[2] if len(v) > 2 else {}
            ln = {"shot": s["id"], "i": i, "spk": v[0], "text": v[1], "start": round(cur, 3),
                  "dur": d, "end": round(cur + d, 3),
                  "wav": str(ROOT / f"assets/audio/vo/{s['id']}_{i}.wav"),
                  "name": chars["characters"][v[0]]["name"], "truth": bool(s.get("truth")) and v[0] != "N",
                  "nosub": bool(s.get("nosub")), "phone": opt.get("fx") == "phone"}
            sl.append(ln)
            cur += d + GAP
        if vo:
            body = (cur - GAP) - t + s.get("tail", TAIL)
            dur = max(s.get("min", MIN_VO), body)
        else:
            dur = s.get("min", MIN_SILENT)
        shots.append({**s, "start": round(t, 3), "dur": round(dur, 3), "end": round(t + dur, 3), "tr": tr,
                      "lines": sl})
        lines += sl
        t += dur
    return {"shots": shots, "lines": lines, "total": round(t, 3), "fps": data["fps"],
            "w": data["w"], "h": data["h"], "parts": data["parts"], "title": data["title"]}


if __name__ == "__main__":
    tl = build()
    print(f"total {tl['total']:.1f}s = {tl['total']/60:.2f} min, {len(tl['shots'])} shots, {len(tl['lines'])} lines")
    ids = {s["id"]: s for s in tl["shots"]}
    for p in tl["parts"]:
        a, b = ids[p["from"]]["start"], ids[p["to"]]["end"]
        print(f"part {p['n']} {p['name']}: {a:7.1f} → {b:7.1f}  ({(b-a)/60:.2f} min)")
