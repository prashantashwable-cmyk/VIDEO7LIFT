# -*- coding: utf-8 -*-
"""Scene 03 — Exterior, सह्याद्री निवास, afternoon. Act 1: "एक संधी सापडते".

Nikhil, the field worker, has parked his scooter at the gate (he stops somewhere safe before using
the phone). He photographs the building; the shutter fires; the AIEC app fills in the site record
with GPS and runs the duplicate check. The camera pushes from over his shoulder onto the screen.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import aiec3d as A  # noqa: E402
from aiec3d import M, key  # noqa: E402

UI = os.path.join(A.ASSETS, "ui")
FRAMES = 252
SHUTTER = 58            # photo taken (the app form appears a moment later)


def build_nikhil(c):
    nik, np_ = A.person("Nikhil", c, 1.72, M["shirt_maroon"], M["jeans"], M["skin"], M["hair_black"], M["shoe"],
                        id_card=True)
    nik.location = (-1.0, -9.6, 0.0)
    nik.rotation_euler = (0, 0, math.radians(188))          # facing the building (+Y)
    bag = A.soft_body("Nikhil_Backpack", [((0, 0.17, 0.0), (0.15, 0.08, 0.2))], M["bagpack"], c, 0.012)
    bag.parent = np_["spine"]
    bag.location = (0, 0, 0.36)
    # phone held up in front of the face with the right hand (local -X), left hand steadying it
    key(np_["shoulder-1"], "rotation_euler", 1, (math.radians(-62), -math.radians(14), 0))
    key(np_["elbow-1"], "rotation_euler", 1, (math.radians(-62), 0, math.radians(28)))
    key(np_["shoulder1"], "rotation_euler", 1, (math.radians(-55), math.radians(18), 0))
    key(np_["elbow1"], "rotation_euler", 1, (math.radians(-70), 0, -math.radians(30)))
    th = 0.56 * 1.72 / 1.75
    ph = A.phone("NikPhone", [(os.path.join(UI, "app_camera.png"), 1), (os.path.join(UI, "app_form.png"), SHUTTER + 10)],
                 c, parent=np_["spine"], loc=(-0.02, -0.40, th + 0.10), rot=(math.radians(14), 0, 0), emit=2.6)
    # looks from the building down to the phone after the photo, nods once at the end
    key(np_["neck"], "rotation_euler", 1, (math.radians(-4), 0, 0))
    key(np_["neck"], "rotation_euler", SHUTTER, (math.radians(-2), 0, 0))
    key(np_["neck"], "rotation_euler", SHUTTER + 20, (math.radians(16), 0, math.radians(3)))
    key(np_["neck"], "rotation_euler", 220, (math.radians(18), 0, math.radians(-2)))
    key(np_["neck"], "rotation_euler", 236, (math.radians(10), 0, 0))
    key(np_["neck"], "rotation_euler", FRAMES, (math.radians(16), 0, 0))
    return nik, np_, ph


def main(argv):
    args = A.scene_args(argv)
    A.new_scene(args.frames or FRAMES)
    A.build_materials()
    cb, ce, cp, cc = A.coll("Building"), A.coll("Environment"), A.coll("People"), A.coll("Camera")
    A.build_building(cb)
    A.build_surroundings(ce)
    A.street_trees(ce)
    A.plants(cb)
    A.scooter("NikScooter", (-2.35, -10.3, 0.0), math.radians(-12), ce)
    build_nikhil(cp)
    # over his right shoulder: start wide on Nikhil + building, end close on the phone screen
    screen = bpy.data.objects["NikPhone_Screen1"]
    head = bpy.data.objects["Nikhil_Head"]
    # he faces +Y, so his right shoulder is on world +X
    p_mid, c_mid = A.over_shoulder(head, screen, 150, behind=0.55, side=0.30, up=0.16)
    p_end, c_end = A.over_shoulder(head, screen, FRAMES, behind=0.22, side=0.20, up=0.08)
    bpy.context.scene.frame_set(1)
    cam, _ = A.keyed_camera(cc, [
        (1, (0.6, -13.2, 1.9), (-1.2, -6.0, 2.6), 28),
        (SHUTTER, (0.35, -12.0, 1.85), (-1.0, -7.0, 2.2), 32),
        (150, p_mid, c_mid, 40),
        (FRAMES, p_end, c_end, 50),
    ], fstop=3.2, name="CAM_Main")
    A.save_and_report(args.save)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
