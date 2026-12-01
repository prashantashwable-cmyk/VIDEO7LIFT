# -*- coding: utf-8 -*-
"""New camera move on an existing set: open a shot .blend, replace the camera animation,
set the length, save as a new shot (or render one still for a close-up plate).

    python aiec/blender/recam.py --blend aiec/build/proof/blend/P01_CITY_NIGHT.blend \
        --out aiec/build/ch00/blend/C00_CITY_LIFT.blend --frames 240 \
        --cam -46,-82,34 --cam-end -30,-58,62 --look -8,-14.8,30 --look-end -8,-14.8,58 --lens 40

    ... --still 1 --png aiec/build/ch03/plates/pit.png --percent 50     (render a plate instead)

Everything else in the set (lights, animated objects, materials) is kept, so a set
built once yields many angles.  Camera eases between start and end.
"""
import argparse, math, os, sys
import bpy
from mathutils import Vector


def vec(s):
    return Vector(tuple(float(v) for v in s.split(",")))


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--blend", required=True)
    ap.add_argument("--out")
    ap.add_argument("--frames", type=int, default=240)
    ap.add_argument("--cam", required=True)
    ap.add_argument("--cam-end")
    ap.add_argument("--look", required=True)
    ap.add_argument("--look-end")
    ap.add_argument("--lens", type=float)
    ap.add_argument("--fstop", type=float)
    ap.add_argument("--focus", type=float, help="focus distance (m)")
    ap.add_argument("--roll", type=float, default=0.0, help="degrees")
    ap.add_argument("--frame-offset", type=int, default=0, help="shift the set's own animation (e.g. lift cabin)")
    ap.add_argument("--still", type=int)
    ap.add_argument("--png")
    ap.add_argument("--percent", type=int, default=50)
    a = ap.parse_args(argv)

    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.blend))
    sc = bpy.context.scene
    cam = sc.camera
    if cam.animation_data:
        cam.animation_data_clear()
    if a.lens:
        cam.data.lens = a.lens
    if a.fstop:
        cam.data.dof.use_dof = True
        cam.data.dof.aperture_fstop = a.fstop
        cam.data.dof.focus_object = None
        cam.data.dof.focus_distance = a.focus or 10.0
    if a.frame_offset:
        for ob in bpy.data.objects:
            ad = ob.animation_data
            if ob is not cam and ad and ad.action:
                for fc in getattr(ad.action, "fcurves", []):
                    for kp in fc.keyframe_points:
                        kp.co.x += a.frame_offset
                        kp.handle_left.x += a.frame_offset
                        kp.handle_right.x += a.frame_offset
    c0, l0 = vec(a.cam), vec(a.look)
    c1, l1 = vec(a.cam_end) if a.cam_end else c0, vec(a.look_end) if a.look_end else l0
    n = a.frames
    sc.frame_start, sc.frame_end = 1, n
    for f in range(1, n + 1):
        t = (f - 1) / max(1, n - 1)
        t = t * t * (3 - 2 * t)
        cam.location = c0.lerp(c1, t)
        look = l0.lerp(l1, t)
        cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler()
        if a.roll:
            cam.rotation_euler.rotate_axis("Z", math.radians(a.roll))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    if a.still:
        sc.frame_set(a.still)
        sc.render.resolution_percentage = a.percent
        sc.render.image_settings.file_format = "PNG"
        sc.render.filepath = os.path.abspath(a.png)
        os.makedirs(os.path.dirname(sc.render.filepath), exist_ok=True)
        bpy.ops.render.render(write_still=True)
        print("still", a.png)
        return
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.out))
    print("wrote", a.out, n, "frames")


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
