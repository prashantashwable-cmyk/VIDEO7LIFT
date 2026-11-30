# -*- coding: utf-8 -*-
"""Scene 04 — Interior, AIEC office, evening (blue hour outside).

Swati opens the new record: Nikhil's photos, the site details, the contact, all in one place. The
camera starts on her monitor, pulls back and arcs round as she picks up her phone to call Nikhil.
Over it, Vinayak: "what I said no longer depends on someone's memory".
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import aiec3d as A  # noqa: E402
from aiec3d import M, key  # noqa: E402

UI = os.path.join(A.ASSETS, "ui")
FRAMES = 312


def build_room(c):
    A.room(c, 5.6, 5.0, 3.0, "wall_aiec", "floor_tile",
           window={"wall": "back", "centre": -0.2, "width": 2.6, "height": 1.6, "sill": 0.8})
    A.desk(c, (-0.2, 1.25, 0), w=1.8, d=0.8, top="wood_light")
    A.chair(c, "SwatiChair", (-0.2, 0.42, 0), rot_z=math.radians(180))
    A.shelf(c, (-2.62, 0.6, 0), rot_z=math.radians(-90))
    A.potted_plant(c, "Plant1", (2.2, 2.1, 0), 0.8)
    A.potted_plant(c, "Plant2", (-2.3, 2.15, 0), 0.6)
    # AIEC on the right wall, accent stripe
    A.picture("AIEC_Logo", os.path.join(UI, "aiec_logo.png"), 1.9, 0.62, c, loc=(2.78, 0.3, 1.95),
              rot=(math.radians(90), 0, math.radians(90)), rough=0.4, emit=0.4)
    A.box("AccentStripe", (0.02, 4.6, 0.12), (2.79, 0.0, 1.32), M["accent_aiec"], c)
    # desk: monitor showing the record, keyboard, lamp, files
    top = 0.76
    stand = A.box("Monitor_Stand", (0.06, 0.06, 0.32), (-0.2, 1.45, top + 0.16), M["metal_dark"], c)
    body = A.box("Monitor_Body", (0.86, 0.035, 0.53), (-0.2, 1.45, top + 0.52), M["metal_dark"], c)
    A.picture("Monitor_Screen", os.path.join(UI, "monitor_record.png"), 0.82, 0.5125, c, emit=2.2,
              loc=(-0.2, 1.43, top + 0.52), rough=0.2)
    A.box("Keyboard", (0.44, 0.15, 0.02), (-0.2, 1.0, top + 0.01), M["metal_dark"], c)
    A.desk_lamp(c, (0.48, 1.35, top), energy=18.0, rot_z=math.radians(200))
    A.box("Files", (0.24, 0.32, 0.12), (-0.86, 1.3, top + 0.06), M["file_blue"], c)
    # ceiling panels and the evening city through the window
    for x in (-1.2, 1.2):
        A.box(f"Panel{x}", (0.6, 0.6, 0.02), (x, 0.6, 2.99), M["panel_light"], c)
        A.light(c, f"PanelLight{x}", "AREA", (x, 0.6, 2.95), 120, size=0.6, color=(1.0, 0.95, 0.88))
    A.light(c, "Fill_Front", "AREA", (1.2, -2.2, 2.1), 60, size=1.5, color=(0.9, 0.93, 1.0),
            rot=(math.radians(65), 0, math.radians(30)))
    skyline(c)


def skyline(c):
    """Distant buildings with lit windows, seen through the window at dusk."""
    b = A.Batch()
    for i in range(14):
        x0 = -40 + i * 6 + A.rnd.uniform(-1, 1)
        h = A.rnd.uniform(9, 30)
        y0 = A.rnd.uniform(28, 45)
        b.box("n2", x0, y0, -2, x0 + A.rnd.uniform(3.5, 5.5), y0 + 6, h)
        for f in range(1, int(h / 3)):
            for k in range(3):
                if A.rnd.random() < 0.45:
                    wx = x0 + 0.6 + k * 1.4
                    b.box("warm_room", wx, y0 - 0.05, f * 3 + 0.8, wx + 0.8, y0, f * 3 + 1.9)
    b.flush("Skyline", c)


def build_swati(c):
    sw, sp = A.person("Swati", c, 1.62, M["salwar_teal"], M["leggings"], M["skin"], M["hair_black"], M["chappal"],
                      kurta=True, pose="sit", hair_style="bun", bindi=True, id_card=True, width=0.9)
    sw.location = (-0.2, 0.46, 0)
    sw.rotation_euler = (0, 0, math.radians(180))        # facing the monitor (+Y)
    # hands on the desk / mouse, then the right hand (local -X) lifts the phone to call Nikhil
    for side in (-1, 1):
        key(sp[f"shoulder{side}"], "rotation_euler", 1, (math.radians(-40), side * math.radians(8), 0))
        key(sp[f"elbow{side}"], "rotation_euler", 1, (math.radians(-50), 0, 0))
    key(sp["shoulder-1"], "rotation_euler", 150, (math.radians(-40), -math.radians(8), 0))
    key(sp["elbow-1"], "rotation_euler", 150, (math.radians(-50), 0, 0))
    key(sp["shoulder-1"], "rotation_euler", 172, (math.radians(-36), -math.radians(24), 0))
    key(sp["elbow-1"], "rotation_euler", 172, (math.radians(-120), 0, math.radians(20)))
    A.phone("SwatiPhone", [(os.path.join(UI, "phone_call.png"), 1)], c, parent=sp["hand-1"],
            loc=(0.0, -0.035, -0.045), rot=(math.radians(-95), 0, math.radians(-12)), emit=2.0)
    key(sp["neck"], "rotation_euler", 1, (math.radians(4), 0, 0))
    key(sp["neck"], "rotation_euler", 140, (math.radians(2), 0, math.radians(-4)))
    key(sp["neck"], "rotation_euler", 175, (math.radians(10), 0, math.radians(-16)))
    key(sp["neck"], "rotation_euler", FRAMES, (math.radians(8), 0, math.radians(-12)))
    return sw, sp


def main(argv):
    args = A.scene_args(argv)
    A.new_scene(args.frames or FRAMES)
    A.build_materials()
    cr, cp, cc = A.coll("Room"), A.coll("People"), A.coll("Camera")
    build_room(cr)
    build_swati(cp)
    # on the monitor over her shoulder -> pull back and arc to a three-quarter view of Swati
    A.keyed_camera(cc, [
        (1, (-0.05, 0.62, 1.38), (-0.2, 1.43, 1.26), 34),
        (90, (0.15, 0.25, 1.42), (-0.2, 1.38, 1.22), 30),
        (180, (0.95, 0.55, 1.4), (-0.2, 0.5, 1.2), 32),
        (FRAMES, (0.86, 1.02, 1.34), (-0.22, 0.45, 1.22), 36),
    ], fstop=3.5, name="CAM_Main")
    A.save_and_report(args.save)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
