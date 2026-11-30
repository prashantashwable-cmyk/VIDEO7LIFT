# -*- coding: utf-8 -*-
"""Scene 05 — Vinayak's office, rainy evening. Realistic characters (MPFB2) with Marathi lip-sync.

Swati, across the desk, asks what worries him most. He names his fears: delay, no answers once he has paid,
no one accountable if the lift fails. She shows him his own building's record on her phone (insert), and he
says what he has understood: he should not have to keep asking anyone about his money, his work, his building.

Shots: A two-shot over Swati's shoulder · B close on Vinayak · C insert on the phone on the desk · D close on Vinayak.
"""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
sys.path.insert(0, HERE)
import aiec3d as A  # noqa: E402
from aiec3d import key  # noqa: E402
import s02_office  # noqa: E402  (same office set)

UI = os.path.join(A.ASSETS, "ui")
FRAMES = 732                      # 30.5 s
SHOT_B, SHOT_C, SHOT_D = 96, 436, 506


def build_people(c, lipsync):
    vin = A.real_person("Vinayak", c, loc=(0, 1.36, 0.0))
    sw = A.real_person("Swati", c, loc=(0.42, -0.22, 0.0), rot_z=math.radians(180))
    for p in (vin, sw):
        base = dict(A.SEATED)
        base.update({"upperarm01.L": (-20, 0, -42), "upperarm01.R": (-20, 0, 42),
                     "lowerarm01.L": (-55, 0, 0), "lowerarm01.R": (-55, 0, 0)})
        A.pose(p, 1, base)
    # seated height: MPFB stands on the floor, so lower the root by the thigh drop onto the chair
    vin["root"].location.z = -0.40
    sw["root"].location.z = -0.43
    # Vinayak: looks at Swati, then down while he lists his fears, up again at the end
    A.pose(vin, 1, {"neck01": (8, 0, -6), "head": (6, 0, 0)})
    A.pose(vin, SHOT_B + 10, {"neck01": (14, 0, -8), "head": (10, 0, 0)})
    A.pose(vin, SHOT_B + 150, {"neck01": (4, 0, 4), "head": (2, 0, 0)})
    A.pose(vin, SHOT_C - 10, {"neck01": (18, 0, -12), "head": (14, 0, 0)})     # looking at the phone
    A.pose(vin, SHOT_D + 20, {"neck01": (2, 0, -4), "head": (-2, 0, 0)})
    A.pose(vin, FRAMES, {"neck01": (0, 0, -6), "head": (-4, 0, 0)})
    A.pose(sw, 1, {"neck01": (-4, 0, 4), "head": (-2, 0, 0)})
    A.pose(sw, SHOT_C - 20, {"neck01": (12, 0, 6), "head": (8, 0, 0)})
    A.pose(sw, FRAMES, {"neck01": (-2, 0, 2), "head": (0, 0, 0)})
    people = {"Vinayak": vin, "Swati": sw}
    for item in lipsync:
        A.apply_visemes(people[item["speaker"]], item["cues"], item["start"])
    return vin, sw


def main(argv):
    args = A.scene_args(argv)
    A.new_scene(args.frames or FRAMES)
    A.build_materials()
    cr, cp, cc = A.coll("Room"), A.coll("People"), A.coll("Camera")
    s02_office.build_room(cr)
    for ob in list(cr.objects):              # Swati sits in the visitor chair; drop s02's second chair position
        if ob.name.startswith("VisitorChair"):
            ob.location.x = 0.42
            ob.location.y = -0.22
    # lying face-up on the desk, turned so it reads the right way up for Vinayak
    phone_root = A.phone("ShowPhone", [(os.path.join(UI, "app_status.png"), 1)], cr, loc=(0.26, 0.36, 0.77),
                         rot=(math.radians(90), 0, math.radians(8)), emit=2.4)
    vin, sw = build_people(cp, A.load_lipsync(args.lipsync))
    # cameras: A over Swati's shoulder, B and D close on Vinayak, C squared to the phone screen
    head_v = vin["rig"].pose.bones["head"]
    cam_a, _ = A.keyed_camera(cc, [(1, (0.95, -1.25, 1.32), (0.05, 1.2, 1.12), 32),
                                   (SHOT_B, (0.85, -1.05, 1.3), (0.05, 1.2, 1.12), 34)], fstop=4.0, name="CAM_A")
    cam_b, _ = A.keyed_camera(cc, [(SHOT_B, (-0.30, 0.10, 1.22), (0.0, 1.36, 1.14), 50),
                                   (SHOT_C, (-0.24, 0.30, 1.2), (0.0, 1.36, 1.14), 58)], fstop=2.8, name="CAM_B")
    screen = bpy.data.objects["ShowPhone_Screen0"]
    cam_c = A.screen_camera(cc, "CAM_C", screen, SHOT_C, [(SHOT_C, 0.36), (SHOT_D, 0.30)], lens=40)
    cam_d, _ = A.keyed_camera(cc, [(SHOT_D, (0.30, 0.25, 1.24), (0.0, 1.36, 1.15), 55),
                                   (FRAMES, (0.24, 0.42, 1.22), (0.0, 1.36, 1.15), 65)], fstop=2.8, name="CAM_D")
    sc = bpy.context.scene
    for f, cam in ((1, cam_a), (SHOT_B, cam_b), (SHOT_C, cam_c), (SHOT_D, cam_d)):
        sc.timeline_markers.new(cam.name, frame=f).camera = cam
    sc.camera = cam_a
    # rain on the window: a cool, dim evening outside; warm room
    A.light(cr, "RainWindowGlow", "AREA", (-1.35, 2.15, 1.55), 60, size=1.4, color=(0.55, 0.65, 0.9),
            rot=(math.radians(90), 0, 0))
    A.save_and_report(args.save)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
