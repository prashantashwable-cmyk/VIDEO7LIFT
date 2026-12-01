# -*- coding: utf-8 -*-
"""Sunrise Society ground-floor lift lobby (pilot shots A02 / A09 + close-up plates).

    python aiec/pilot/lobby.py --shot A02_LOBBY_CALL      -> aiec/build/pilot/blend/A02_LOBBY_CALL.blend
    python aiec/pilot/lobby.py --shot A09_LOBBY_OPEN
    python aiec/pilot/lobby.py --plates                   -> aiec/build/pilot/plates/lobby_*.png
    python aiec/pilot/lobby.py --shot A02_LOBBY_CALL --still 60 --percent 25   (look-dev frame)

Procedural set (one lift, granite surround, sliding doors, lit cabin, floor indicator,
call buttons, society name board, notice board, plant, warm downlights). Characters are
appended from aiec/build/characters (master files, props included). Arm poses use IK
targets (phone at the ear / at the chest) so they survive any rebuild of the cast.
"""
import argparse, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import mh  # noqa: E402
import lipsync  # noqa: E402
from talk_shot import append_character  # noqa: E402

B = os.path.join(ROOT, "aiec", "build", "pilot")
TEX = os.path.join(B, "tex")
FPS = 24
DOOR_W, DOOR_H, WALL_Y = 1.0, 2.1, 2.2
WARM = (1.0, 0.78, 0.56)


# ------------------------------------------------------------------ materials
def principled(name, color, rough=0.5, metal=0.0, aniso=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if aniso:
        p.inputs["Anisotropic"].default_value = aniso
    return m


def noise_mix(m, scale, c2, fac=0.5, bump=0.0, coords="Object"):
    """Mottle the base colour with noise (stone / paint), optional bump."""
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs[coords], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = p.inputs["Base Color"].default_value
    mix.inputs["B"].default_value = (*c2, 1)
    ramp = nt.nodes.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value = 0.35, 0.75
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Value"])
    nt.links.new(ramp.outputs["Result"], mix.inputs["Factor"])
    mix.inputs["Factor"].default_value = fac
    nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])
    if bump:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m


def tiles(name):
    m = principled(name, (0.62, 0.58, 0.52), 0.16)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 0.6
    br.inputs["Row Height"].default_value = 0.6
    br.inputs["Mortar Size"].default_value = 0.004
    br.inputs["Color1"].default_value = (0.64, 0.6, 0.53, 1)
    br.inputs["Color2"].default_value = (0.58, 0.54, 0.48, 1)
    br.inputs["Mortar"].default_value = (0.25, 0.23, 0.2, 1)
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")  # faint marble veins
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 12
    nz.inputs["Distortion"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.25
    nt.links.new(br.outputs["Color"], mix.inputs["A"])
    nt.links.new(nz.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")  # grout lines catch the light
    bp.inputs["Strength"].default_value = 0.25
    bp.invert = True
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m


def image_mat(name, path, rough=0.5, emit=0.0):
    m = principled(name, (1, 1, 1), rough)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(path)
    nt.links.new(tx.outputs["Color"], p.inputs["Base Color"])
    if emit:
        nt.links.new(tx.outputs["Color"], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = emit
    return m


def emit_mat(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


# ------------------------------------------------------------------ geometry
def box(name, lo, hi, mat, coll):
    lo, hi = Vector(lo), Vector(hi)
    c, s = (lo + hi) / 2, (hi - lo) / 2
    v = [(c.x + sx * s.x, c.y + sy * s.y, c.z + sz * s.z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def plane(name, center, size, normal_axis, mat, coll, uv=True):
    """Axis-aligned rectangle facing -Y ('Y'), +Z ('Z') or +X/-X ('X+','X-')."""
    cx, cy, cz = center
    w, h = size
    if normal_axis == "Y":
        v = [(cx - w / 2, cy, cz - h / 2), (cx + w / 2, cy, cz - h / 2), (cx + w / 2, cy, cz + h / 2), (cx - w / 2, cy, cz + h / 2)]
    elif normal_axis == "Z":
        v = [(cx - w / 2, cy - h / 2, cz), (cx + w / 2, cy - h / 2, cz), (cx + w / 2, cy + h / 2, cz), (cx - w / 2, cy + h / 2, cz)]
    elif normal_axis == "Zdown":
        v = [(cx - w / 2, cy + h / 2, cz), (cx + w / 2, cy + h / 2, cz), (cx + w / 2, cy - h / 2, cz), (cx - w / 2, cy - h / 2, cz)]
    elif normal_axis == "X+":
        v = [(cx, cy + w / 2, cz - h / 2), (cx, cy - w / 2, cz - h / 2), (cx, cy - w / 2, cz + h / 2), (cx, cy + w / 2, cz + h / 2)]
    else:  # X-
        v = [(cx, cy - w / 2, cz - h / 2), (cx, cy + w / 2, cz - h / 2), (cx, cy + w / 2, cz + h / 2), (cx, cy - w / 2, cz + h / 2)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], [(0, 1, 2, 3)])
    if uv:
        me.uv_layers.new().data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def text_obj(name, body, loc, size, mat, coll):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y = body, size, "CENTER", "CENTER"
    cu.extrude = 0.001
    ob = bpy.data.objects.new(name, cu)
    ob.location = loc
    ob.rotation_euler = (math.radians(90), 0, 0)
    cu.materials.append(mat)
    coll.objects.link(ob)
    return ob


def build_set(sc):
    coll = bpy.data.collections.new("SET")
    sc.collection.children.link(coll)
    wall = noise_mix(principled("wall", (0.56, 0.5, 0.42), 0.75), 6, (0.5, 0.45, 0.37), bump=0.05)
    granite = noise_mix(principled("granite", (0.035, 0.034, 0.038), 0.18), 60, (0.16, 0.15, 0.15), 0.6)
    steel = principled("steel", (0.36, 0.37, 0.39), 0.42, 1.0, 0.5)
    skirting = principled("skirting", (0.08, 0.07, 0.06), 0.3)
    ceiling_m = principled("ceiling", (0.7, 0.68, 0.64), 0.85)

    plane("floor", (0, 0.2, 0), (8, 9), "Z", tiles("tiles"), coll, uv=False)
    hw = DOOR_W / 2
    # back wall with the lift opening
    box("wall_l", (-3.2, WALL_Y, 0), (-hw - 0.14, WALL_Y + 0.25, 3.0), wall, coll)
    box("wall_r", (hw + 0.14, WALL_Y, 0), (3.2, WALL_Y + 0.25, 3.0), wall, coll)
    box("wall_t", (-hw - 0.14, WALL_Y, DOOR_H + 0.2), (hw + 0.14, WALL_Y + 0.25, 3.0), wall, coll)
    box("side_l", (-3.2, -4.0, 0), (-3.0, WALL_Y, 3.0), wall, coll)
    box("side_r", (3.0, -4.0, 0), (3.2, WALL_Y, 3.0), wall, coll)
    plane("ceiling", (0, -0.9, 3.0), (6.4, 6.4), "Zdown", ceiling_m, coll, uv=False)
    box("skirt_l", (-3.0, WALL_Y - 0.012, 0), (-hw - 0.14, WALL_Y, 0.1), skirting, coll)
    box("skirt_r", (hw + 0.14, WALL_Y - 0.012, 0), (3.0, WALL_Y, 0.1), skirting, coll)
    # granite surround
    box("jamb_l", (-hw - 0.14, WALL_Y - 0.03, 0), (-hw, WALL_Y + 0.25, DOOR_H + 0.2), granite, coll)
    box("jamb_r", (hw, WALL_Y - 0.03, 0), (hw + 0.14, WALL_Y + 0.25, DOOR_H + 0.2), granite, coll)
    box("header", (-hw - 0.14, WALL_Y - 0.03, DOOR_H), (hw + 0.14, WALL_Y + 0.25, DOOR_H + 0.2), granite, coll)
    box("sill", (-hw - 0.14, WALL_Y - 0.03, 0), (hw + 0.14, WALL_Y + 0.25, 0.006), steel, coll)
    # doors (slide into the wall)
    dl = box("door_l", (-hw, WALL_Y + 0.12, 0.006), (0, WALL_Y + 0.15, DOOR_H), steel, coll)
    dr = box("door_r", (0, WALL_Y + 0.155, 0.006), (hw, WALL_Y + 0.185, DOOR_H), steel, coll)
    # cabin
    cab = principled("cabin", (0.62, 0.63, 0.65), 0.3, 0.55, 0.4)
    y0, y1 = WALL_Y + 0.25, WALL_Y + 1.65
    box("cab_floor", (-0.6, y0, -0.02), (0.6, y1, 0.0), principled("cab_floor", (0.12, 0.12, 0.13), 0.5), coll)
    box("cab_back", (-0.6, y1, 0), (0.6, y1 + 0.02, 2.35), cab, coll)
    box("cab_l", (-0.62, y0, 0), (-0.6, y1, 2.35), cab, coll)
    box("cab_r", (0.6, y0, 0), (0.62, y1, 2.35), cab, coll)
    box("cab_ceil", (-0.6, y0, 2.35), (0.6, y1, 2.37), cab, coll)
    plane("cab_light", (0, (y0 + y1) / 2, 2.34), (0.9, 1.1), "Zdown", emit_mat("cab_light", (0.92, 0.96, 1.0), 9.0), coll)
    box("rail", (-0.45, y1 - 0.07, 0.9), (0.45, y1 - 0.04, 0.93), steel, coll)
    cl = bpy.data.objects.new("cab_lamp", bpy.data.lights.new("cab_lamp", "AREA"))
    cl.data.energy, cl.data.size, cl.data.color = 130, 0.9, (0.92, 0.96, 1.0)
    cl.data.use_shadow = False
    cl.location = (0, (y0 + y1) / 2, 2.3)
    coll.objects.link(cl)
    # floor indicator + call buttons
    box("ind_panel", (-0.16, WALL_Y - 0.04, DOOR_H + 0.3), (0.16, WALL_Y - 0.01, DOOR_H + 0.48), granite, coll)
    red, green = emit_mat("ind_red", (1.0, 0.08, 0.04), 12), emit_mat("ind_green", (0.1, 1.0, 0.35), 10)
    t_broken = text_obj("ind_broken", "--", (0, WALL_Y - 0.045, DOOR_H + 0.39), 0.16, red, coll)
    t_ok = text_obj("ind_ok", "G", (0, WALL_Y - 0.045, DOOR_H + 0.39), 0.16, green, coll)
    box("call_panel", (hw + 0.26, WALL_Y - 0.02, 0.98), (hw + 0.38, WALL_Y, 1.26), steel, coll)
    for k, z in enumerate((1.17, 1.07)):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.022, depth=0.01, location=(hw + 0.32, WALL_Y - 0.025, z),
                                            rotation=(math.radians(90), 0, 0))
        bt = bpy.context.active_object
        bt.data.materials.append(emit_mat(f"btn{k}", (1.0, 0.6, 0.2), 1.5))
        for c in bt.users_collection:
            c.objects.unlink(bt)
        coll.objects.link(bt)
    # signage
    plane("board", (-1.45, WALL_Y - 0.012, 1.75), (1.2, 0.525), "Y", image_mat("board", os.path.join(TEX, "board.png"), 0.4), coll)
    plane("plaque", (-hw - 0.4, WALL_Y - 0.012, 1.2), (0.3, 0.13), "Y", image_mat("plaque", os.path.join(TEX, "plaque.png"), 0.5), coll)
    box("nb", (1.25, WALL_Y - 0.02, 1.2), (2.25, WALL_Y, 1.9), principled("cork", (0.36, 0.24, 0.13), 0.9), coll)
    for k, (x, z, ang) in enumerate(((1.47, 1.58, 2), (1.95, 1.52, -3), (1.62, 1.33, 0))):
        pl = plane(f"notice{k}", (x, WALL_Y - 0.024, z), (0.26, 0.357), "Y",
                   image_mat(f"notice{k}", os.path.join(TEX, f"notice{1 + k % 2}.png"), 0.7), coll)
        pl.rotation_euler.y = math.radians(ang)
    # plant
    bpy.ops.mesh.primitive_cylinder_add(radius=0.18, depth=0.42, location=(-2.35, 1.7, 0.21))
    pot = bpy.context.active_object
    pot.data.materials.append(principled("pot", (0.25, 0.12, 0.07), 0.6))
    leaf = noise_mix(principled("leaf", (0.06, 0.18, 0.05), 0.5), 8, (0.1, 0.3, 0.08), bump=0.2)
    rng = np.random.default_rng(3)
    for k in range(14):
        a, r = rng.uniform(0, 2 * np.pi), rng.uniform(0.02, 0.2)
        bpy.ops.mesh.primitive_ico_sphere_add(radius=rng.uniform(0.12, 0.2), subdivisions=2,
                                              location=(-2.35 + r * np.cos(a), 1.7 + r * np.sin(a), rng.uniform(0.55, 1.25)))
        lf = bpy.context.active_object
        lf.scale = (1.0, 1.0, 0.55)
        lf.data.materials.append(leaf)
    for o in bpy.context.scene.collection.objects[:]:
        if o.type == "MESH" and (o.name.startswith("Ico") or o.name.startswith("Cyl")):
            bpy.context.scene.collection.objects.unlink(o)
            coll.objects.link(o)
    # lights: warm downlights + soft front fill + sconces
    for k, (x, y) in enumerate(((-1.4, 0.6), (0.2, 0.9), (1.5, 0.4), (0.0, -1.6))):
        plane(f"dl{k}", (x, y, 2.995), (0.16, 0.16), "Zdown", emit_mat(f"dl{k}", WARM, 25), coll)
        s = bpy.data.objects.new(f"spot{k}", bpy.data.lights.new(f"spot{k}", "SPOT"))
        s.data.energy, s.data.color, s.data.spot_size, s.data.spot_blend = 230, WARM, math.radians(95), 0.7
        s.data.shadow_soft_size = 0.12
        s.data.use_shadow = k in (1, 3)  # CPU budget: only the two key downlights cast shadows
        s.location = (x, y, 2.95)
        coll.objects.link(s)
    fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "AREA"))
    fill.data.energy, fill.data.size, fill.data.color = 140, 3.0, (0.95, 0.88, 0.8)
    fill.data.use_shadow = False
    fill.location = (0.3, -3.6, 2.4)
    fill.rotation_euler = (Vector((0, 1.5, 1.2)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    coll.objects.link(fill)
    for x in (-2.4, 2.6):
        sc_ = plane(f"sconce{x}", (x, WALL_Y - 0.03, 2.05), (0.14, 0.24), "Y", emit_mat(f"sconce{x}", WARM, 6), coll)
    return {"door_l": dl, "door_r": dr, "ind_broken": t_broken, "ind_ok": t_ok, "cab_lamp": cl}


# ------------------------------------------------------------------ characters + performance
def place(cid, xy, yaw_deg):
    arm, meshes = append_character(cid)
    for m in meshes:  # wide shots: no subdivision needed
        for md in m.modifiers:
            if md.type == "SUBSURF":
                md.render_levels = 0
    arm.location.x, arm.location.y = xy
    arm.rotation_euler.z = math.radians(yaw_deg)
    bpy.context.view_layer.update()
    return arm, meshes


def head_pos(arm):
    return arm.matrix_world @ arm.pose.bones["head"].head


def ik_arm(arm, side, target, pole, name):
    """IK on lowerarm_<side>: wrist goes to `target` (empty), elbow toward `pole`."""
    coll = bpy.context.scene.collection
    t = bpy.data.objects.new(f"{name}_ik", None)
    t.location = target
    p = bpy.data.objects.new(f"{name}_pole", None)
    p.location = pole
    coll.objects.link(t)
    coll.objects.link(p)
    c = arm.pose.bones[f"lowerarm_{side}"].constraints.new("IK")
    c.target, c.pole_target, c.chain_count = t, p, 2
    c.pole_angle = math.radians(-90)
    return t


def smooth_noise(n, seed, rate=0.35, amp=1.0):
    rng = np.random.default_rng(seed)
    k = max(2, int(n / FPS * rate) + 2)
    pts = rng.uniform(-1, 1, k)
    x = np.linspace(0, k - 1, n)
    i = np.floor(x).astype(int).clip(0, k - 2)
    f = x - i
    f = f * f * (3 - 2 * f)
    return amp * (pts[i] * (1 - f) + pts[i + 1] * f)


def animate_head(arm, n, yaw_curve, pitch_curve, start=1):
    """Keyframe head/neck rotation (degrees per frame) about the character's own axes."""
    for bone, share in (("neck_01", 0.4), ("head", 0.6)):
        pb = arm.pose.bones[bone]
        pb.rotation_mode = "XYZ"
        for f in range(0, n, 2):
            pb.rotation_euler = (math.radians(pitch_curve[f] * share), 0, math.radians(yaw_curve[f] * share))
            pb.keyframe_insert("rotation_euler", frame=start + f)


def breathe(arm, n, seed):
    ph = seed * 1.7
    for bone, amp in (("spine_02", 0.6), ("spine_03", 0.45)):
        pb = arm.pose.bones.get(bone)
        pb.rotation_mode = "XYZ"
        for f in range(0, n, 2):
            pb.rotation_euler.x = math.radians(amp * math.sin(2 * math.pi * 0.24 * f / FPS + ph))
            pb.keyframe_insert("rotation_euler", index=0, frame=1 + f)


def show_prop(cid, name, on=True):
    o = bpy.data.objects.get(f"{cid}_prop_{name}")
    if o:
        o.hide_render = o.hide_viewport = not on


def vis_keys(ob, frames_on, n):
    """Visibility switch: frames_on = (first, last) inclusive or None."""
    for f in range(1, n + 1):
        on = frames_on and frames_on[0] <= f <= frames_on[1]
        if f == 1 or on != (frames_on and frames_on[0] <= f - 1 <= frames_on[1]):
            ob.hide_render = not on
            ob.keyframe_insert("hide_render", frame=f)


# ------------------------------------------------------------------ scene setup
def base_scene(n):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "BEZIER"
    sc = bpy.context.scene
    sc.render.fps, sc.frame_start, sc.frame_end = FPS, 1, n
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 6
    sc.eevee.use_shadows = True
    sc.eevee.use_raytracing = False  # CPU budget: ~3x faster; tiles keep their light speculars
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 94
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = -0.4
    w = bpy.data.worlds.new("night")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.008, 0.009, 0.013, 1)
    return sc


def camera(sc, start, end, look_start, look_end, lens, fstop, focus_obj, n):
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens = lens
    cam.data.dof.use_dof = fstop is not None
    if fstop:
        cam.data.dof.aperture_fstop = fstop
        cam.data.dof.focus_object = focus_obj
    for f in range(1, n + 1, 2):
        t = (f - 1) / max(1, n - 1)
        t = t * t * (3 - 2 * t)
        loc = Vector(start).lerp(Vector(end), t)
        look = Vector(look_start).lerp(Vector(look_end), t)
        cam.location = loc
        cam.rotation_euler = (look - loc).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    return cam


def focus_at(sc, loc):
    e = bpy.data.objects.new("focus", None)
    e.location = loc
    sc.collection.objects.link(e)
    return e


def talk_mouth(meshes, wav, text, start_frame):
    cv = lipsync.line_curves(wav, text, FPS)
    lipsync.bake(meshes, start_frame, cv)
    return cv["_env"]


def shot_lobby_call(n, tl_shot):
    sc = base_scene(n)
    st = build_set(sc)
    st["ind_ok"].hide_render = True
    # blinking "- -" (broken)
    for f in range(1, n + 1, 12):
        st["ind_broken"].hide_render = (f // 12) % 2 == 1
        st["ind_broken"].keyframe_insert("hide_render", frame=f)
    st["cab_lamp"].hide_render = True

    d_arm, d_mesh = place("CHAR_DESHMUKH", (0.42, 0.45), -28)
    show_prop("CHAR_DESHMUKH", "phone")
    h = head_pos(d_arm)
    hl = d_arm.matrix_world.inverted() @ h  # head in the character's own frame (faces -Y, right = -X)
    ik_arm(d_arm, "r", d_arm.matrix_world @ (hl + Vector((-0.11, -0.07, -0.07))),
           d_arm.matrix_world @ (hl + Vector((-0.4, 0.0, -0.5))), "desh_r")
    r1, r1m = place("SUP_RES_1", (-0.78, 0.85), 38)
    r3, r3m = place("SUP_RES_3", (-0.05, 1.55), 168)
    # performance
    wav = os.path.join(ROOT, [l for l in json.load(open(os.path.join(B, "timeline.json")))["shots"]
                              if l["id"] == "A12_DESHMUKH_CU"][0]["lines"][0]["wav"])
    talk_mouth(d_mesh, wav, "आता तक्रार कुठे गेली, कोण येणार आणि काय काम झालं", 18)
    lipsync.bake(d_mesh, 1, lipsync.blinks(n, FPS, seed=11))
    lipsync.bake(r1m, 1, lipsync.blinks(n, FPS, seed=12))
    animate_head(d_arm, n, smooth_noise(n, 1, 0.5, 6), smooth_noise(n, 2, 0.6, 5) - 4)
    yaw1 = np.concatenate([np.full(n // 2, 22.0), np.full(n - n // 2, -8.0)])  # Deshmukh, then the lift
    yaw1 = np.convolve(yaw1, np.ones(24) / 24, "same") + smooth_noise(n, 3, 0.4, 3)
    animate_head(r1, n, yaw1, smooth_noise(n, 4, 0.4, 3) + 4)
    pitch3 = np.concatenate([np.full(n * 2 // 3, -14.0), np.full(n - n * 2 // 3, 0.0)])  # up at the indicator
    yaw3 = np.concatenate([np.zeros(n * 2 // 3), np.full(n - n * 2 // 3, 35.0)])  # then over the shoulder
    animate_head(r3, n, np.convolve(yaw3, np.ones(20) / 20, "same"), np.convolve(pitch3, np.ones(20) / 20, "same"))
    for k, a in enumerate((d_arm, r1, r3)):
        breathe(a, n, k)
    foc = focus_at(sc, h + Vector((0, 0, 0.06)))
    camera(sc, (0.4, -2.75, 1.42), (0.32, -2.3, 1.42), (0.08, 1.0, 1.12), (0.14, 1.0, 1.16), 35, 3.2, foc, n)
    return sc


def shot_lobby_open(n, tl_shot):
    sc = base_scene(n)
    st = build_set(sc)
    open_f, open_len, ind_f = 37, 30, 25
    vis_keys(st["ind_broken"], (1, ind_f - 1), n)
    vis_keys(st["ind_ok"], (ind_f, n), n)
    for door, sgn in ((st["door_l"], -1), (st["door_r"], 1)):
        door.location.x = 0
        door.keyframe_insert("location", index=0, frame=open_f)
        door.location.x = sgn * (DOOR_W / 2 - 0.02)
        door.keyframe_insert("location", index=0, frame=open_f + open_len)

    s_arm, s_mesh = place("CHAR_SANTOSH", (-0.95, 1.5), 35)
    show_prop("CHAR_SANTOSH", "phone")
    hs = s_arm.matrix_world.inverted() @ head_pos(s_arm)
    ik_arm(s_arm, "r", s_arm.matrix_world @ (hs + Vector((-0.06, -0.3, -0.42))),
           s_arm.matrix_world @ (hs + Vector((-0.4, 0.1, -0.5))), "san_r")
    d_arm, d_mesh = place("CHAR_DESHMUKH", (0.45, 0.4), 165)
    r1, r1m = place("SUP_RES_1", (-1.5, 0.45), 145)
    m_arm, m_mesh = place("SUP_RES_2", (-0.12, WALL_Y + 0.85), 6)
    c_arm, c_mesh = place("SUP_RES_4", (0.28, WALL_Y + 0.72), -12)
    hm = m_arm.matrix_world.inverted() @ head_pos(m_arm)
    tgt = ik_arm(m_arm, "l", m_arm.matrix_world @ (hm + Vector((0.12, -0.22, -0.55))),
                 m_arm.matrix_world @ (hm + Vector((0.45, 0.1, -0.5))), "mom_l")
    # relief: hand rises to the chest after the doors open
    p0 = tgt.location.copy()
    tgt.keyframe_insert("location", frame=open_f + 10)
    tgt.location = m_arm.matrix_world @ (hm + Vector((0.03, -0.17, -0.3)))
    tgt.keyframe_insert("location", frame=open_f + 34)
    for k, (a, m) in enumerate(((s_arm, s_mesh), (d_arm, d_mesh), (r1, r1m), (m_arm, m_mesh), (c_arm, c_mesh))):
        breathe(a, n, k + 3)
        lipsync.bake(m, 1, lipsync.blinks(n, FPS, seed=20 + k))
    ys = np.concatenate([np.full(open_f, 0.0), np.full(n - open_f, -30.0)])  # Santosh: phone, then the doors
    ps = np.concatenate([np.full(open_f, -22.0), np.full(n - open_f, -2.0)])
    animate_head(s_arm, n, np.convolve(ys, np.ones(16) / 16, "same"), np.convolve(ps, np.ones(16) / 16, "same"))
    pm = np.concatenate([np.full(open_f + 8, 10.0), np.full(n - open_f - 8, -6.0)])  # mum: head drops, then lifts
    animate_head(m_arm, n, smooth_noise(n, 5, 0.3, 4), np.convolve(pm, np.ones(20) / 20, "same"))
    animate_head(c_arm, n, np.convolve(np.concatenate([np.zeros(open_f + 14), np.full(n - open_f - 14, -25.0)]),
                                       np.ones(18) / 18, "same"), np.full(n, -6.0))
    animate_head(d_arm, n, smooth_noise(n, 6, 0.3, 4), np.full(n, -3.0))
    animate_head(r1, n, smooth_noise(n, 7, 0.3, 5), np.full(n, 2.0))
    foc = focus_at(sc, Vector((0.1, WALL_Y + 0.4, 1.35)))
    camera(sc, (-0.85, -2.45, 1.4), (-0.7, -1.95, 1.38), (0.15, 2.4, 1.22), (0.15, 2.4, 1.24), 32, 4.0, foc, n)
    return sc


def plates():
    out = os.path.join(B, "plates")
    os.makedirs(out, exist_ok=True)
    for name, cam_loc, look in (("lobby_doors", (0.25, -0.6, 1.55), (0.05, 2.4, 1.45)),
                                ("lobby_board", (0.6, -0.2, 1.55), (-1.4, 2.2, 1.55))):
        sc = base_scene(1)
        st = build_set(sc)
        st["ind_broken"].hide_render = True
        for d, sgn in ((st["door_l"], -1), (st["door_r"], 1)):
            d.location.x = sgn * (DOOR_W / 2 - 0.02)
        sc.eevee.taa_render_samples = 24
        camera(sc, cam_loc, cam_loc, look, look, 40, None, None, 1)
        sc.render.resolution_percentage = 50
        sc.render.filepath = os.path.join(out, name + ".png")
        sc.render.image_settings.file_format = "PNG"
        bpy.ops.render.render(write_still=True)
        print("plate", name)


SHOTS = {"A02_LOBBY_CALL": shot_lobby_call, "A09_LOBBY_OPEN": shot_lobby_open}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--shot")
    ap.add_argument("--plates", action="store_true")
    ap.add_argument("--still", type=int, help="render one look-dev frame instead of saving")
    ap.add_argument("--percent", type=int, default=25)
    a = ap.parse_args(argv)
    if a.plates:
        return plates()
    tl = json.load(open(os.path.join(B, "timeline.json"), encoding="utf-8"))
    s = [x for x in tl["shots"] if x["id"] == a.shot][0]
    sc = SHOTS[a.shot](s["frames"], s)
    if a.still:
        sc.frame_set(a.still)
        sc.render.resolution_percentage = a.percent
        sc.render.filepath = os.path.join(B, "look", f"{a.shot}_{a.still:04d}.jpg")
        bpy.ops.render.render(write_still=True)
        return
    os.makedirs(os.path.join(B, "blend"), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(B, "blend", a.shot + ".blend"))
    print("wrote", a.shot, s["frames"], "frames")


if __name__ == "__main__":
    main()
