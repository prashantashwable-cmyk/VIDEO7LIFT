# -*- coding: utf-8 -*-
"""Build the AIEC cast from specs.py: one rigged .blend per character + review renders.

    python aiec/characters/build_characters.py                 # all 12 -> aiec/build/characters/
    python aiec/characters/build_characters.py CHAR_RAJESH     # one
    python aiec/characters/build_characters.py --lineup        # also render lineup + face sheets

Each CHAR_<ID>.blend holds collection CHAR_<ID> (armature + meshes, facial shape keys).
Shots link that collection, so a change in specs.py propagates to every shot.
Needs the CC0 MakeHuman data: aiec/tools/fetch_mh_assets.sh
"""
import argparse, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
from mathutils import Matrix, Quaternion, Vector  # noqa: E402
import mh  # noqa: E402
from specs import SPECS, ALL_SPECS  # noqa: E402
import props  # noqa: E402

OUT = os.path.join(mh.ROOT, "build", "characters")


def relax_pose(arm, arms_down=30.0, elbow=6.0):
    """A-pose -> arms at the sides (pose only; rest pose stays MakeHuman's)."""
    for side, sgn in (("l", 1), ("r", -1)):
        for bone, ang in ((f"upperarm_{side}", arms_down), (f"lowerarm_{side}", 0.0)):
            pb = arm.pose.bones.get(bone)
            if pb is None:
                continue
            rest = pb.bone.matrix_local.to_quaternion()
            world = Quaternion(Vector((0, 1, 0)), math.radians(ang * sgn))
            if bone.startswith("lowerarm"):
                world = Quaternion(Vector((1, 0, 0)), math.radians(elbow))
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = rest.inverted() @ world @ rest


def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    return bpy.context.scene


def build_one(cid, save=True):
    sc = new_scene()
    coll = bpy.data.collections.new(cid)
    sc.collection.children.link(coll)
    arm = mh.build_human(ALL_SPECS[cid], collection=coll)
    relax_pose(arm)
    bpy.context.view_layer.update()
    props.add_props(arm, cid, ALL_SPECS[cid], coll)
    if save:
        os.makedirs(OUT, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, cid + ".blend"))
    return arm


def studio(sc, cam_loc, target, lens, res, ortho=None, floor=True):
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 16
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = -1.1
    w = bpy.data.worlds.new("studio")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.035, 0.037, 0.042, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.location = cam_loc
    cam.data.lens = lens
    if ortho:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = ortho
    cam.rotation_euler = (Vector(target) - Vector(cam_loc)).to_track_quat("-Z", "Y").to_euler()
    for name, loc, e, size, col in [("key", (2.5, -4.0, 3.2), 900, 3.0, (1.0, 0.95, 0.88)),
                                    ("fill", (-3.5, -3.0, 1.8), 280, 4.0, (0.85, 0.9, 1.0)),
                                    ("rim", (1.0, 4.0, 3.0), 700, 3.0, (0.9, 0.95, 1.0))]:
        l = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA"))
        l.data.energy, l.data.size, l.data.color = e, size, col
        l.location = loc
        l.rotation_euler = (Vector((0, 0, 1.2)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(l)
    if not floor:
        return cam
    floor = bpy.data.meshes.new("floor")
    floor.from_pydata([(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [], [(0, 1, 2, 3)])
    fo = bpy.data.objects.new("floor", floor)
    fo.data.materials.append(mh.simple_material("floor", (0.05, 0.05, 0.055), roughness=0.6))
    sc.collection.objects.link(fo)
    return cam


def lineup(ids):
    sc = new_scene()
    gap = 0.78
    arms = []
    for k, cid in enumerate(ids):
        coll = bpy.data.collections.new(cid)
        sc.collection.children.link(coll)
        arm = mh.build_human(SPECS[cid], collection=coll)
        relax_pose(arm)
        bpy.context.view_layer.update()
        props.add_props(arm, cid, SPECS[cid], coll)
        arm.location.x = (k - (len(ids) - 1) / 2) * gap
        arms.append(arm)
    width = gap * len(ids)
    cam = studio(sc, (0, -14, 0.92), (0, 0, 0.92), 50, (3000, 700), ortho=width + 0.3)
    sc.render.filepath = os.path.join(OUT, "lineup.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "lineup.blend"))


def face(cid):
    """Close-up review render of one character (own process: bpy can crash on long runs)."""
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, cid + ".blend"))
    sc = bpy.context.scene
    arm = bpy.data.objects[cid]
    head = arm.matrix_world @ arm.pose.bones["head"].head
    eye = head + Vector((0.0, 0.0, 0.07))
    cam = studio(sc, tuple(eye + Vector((0.18, -0.9, 0.02))), tuple(eye), 85, (480, 600), floor=False)
    sc.render.filepath = os.path.join(OUT, "faces", cid + ".png")
    bpy.ops.render.render(write_still=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--lineup", action="store_true")
    ap.add_argument("--faces", action="store_true", help="close-up per character (one process each)")
    ap.add_argument("--face", help=argparse.SUPPRESS)
    ap.add_argument("--no-build", action="store_true")
    a = ap.parse_args(argv)
    if a.face:
        return face(a.face)
    ids = a.ids or list(SPECS)
    if not a.no_build:
        for cid in ids:
            build_one(cid)
            print("built", cid)
    if a.lineup:
        lineup(ids)
    if a.faces:
        import subprocess
        for cid in ids:
            subprocess.run([sys.executable, os.path.abspath(__file__), "--face", cid], check=False,
                           stdout=subprocess.DEVNULL)
            print("face", cid, os.path.exists(os.path.join(OUT, "faces", cid + ".png")))


if __name__ == "__main__":
    main()
