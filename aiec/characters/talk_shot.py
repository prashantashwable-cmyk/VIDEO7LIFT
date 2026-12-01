# -*- coding: utf-8 -*-
"""Dialogue close-up builder: character + lip-sync + camera -> shot .blend.

    python aiec/characters/talk_shot.py --config aiec/characters/shots/LIPSYNC_RAJESH.json

Config keys: id, character, lines [{wav, text, start}], plate (background image),
duration, camera {dist_start, dist_end, height, side, lens, fstop}, yaw (deg the
character turns away from camera), exposure, lights {key, fill, rim, practical},
light_colors {same keys: [r, g, b]}, world [r, g, b], out_dir, props {name: bool},
pose {phone: ear|chest, side}, look {pitch, yaw} (deg), expr {face unit: offset}, practical_strobe (Hz).  Writes
<out_dir or aiec/build/lipsync>/<id>.blend (render with aiec/blender/render_shot.py)
and <id>_audio.json for the mix.
"""
import argparse, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import mh  # noqa: E402
import lipsync  # noqa: E402
import pose  # noqa: E402

OUT = os.path.join(mh.ROOT, "build", "lipsync")
CHARS = os.path.join(mh.ROOT, "build", "characters")


def resolve(p):
    return p if os.path.isabs(p) else os.path.normpath(os.path.join(mh.ROOT, "..", p))


def append_character(cid):
    path = os.path.join(CHARS, cid + ".blend")
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.collections = [cid]
    coll = dst.collections[0]
    bpy.context.scene.collection.children.link(coll)
    return bpy.data.objects[cid], [o for o in coll.all_objects if o.type == "MESH"]


def area(name, loc, target, energy, color, size, spread=None):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA"))
    l.data.energy, l.data.color, l.data.size = energy, color, size
    if spread:
        l.data.spread = math.radians(spread)
    l.location = loc
    l.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(l)
    return l


def ease(t):
    return t * t * (3 - 2 * t)


def build(cfg):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    sc = bpy.context.scene
    fps = 24
    n = int(round(cfg["duration"] * fps))
    sc.render.fps, sc.frame_start, sc.frame_end = fps, 1, n
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = cfg.get("samples", 8)  # raise to 64+ on a GPU
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 94
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = cfg.get("exposure", 0.0)
    w = bpy.data.worlds.new("night")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*cfg.get("world", (0.004, 0.005, 0.008)), 1)

    arm, meshes = append_character(cfg["character"])
    arm.rotation_euler.z = math.radians(cfg.get("yaw", -16))
    bpy.context.view_layer.update()
    for name, on in cfg.get("props", {}).items():  # e.g. {"helmet": false}
        o = bpy.data.objects.get(f'{cfg["character"]}_prop_{name}')
        if o:
            o.hide_render = o.hide_viewport = not on
    if cfg.get("pose"):  # {"phone": "ear" | "chest", "side": "r"}
        pose.phone(arm, cfg["character"], cfg["pose"]["phone"], cfg["pose"].get("side", "r"))
        bpy.context.view_layer.update()
    head = arm.matrix_world @ arm.pose.bones["head"].head
    eye = head + Vector((0, 0, 0.06))

    # camera + focus
    c = cfg["camera"]
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens = c.get("lens", 85)
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = c.get("fstop", 2.0)
    focus = bpy.data.objects.new("focus", None)
    sc.collection.objects.link(focus)
    focus.location = eye
    cam.data.dof.focus_object = focus
    look = eye + Vector((0, 0, c.get("look_drop", -0.06)))
    for f in range(1, n + 1):
        t = ease((f - 1) / max(1, n - 1))
        d = c["dist_start"] + (c["dist_end"] - c["dist_start"]) * t
        cam.location = look + Vector((c.get("side", 0.12), -d, c.get("height", 0.0)))
        cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)

    # defocused background plate, square to the camera's start view
    img = bpy.data.images.load(resolve(cfg["plate"]))
    dist = c["dist_start"] + cfg.get("plate_dist", 3.4)
    fov = 2 * math.atan(18 / cam.data.lens)
    hgt = 2 * dist * math.tan(fov / 2) * 1.35
    me = bpy.data.meshes.new("plate")
    me.from_pydata([(-hgt * 0.5625 / 2, 0, -hgt / 2), (hgt * 0.5625 / 2, 0, -hgt / 2),
                    (hgt * 0.5625 / 2, 0, hgt / 2), (-hgt * 0.5625 / 2, 0, hgt / 2)], [], [(0, 1, 2, 3)])
    me.uv_layers.new().data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
    plate = bpy.data.objects.new("plate", me)
    sc.collection.objects.link(plate)
    cam0 = look + Vector((c.get("side", 0.12), -c["dist_start"], c.get("height", 0.0)))
    dirv = (look - cam0).normalized()
    plate.location = cam0 + dirv * dist + Vector((0, 0, cfg.get("plate_lift", 0.15)))
    plate.rotation_euler = (-dirv).to_track_quat("Y", "Z").to_euler()
    m = bpy.data.materials.new("plate")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = cfg.get("plate_strength", 1.0)
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    me.materials.append(m)
    plate.visible_shadow = False

    # light: soft cool monitor key, warm practical, cool window rim from behind
    L, C = cfg.get("lights", {}), cfg.get("light_colors", {})
    col = lambda k, d: tuple(C.get(k, d))
    mx = -1.0 if cfg.get("mirror_lights") else 1.0  # key on the far side of the face for screen-right looks
    area("key_monitor", eye + Vector((0.55 * mx, -0.75, -0.05)), eye, L.get("key", 9.0), col("key", (0.78, 0.86, 1.0)), 0.45)
    area("fill", eye + Vector((-0.9 * mx, -0.7, -0.3)), eye, L.get("fill", 1.6), col("fill", (1.0, 0.85, 0.7)), 1.2)
    area("rim_window", eye + Vector((-0.55 * mx, 0.9, 0.35)), eye, L.get("rim", 22.0), col("rim", (0.55, 0.7, 1.0)), 0.8)
    prac = area("rim_practical", eye + Vector((0.7 * mx, 0.75, 0.05)), eye, L.get("practical", 8.0),
                col("practical", (1.0, 0.68, 0.38)), 0.3)
    if cfg.get("practical_strobe"):  # rotating amber beacon: pulses of light
        hz, e0 = cfg["practical_strobe"], L.get("practical", 8.0)
        for f in range(1, n + 1):
            ph = (f / fps * hz) % 1.0
            prac.data.energy = e0 * (0.08 + 0.92 * max(0.0, math.cos(ph * 2 * math.pi)) ** 6)
            prac.data.keyframe_insert("energy", frame=f)

    # performance: lip-sync per line, then blinks / brows / nods over the whole shot
    env = np.zeros(n)
    audio = []
    for ln in cfg["lines"]:
        wav = resolve(ln["wav"])
        cv = lipsync.line_curves(wav, ln.get("tts", ln["text"]), fps)
        start = 1 + int(round(ln["start"] * fps))
        lipsync.bake(meshes, start, cv)
        e = cv["_env"][: max(0, n - start + 1)]
        env[start - 1:start - 1 + len(e)] = np.maximum(env[start - 1:start - 1 + len(e)], e)
        audio.append({"wav": wav, "start": ln["start"], "text": ln["text"]})
    lipsync.bake(meshes, 1, lipsync.blinks(n, fps, seed=cfg.get("seed", 7)))
    lipsync.bake(meshes, 1, lipsync.brows(env))
    lk = cfg.get("look", {})  # held head offsets, e.g. looking down at a phone
    lipsync.nods(arm, 1, env, pitch_offset=lk.get("pitch", 0.0), yaw_offset=lk.get("yaw", 0.0))
    if cfg.get("expr"):
        pose.expression(meshes, cfg["expr"])
    for f in range(1, n + 1):  # breathing
        for bone, amp in (("spine_02", 0.5), ("spine_03", 0.4)):
            pb = arm.pose.bones.get(bone)
            if pb:
                pb.rotation_mode = "XYZ"
                pb.rotation_euler.x = math.radians(amp * math.sin(2 * math.pi * 0.22 * f / fps))
                pb.keyframe_insert("rotation_euler", index=0, frame=f)

    out = resolve(cfg["out_dir"]) if cfg.get("out_dir") else OUT
    os.makedirs(out, exist_ok=True)
    blend = os.path.join(out, cfg["id"] + ".blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    with open(os.path.join(out, cfg["id"] + "_audio.json"), "w", encoding="utf-8") as fh:
        json.dump({"duration": cfg["duration"], "fps": fps, "lines": audio,
                   "subs": cfg.get("subs", [])}, fh, ensure_ascii=False, indent=1)
    print("wrote", blend, n, "frames")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    a = ap.parse_args(argv)
    build(json.load(open(a.config, encoding="utf-8")))


if __name__ == "__main__":
    main()
