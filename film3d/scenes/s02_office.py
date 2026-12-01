# -*- coding: utf-8 -*-
"""Scene 02 — Interior, Vinayak's office, afternoon.

Three notebooks lie open on his desk (phone numbers, rough prices, dates; "परत फोन करायचा" circled).
He says what he really wants, calls a friend on speaker — "who will do the lift work with trust?" —
and hears "talk to AIEC". Over his shoulder we see the AIEC contact arrive on his phone.

Shot A: slow push-in from the front-left; shot B (last ~2.6 s): over the right shoulder onto the phone.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import aiec3d as A  # noqa: E402
from aiec3d import M, key  # noqa: E402

UI = os.path.join(A.ASSETS, "ui")
FRAMES = 360
CUT = 300               # shot B starts here


def build_room(c):
    A.room(c, 5.0, 4.6, 3.0, "wall_office", "floor_tile",
           window={"wall": "back", "centre": -1.35, "width": 1.5, "height": 1.45, "sill": 0.85})
    A.desk(c, (0, 0.7, 0), w=1.7, d=0.85)
    A.chair(c, "BossChair", (0, 1.38, 0))
    A.chair(c, "VisitorChair", (0.55, -0.15, 0), rot_z=math.radians(180), back_h=0.45)
    A.shelf(c, (2.28, 1.2, 0), rot_z=math.radians(90))
    A.ceiling_fan(c, (0, 0.6, 3.0))
    A.potted_plant(c, "Plant", (-2.1, 1.9, 0), 0.7)
    # wall: the building he is selling, and the calendar with the promised month
    A.picture("Wall_Photo", os.path.join(UI, "photo_sahyadri.jpg"), 0.9, 0.675, c, loc=(0.55, 2.245, 1.85), rough=0.3)
    A.box("Wall_PhotoFrame", (0.98, 0.03, 0.755), (0.55, 2.28, 1.85), M["wood"], c)
    A.picture("Calendar", os.path.join(UI, "calendar.png"), 0.42, 0.56, c, loc=(1.55, 2.27, 1.7), rough=0.8)
    # desk top: the building plan, three open notebooks, a tea glass
    top = 0.76
    plan = A.box("Plan", (0.6, 0.42, 0.003), (0.35, 0.82, top + 0.002), M["plan_blue"], c)
    plan.rotation_euler = (0, 0, math.radians(6))
    A.notebook(c, "NB_Numbers", (-0.42, 0.52, top), os.path.join(UI, "nb_numbers.png"), rot_z=math.radians(-8), w=0.16, h=0.23)
    A.notebook(c, "NB_Costs", (0.02, 0.45, top + 0.012), os.path.join(UI, "nb_costs.png"), rot_z=math.radians(5), w=0.16, h=0.23)
    A.notebook(c, "NB_Dates", (0.5, 0.48, top), os.path.join(UI, "nb_dates.png"), rot_z=math.radians(12), w=0.16, h=0.23)
    A.cone("TeaGlass", 0.03, 0.035, 0.09, (-0.68, 0.85, top + 0.045), M["glass"], c, seg=14)
    # soft fill so the room reads beyond the sun patch
    A.light(c, "Fill_Ceiling", "AREA", (0.3, 0.2, 2.9), 180, size=2.2, color=(1.0, 0.93, 0.82))
    A.light(c, "Fill_Front", "AREA", (-0.8, -2.0, 2.0), 90, size=1.5, color=(1.0, 0.95, 0.9),
            rot=(math.radians(60), 0, math.radians(-20)))


def build_vinayak(c):
    vin, vp = A.person("Vinayak", c, 1.76, M["shirt_blue"], M["trouser"], M["skin"], M["hair_black"], M["shoe"],
                       moustache="moustache_black", pose="sit")
    vin.location = (0, 1.32, 0)
    sp = vp["spine"]
    # hands resting on the notebooks, then his right hand (local -X) brings the phone up on speaker
    for side in (-1, 1):
        key(vp[f"shoulder{side}"], "rotation_euler", 1, (math.radians(-38), side * math.radians(10), 0))
        key(vp[f"elbow{side}"], "rotation_euler", 1, (math.radians(-55), 0, 0))
    key(vp["shoulder1"], "rotation_euler", CUT, (math.radians(-38), math.radians(10), 0))
    key(vp["shoulder-1"], "rotation_euler", 118, (math.radians(-38), -math.radians(10), 0))
    key(vp["shoulder-1"], "rotation_euler", 136, (math.radians(-40), -math.radians(22), 0))
    key(vp["elbow-1"], "rotation_euler", 118, (math.radians(-55), 0, 0))
    key(vp["elbow-1"], "rotation_euler", 136, (math.radians(-118), 0, math.radians(18)))
    key(vp["shoulder-1"], "rotation_euler", CUT, (math.radians(-40), -math.radians(22), 0))
    key(vp["elbow-1"], "rotation_euler", CUT, (math.radians(-118), 0, math.radians(18)))
    A.phone("VinPhone", [(os.path.join(UI, "phone_call.png"), 1), (os.path.join(UI, "phone_share.png"), CUT + 6)],
            c, parent=vp["hand-1"], loc=(0.0, -0.035, -0.05), rot=(math.radians(-95), 0, math.radians(-12)), flip=True)
    # head: down at the notebooks while he talks to himself, up for the call, a tired look at the end
    key(vp["neck"], "rotation_euler", 1, (math.radians(24), 0, math.radians(-6)))
    key(vp["neck"], "rotation_euler", 100, (math.radians(20), 0, math.radians(5)))
    key(vp["neck"], "rotation_euler", 136, (math.radians(6), 0, math.radians(-14)))
    key(vp["neck"], "rotation_euler", 230, (math.radians(10), 0, math.radians(-18)))
    key(vp["neck"], "rotation_euler", 290, (math.radians(-4), 0, math.radians(-4)))
    key(sp, "rotation_euler", 1, (math.radians(10), 0, 0))
    key(sp, "rotation_euler", 136, (math.radians(4), 0, 0))
    key(sp, "rotation_euler", 290, (math.radians(-2), 0, 0))
    return vin, vp


def build_cameras(c, vp):
    cam_a, _ = A.keyed_camera(c, [
        (1, (-1.55, -2.55, 1.55), (0.0, 0.75, 1.05), 28),
        (150, (-1.15, -1.7, 1.45), (0.0, 1.0, 1.15), 32),
        (CUT, (-0.75, -0.95, 1.38), (-0.05, 1.15, 1.25), 38),
    ], fstop=4.0, name="CAM_A")
    screen = bpy.data.objects["VinPhone_Screen1"]
    cam_b = A.screen_camera(c, "CAM_B", screen, CUT + 4, [(CUT, 0.40), (FRAMES, 0.33)], lens=42)
    bpy.context.scene.frame_set(1)
    sc = bpy.context.scene
    m = sc.timeline_markers.new("A", frame=1)
    m.camera = cam_a
    m = sc.timeline_markers.new("B", frame=CUT)
    m.camera = cam_b
    sc.camera = cam_a


def main(argv):
    args = A.scene_args(argv)
    A.new_scene(args.frames or FRAMES)
    A.build_materials()
    cr, cp, cc = A.coll("Room"), A.coll("People"), A.coll("Camera")
    build_room(cr)
    _, vp = build_vinayak(cp)
    build_cameras(cc, vp)
    A.save_and_report(args.save)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
