# -*- coding: utf-8 -*-
"""3D shots of a sequence (AIEC_SEQ, default pilot): write the dialogue close-up configs
from the timeline and build every 3D shot .blend (one process per shot: bpy is unstable
on long runs).  Talk shots take plate/yaw/camera/pose/expr/look/props inline from the
sequence script (pilot falls back to PLATE_FOR/FRAMING); scene shots are the pilot lobby
or a "recam" (new camera move on an existing set, blender/recam.py).

    python aiec/pilot/shots.py            # configs -> aiec/pilot/shots/*.json, blends -> aiec/build/pilot/blend/
    python aiec/pilot/shots.py --configs  # configs only

Light presets per location; camera/yaw per character so the cut alternates screen
direction (Pooja looks screen-right, Vikram screen-left, ...).
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import seq  # noqa: E402
B = seq.B
PY = sys.executable
WARM = [1.0, 0.8, 0.6]

LOOKS = {  # plate -> lights, colours, world, exposure
    "helpdesk": {"lights": {"key": 9.0, "fill": 1.6, "rim": 18.0, "practical": 6.0},
                 "light_colors": {"key": [0.74, 0.86, 1.0], "rim": [0.55, 0.7, 1.0], "practical": [1.0, 0.66, 0.36]},
                 "plate_strength": 0.9},
    "service": {"lights": {"key": 10.0, "fill": 1.4, "rim": 20.0, "practical": 5.0},
                "light_colors": {"key": [0.7, 0.84, 1.0], "rim": [0.5, 0.75, 1.0], "practical": [1.0, 0.42, 0.32]},
                "plate_strength": 0.9},
    "lobby_doors": {"lights": {"key": 10.0, "fill": 2.6, "rim": 14.0, "practical": 9.0},
                    "light_colors": {"key": WARM, "fill": [1.0, 0.9, 0.8], "rim": [1.0, 0.76, 0.52],
                                     "practical": [0.9, 0.95, 1.0]},
                    "world": [0.02, 0.018, 0.015], "plate_strength": 1.0, "exposure": -0.2},
    "lobby_board": {"lights": {"key": 10.0, "fill": 2.6, "rim": 14.0, "practical": 5.0},
                    "light_colors": {"key": WARM, "fill": [1.0, 0.9, 0.8], "rim": [1.0, 0.76, 0.52],
                                     "practical": [1.0, 0.7, 0.45]},
                    "world": [0.02, 0.018, 0.015], "plate_strength": 1.0, "exposure": -0.2},
    "day_office": {"lights": {"key": 12.0, "fill": 3.5, "rim": 20.0, "practical": 3.0},  # daylight + tube light
                   "light_colors": {"key": [1.0, 0.97, 0.92], "fill": [1.0, 0.88, 0.74], "rim": [0.94, 0.97, 1.0],
                                    "practical": [1.0, 0.78, 0.5]},
                   "world": [0.05, 0.05, 0.05], "plate_strength": 1.0, "exposure": -0.25},
    "warehouse": {"lights": {"key": 11.0, "fill": 2.5, "rim": 16.0, "practical": 4.0},  # cool high-bay light
                  "light_colors": {"key": [0.92, 0.96, 1.0], "fill": [0.8, 0.82, 0.86], "rim": [0.85, 0.9, 1.0],
                                   "practical": [1.0, 0.75, 0.45]},
                  "world": [0.03, 0.03, 0.035], "plate_strength": 1.0, "exposure": -0.2},
    "machine_room": {"lights": {"key": 10.0, "fill": 2.0, "rim": 15.0, "practical": 5.0},  # tube light + panel LEDs
                     "light_colors": {"key": [0.95, 0.98, 1.0], "fill": [0.75, 0.8, 0.85], "rim": [0.8, 0.9, 1.0],
                                      "practical": [0.4, 1.0, 0.55]},
                     "world": [0.03, 0.035, 0.035], "plate_strength": 1.0, "exposure": -0.2},
    "pit": {"lights": {"key": 7.0, "fill": 0.9, "rim": 12.0, "practical": 16.0},  # lift pit: work lamp + amber beacon
            "light_colors": {"key": [1.0, 0.8, 0.56], "fill": [0.7, 0.75, 0.85], "rim": [0.6, 0.72, 0.95],
                             "practical": [1.0, 0.45, 0.06]},
            "world": [0.01, 0.01, 0.012], "plate_strength": 0.9, "exposure": -0.1},
    "md_office": {"lights": {"key": 15.0, "fill": 4.0, "rim": 30.0, "practical": 3.0},
                  "light_colors": {"key": [1.0, 0.96, 0.9], "fill": [1.0, 0.86, 0.7], "rim": [0.96, 0.98, 1.0],
                                   "practical": [1.0, 0.75, 0.5]},
                  "world": [0.05, 0.045, 0.04], "plate_strength": 1.0, "exposure": -0.3},
}
PLATE_FOR = {"A03_POOJA_CU": "helpdesk", "A06_VIKRAM_CU": "service", "A10_SANTOSH_CU": "lobby_doors",
             "A12_DESHMUKH_CU": "lobby_board", "A15_RAJESH_AM_CU": "md_office"}
FRAMING = {  # shot -> yaw, camera
    "A03_POOJA_CU": (16, {"dist_start": 1.22, "dist_end": 1.04, "side": -0.12, "look_drop": -0.1}),
    "A06_VIKRAM_CU": (-15, {"dist_start": 1.45, "dist_end": 1.2, "side": 0.13, "look_drop": -0.12, "lens": 75}),
    "A10_SANTOSH_CU": (-18, {"dist_start": 1.3, "dist_end": 1.08, "side": 0.12, "look_drop": -0.13}),
    "A12_DESHMUKH_CU": (17, {"dist_start": 1.28, "dist_end": 1.06, "side": -0.12, "look_drop": -0.11}),
    "A15_RAJESH_AM_CU": (-10, {"dist_start": 1.4, "dist_end": 1.1, "side": 0.1, "look_drop": -0.11}),
}


def plate_path(name):
    """A plate name -> this sequence's plates/ first, then the pilot's (shared office/lobby plates)."""
    for d in (os.path.join(B, "plates"), os.path.join(ROOT, "aiec", "build", "pilot", "plates")):
        if os.path.exists(os.path.join(d, name + ".png")):
            return os.path.relpath(os.path.join(d, name + ".png"), ROOT)
    raise SystemExit(f"plate {name}.png not found")


def configs():
    tl = json.load(open(os.path.join(B, "timeline.json"), encoding="utf-8"))
    out = []
    cfg_dir = os.path.join(HERE, "shots") if seq.SEQ == "pilot" else os.path.join(ROOT, "aiec", "edit", "shots")
    os.makedirs(cfg_dir, exist_ok=True)
    for s in tl["shots"]:
        if s["kind"] != "talk":
            continue
        plate = PLATE_FOR.get(s["id"]) or s["plate"]  # pilot table first (its script hints are coarser)
        yaw, cam = (s["yaw"], s["camera"]) if "yaw" in s else FRAMING[s["id"]]
        look = dict(LOOKS[s.get("look_preset", plate)])
        look.update(s.get("light_overrides", {}))
        cfg = {"id": s["id"], "character": s["character"], "duration": s["dur"], "yaw": yaw,
               "plate": plate_path(plate), "plate_dist": 3.4,
               "camera": {"lens": 85, "fstop": 2.0, **cam}, "samples": 8, "seed": len(s["id"]),
               "out_dir": os.path.relpath(os.path.join(B, "blend"), ROOT),
               "lines": [{"wav": l["wav"], "text": l["text"], "tts": l["tts"], "start": l["rel"]}
                         for l in s["lines"] if not l.get("vo")],
               "mirror_lights": yaw > 0, **look}
        for k in ("pose", "expr", "look", "props", "practical_strobe"):
            if k in s:
                cfg[k] = s[k]
        p = os.path.join(cfg_dir, s["id"] + ".json")
        json.dump(cfg, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        out.append(p)
    return tl, out


def main():
    tl, cfgs = configs()
    print("configs", len(cfgs))
    if "--configs" in sys.argv:
        return
    for p in cfgs:
        r = subprocess.run([PY, os.path.join(ROOT, "aiec", "characters", "talk_shot.py"), "--config", p],
                           capture_output=True, text=True)
        print(os.path.basename(p), "OK" if r.returncode == 0 else "FAIL\n" + r.stderr[-1500:])
    for sh in tl["shots"]:
        if sh["kind"] != "scene":
            continue
        if "recam" in sh:  # new camera move on an existing set
            rc = sh["recam"]
            cmd = [PY, os.path.join(ROOT, "aiec", "blender", "recam.py"), "--blend", os.path.join(ROOT, rc["blend"]),
                   "--out", os.path.join(B, "blend", sh["id"] + ".blend")]
            for k, v in rc.items():
                if k != "blend":
                    val = ",".join(map(str, v)) if isinstance(v, (list, tuple)) else str(v)
                    cmd.append(f"--{k.replace('_', '-')}={val}")  # '=' form: values may start with '-'
            cmd.append(f"--frames={sh['frames']}")
        else:  # pilot lobby set
            cmd = [PY, os.path.join(HERE, "lobby.py"), "--shot", sh["id"]]
        r = subprocess.run(cmd, capture_output=True, text=True)
        print(sh["id"], "OK" if r.returncode == 0 else "FAIL\n" + r.stderr[-1500:])


if __name__ == "__main__":
    main()
