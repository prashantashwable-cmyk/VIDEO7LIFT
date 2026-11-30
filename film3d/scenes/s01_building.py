# -*- coding: utf-8 -*-
"""Scene 01 of "एका लिफ्टची गोष्ट" in 3D, 9:16.

Exterior, Pimpri-Chinchwad, 7 a.m. A new 8-storey building, "सह्याद्री निवास". An old man with a
medicine bag and his grandson stand at the entrance looking at the stairs. The camera cranes up the
facade to the top-floor balcony where the builder, Vinayak, watches.

Build:  blender -b --factory-startup -P film3d/scenes/s01_building.py -- --save film3d/build/s01.blend
(or run the whole scene with film3d/tools/make_scene.py film3d/scenes/s01.json)
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import aiec3d as A  # noqa: E402
from aiec3d import FLOOR_H, FLOORS, M, box, key, person  # noqa: E402

FRAMES = 192            # 8 s


def build_people(c):
    # old man and grandson in the compound, facing the steps (toward +Y)
    old, op = person("OldMan", c, 1.66, M["kurta"], M["pyjama"], M["skin_old"], M["hair_grey"], M["chappal"],
                     kurta=True, stoop=math.radians(9), sleeves="full", glasses=True, moustache="moustache_white")
    old.location = (0.55, -3.3, 0.0)
    old.rotation_euler = (0, 0, math.radians(185))
    kid, kp = person("Natu", c, 1.18, M["shirt_white"], M["shorts_navy"], M["skin"], M["hair_black"], M["shoe"], child=True)
    kid.location = (-0.15, -3.45, 0.0)
    kid.rotation_euler = (0, 0, math.radians(170))
    box("Natu_SchoolBag", (0.26, 0.12, 0.32), (0, 0.13, 0.25), M["bagpack"], c).parent = kp["spine"]
    # medicine bag in the old man's right hand, the boy holding his left hand
    bag = box("OldMan_MedicineBag", (0.26, 0.08, 0.3), (0, 0, -0.2), M["bag"], c)
    bag.parent = op["hand-1"]          # root turned ~180 deg: local -X is screen right
    op["shoulder1"].rotation_euler = (math.radians(-8), math.radians(24), 0)
    kp["shoulder-1"].rotation_euler = (math.radians(-10), math.radians(-34), 0)
    # the old man looks up at the stairs and the floors above, then shakes his head slightly
    key(op["neck"], "rotation_euler", 1, (math.radians(10), 0, 0))
    key(op["neck"], "rotation_euler", 30, (math.radians(10), 0, 0))
    key(op["neck"], "rotation_euler", 62, (math.radians(-24), 0, math.radians(4)))
    key(op["neck"], "rotation_euler", 84, (math.radians(-22), 0, math.radians(-6)))
    key(op["neck"], "rotation_euler", 100, (math.radians(-20), 0, math.radians(5)))
    key(op["neck"], "rotation_euler", 125, (math.radians(-6), 0, 0))
    key(kp["neck"], "rotation_euler", 1, (math.radians(-12), 0, math.radians(-25)))
    key(kp["neck"], "rotation_euler", 70, (math.radians(-18), 0, math.radians(-30)))
    key(kp["neck"], "rotation_euler", 110, (math.radians(-30), 0, math.radians(0)))
    # Vinayak on the top-floor right balcony, hands on the railing, looking down
    z_top = (FLOORS - 1) * FLOOR_H + 0.14
    vin, vp = person("Vinayak", c, 1.76, M["shirt_blue"], M["trouser"], M["skin"], M["hair_black"], M["shoe"],
                     moustache="moustache_black")
    vin.location = (4.6, -0.95, z_top)
    vin.rotation_euler = (0, 0, math.radians(0))
    for side in (-1, 1):
        vp[f"shoulder{side}"].rotation_euler = (math.radians(-26), side * math.radians(10), 0)
    key(vp["neck"], "rotation_euler", 1, (math.radians(28), 0, math.radians(-10)))
    key(vp["neck"], "rotation_euler", 140, (math.radians(28), 0, math.radians(-10)))
    key(vp["neck"], "rotation_euler", 185, (math.radians(22), 0, math.radians(6)))
    key(vp["spine"], "rotation_euler", 1, (math.radians(8), 0, 0))
    key(vp["spine"], "rotation_euler", 185, (math.radians(4), 0, 0))
    return old, kid, vin


# ----------------------------------------------------------------- camera

def build_camera(c):
    cam_data = bpy.data.cameras.new("CAM_Crane")
    cam_data.sensor_fit = "VERTICAL"
    cam = bpy.data.objects.new("CAM_Crane", cam_data)
    c.objects.link(cam)
    target = bpy.data.objects.new("CAM_Target", None)
    c.objects.link(target)
    tr = cam.constraints.new("TRACK_TO")
    tr.target = target
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"
    cam_data.dof.use_dof = True
    cam_data.dof.focus_object = target
    cam_data.dof.aperture_fstop = 5.6
    # shot: low behind the pair -> crane up the facade -> Vinayak at the railing
    keys = [
        (1, (2.6, -8.2, 1.15), (0.2, -1.2, 1.55), 22),
        (54, (2.2, -7.4, 1.25), (0.2, -1.0, 1.9), 22),
        (96, (3.0, -9.5, 7.5), (1.5, -0.5, 9.5), 24),
        (150, (4.2, -9.0, 17.5), (4.2, -0.8, 20.5), 28),
        (192, (3.6, -6.4, 22.6), (4.6, -1.0, 22.55), 32),
    ]
    for f, cl, tl, lens in keys:
        key(cam, "location", f, cl)
        key(target, "location", f, tl)
        cam_data.lens = lens
        cam_data.keyframe_insert("lens", frame=f)
    bpy.context.scene.camera = cam
    return cam


# ----------------------------------------------------------------- main

def main(argv):
    args = A.scene_args(argv)
    A.new_scene(args.frames or FRAMES)
    A.build_materials()
    cb, ce, cp, cc = A.coll("Building"), A.coll("Environment"), A.coll("People"), A.coll("Camera")
    A.build_building(cb)
    A.build_surroundings(ce)
    A.street_trees(ce)
    build_people(cp)
    A.scooter("Scooter", (-5.2, -6.2, 0.0), math.radians(25), ce)
    A.plants(cb)
    build_camera(cc)
    A.save_and_report(args.save)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
