# -*- coding: utf-8 -*-
"""Procedural Blender scenes for the AIEC 60-second proof.

Each builder creates one shot as its own .blend (camera, lights, animation
baked to per-frame keys) so it can be rendered by blender/render_shot.py on any
machine:

    python aiec/proof/scenes.py --shot P01_CITY_NIGHT --save      # build .blend
    python aiec/proof/scenes.py --all --save

Requires Blender 5.2+ (`blender -b --python scenes.py -- ...`) or the bpy wheel.
All geometry is generated: no third-party assets, nothing to license.
"""
import json, math, os, random, sys
import bpy
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.normpath(os.path.join(HERE, "..", "build", "proof"))
TEX = os.path.join(BUILD, "tex")
FPS = 24


# ------------------------------------------------------------------ helpers
def reset(name, frames):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    sc = bpy.context.scene
    sc.name = name
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
    r.fps = FPS
    r.engine = "BLENDER_EEVEE"
    sc.frame_start, sc.frame_end = 1, frames
    sc.eevee.taa_render_samples = 8  # raise to 64+ on a GPU workstation
    r.film_transparent = False
    r.image_settings.file_format = "JPEG"
    r.image_settings.quality = 94
    vs = sc.view_settings
    vs.view_transform = "AgX"
    try:
        vs.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    w = bpy.data.worlds.new("World")
    sc.world = w
    return sc


def mat(name, color=(0.5, 0.5, 0.5), rough=0.5, metal=0.0, emit=None, strength=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m


def emission_mat(name, color, strength):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1)
    e.inputs["Strength"].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def image_emission_mat(name, path, strength=1.0, alpha=False):
    """Screen material: an image shown as light (phone, monitor, clock)."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path)
    tex.interpolation = "Cubic"
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Strength"].default_value = strength
    nt.links.new(tex.outputs["Color"], e.inputs["Color"])
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    if alpha:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        fade = nt.nodes.new("ShaderNodeMath")
        fade.operation = "MULTIPLY"
        fade.name = "fade"
        fade.inputs[1].default_value = 1.0
        nt.links.new(tex.outputs["Alpha"], fade.inputs[0])
        nt.links.new(fade.outputs[0], mix.inputs[0])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(e.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], o.inputs[0])
    else:
        nt.links.new(e.outputs[0], o.inputs[0])
    return m


def box(name, size, loc, material=None, bevel=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        mod = o.modifiers.new("bevel", "BEVEL")
        mod.width, mod.segments = bevel, 3
    if material:
        o.data.materials.append(material)
    return o


def cyl(name, r, depth, loc, material=None, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object
    o.name = name
    if material:
        o.data.materials.append(material)
    return o


def plane(name, w, h, loc, rot, material):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(material)
    return o


def light(kind, loc, energy, color=(1, 1, 1), size=0.5, rot=(0, 0, 0), spot=None, name=None, shadow=True):
    d = bpy.data.lights.new(name or kind, kind)
    d.energy = energy
    d.color = color
    d.use_shadow = shadow
    if kind == "AREA":
        d.size = size
    elif kind in ("POINT", "SPOT"):
        d.shadow_soft_size = size
    if kind == "SPOT" and spot:
        d.spot_size, d.spot_blend = spot
    d.shadow_maximum_resolution = 0.0004
    d.shadow_filter_radius = 0.5
    o = bpy.data.objects.new(name or kind, d)
    o.location, o.rotation_euler = loc, rot
    bpy.context.collection.objects.link(o)
    return o


def camera(lens=35, fstop=None, focus=None, sensor=36):
    d = bpy.data.cameras.new("Camera")
    d.lens, d.sensor_width, d.sensor_fit = lens, sensor, "HORIZONTAL"
    d.clip_start, d.clip_end = 0.02, 6000
    if fstop:
        d.dof.use_dof = True
        d.dof.aperture_fstop = fstop
        if isinstance(focus, (int, float)):
            d.dof.focus_distance = focus
        elif focus is not None:
            d.dof.focus_object = focus
    o = bpy.data.objects.new("Camera", d)
    bpy.context.collection.objects.link(o)
    bpy.context.scene.camera = o
    return o


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def bake(frames, fn):
    """Call fn(frame, t_seconds) every frame; fn keys whatever it animates."""
    for f in range(1, frames + 1):
        bpy.context.scene.frame_set(f)
        fn(f, (f - 1) / FPS)


def key_cam(cam, f, loc, target, roll=0.0):
    cam.location = loc
    look_at(cam, target)
    if roll:
        cam.rotation_euler.rotate_axis("Z", roll)
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)


def world_gradient(horizon, zenith, strength=1.0, ground=None):
    """Sky from the view direction: ground below, glow at horizon, zenith above."""
    w = bpy.context.scene.world
    nt = w.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs[1].default_value, mr.inputs[2].default_value = -0.05, 0.55
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    bg = nt.nodes.new("ShaderNodeBackground")
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mr.inputs[0])
    nt.links.new(mr.outputs[0], ramp.inputs["Fac"])
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, (*(ground or horizon), 1)
    els[1].position, els[1].color = 1.0, (*zenith, 1)
    mid = els.new(0.12)
    mid.color = (*horizon, 1)
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs[0])


def add_fog(m, color, dist):
    """Depth fog baked into a material: mix toward `color` with view distance."""
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    src = out.inputs[0].links[0].from_socket
    cd = nt.nodes.new("ShaderNodeCameraData")
    div = nt.nodes.new("ShaderNodeMath"); div.operation = "DIVIDE"; div.inputs[1].default_value = dist
    ex = nt.nodes.new("ShaderNodeMath"); ex.operation = "MULTIPLY"; ex.inputs[1].default_value = -1.0
    e2 = nt.nodes.new("ShaderNodeMath"); e2.operation = "EXPONENT"
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    fog = nt.nodes.new("ShaderNodeEmission"); fog.inputs["Color"].default_value = (*color, 1)
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(cd.outputs["View Distance"], div.inputs[0])
    nt.links.new(div.outputs[0], ex.inputs[0])
    nt.links.new(ex.outputs[0], e2.inputs[0])
    nt.links.new(e2.outputs[0], inv.inputs[1])
    nt.links.new(inv.outputs[0], mix.inputs[0])
    nt.links.new(src, mix.inputs[1])
    nt.links.new(fog.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    return m


def tower_material(name, facade, seed, lit=0.7, strength=2.6, fog=None):
    """Night facade with a randomised grid of lit windows (object-space, no UVs).
    Cell = 1.9 m x 3.0 m floor; ~ (1-lit) of windows lit, warm/cool/dim mix."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*facade, 1)
    b.inputs["Roughness"].default_value = 0.6
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs["X"], add.inputs[0])
    nt.links.new(sep.outputs["Y"], add.inputs[1])
    nt.links.new(add.outputs[0], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    comb.inputs["Z"].default_value = seed
    CW, CH = 1.9, 3.0
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    for k, v in (("Scale", 1.0), ("Brick Width", CW), ("Row Height", CH), ("Mortar Size", 0.75),
                 ("Mortar Smooth", 0.08)):
        brick.inputs[k].default_value = v
    brick.inputs["Color1"].default_value = (0, 0, 0, 1)
    brick.inputs["Color2"].default_value = (1, 1, 1, 1)
    nt.links.new(comb.outputs[0], brick.inputs["Vector"])
    snap = nt.nodes.new("ShaderNodeVectorMath"); snap.operation = "SNAP"
    snap.inputs[1].default_value = (CW, CH, 1.0)
    nt.links.new(comb.outputs[0], snap.inputs[0])
    noise = nt.nodes.new("ShaderNodeTexWhiteNoise"); noise.noise_dimensions = "3D"
    nt.links.new(snap.outputs[0], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0, 0, 0, 1)
    e[1].position, e[1].color = lit, (1.0, 0.58, 0.28, 1)                 # warm sodium/tungsten
    e.new(lit + (1 - lit) * 0.35).color = (0.35, 0.22, 0.12, 1)          # curtained, dim
    e.new(lit + (1 - lit) * 0.55).color = (1.0, 0.78, 0.5, 1)            # warm white
    e.new(lit + (1 - lit) * 0.85).color = (0.62, 0.8, 1.0, 1)            # cool LED / TV
    nt.links.new(noise.outputs["Value"], ramp.inputs["Fac"])
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    nt.links.new(brick.outputs["Fac"], inv.inputs[1])
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sepn = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sepn.inputs[0])
    absz = nt.nodes.new("ShaderNodeMath"); absz.operation = "ABSOLUTE"
    nt.links.new(sepn.outputs["Z"], absz.inputs[0])
    side = nt.nodes.new("ShaderNodeMath"); side.operation = "LESS_THAN"; side.inputs[1].default_value = 0.5
    nt.links.new(absz.outputs[0], side.inputs[0])
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"
    nt.links.new(inv.outputs[0], m1.inputs[0])
    nt.links.new(side.outputs[0], m1.inputs[1])
    col = nt.nodes.new("ShaderNodeMix"); col.data_type = "RGBA"; col.blend_type = "MULTIPLY"
    col.inputs[0].default_value = 1.0
    nt.links.new(ramp.outputs["Color"], col.inputs[6])
    nt.links.new(m1.outputs[0], col.inputs[7])
    nt.links.new(col.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = strength
    rough = nt.nodes.new("ShaderNodeMapRange")
    rough.inputs[3].default_value, rough.inputs[4].default_value = 0.75, 0.12
    nt.links.new(m1.outputs[0], rough.inputs[0])
    nt.links.new(rough.outputs[0], b.inputs["Roughness"])
    if fog:
        add_fog(m, *fog)
    return m


def road_material(block, road, fog, frames):
    """Ground: asphalt blocks, sodium-lit road grid, moving head/tail lights."""
    m = bpy.data.materials.new("roads")
    nt = m.node_tree
    nt.nodes.clear()
    L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sep.inputs[0])

    def math(op, a, b=None):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L(v, n.inputs[i])
        return n.outputs[0]

    # time value animated linearly 0..T (metres travelled per second is applied below)
    tval = nt.nodes.new("ShaderNodeValue"); tval.name = "time"
    tval.outputs[0].default_value = 0.0
    tval.outputs[0].keyframe_insert("default_value", frame=1)
    tval.outputs[0].default_value = (frames - 1) / FPS
    tval.outputs[0].keyframe_insert("default_value", frame=frames)
    T = tval.outputs[0]
    lane_total = None
    for axis_u, axis_v in (("X", "Y"), ("Y", "X")):
        u = math("MODULO", math("ADD", sep.outputs[axis_u], block * 2000 + block / 2), block)  # across road
        v = sep.outputs[axis_v]                                                  # along the road
        on_road = math("LESS_THAN", u, road / 2)
        on_road = math("MAXIMUM", on_road, math("GREATER_THAN", u, block - road / 2))
        for lane_c, speed, color in ((block - road / 2 + 2.2, 13.0, (1.0, 0.92, 0.78)),
                                     (road / 2 - 2.2, -11.0, (1.0, 0.07, 0.03))):
            in_lane = math("LESS_THAN", math("ABSOLUTE", math("SUBTRACT", u, lane_c)), 0.6)
            pos = math("ADD", v, math("MULTIPLY", T, speed))
            cell = math("FLOOR", math("DIVIDE", pos, 9.0))
            frac = math("FRACT", math("DIVIDE", pos, 9.0))
            wn = nt.nodes.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "1D"
            L(math("ADD", cell, lane_c * 7.3 + (3.1 if axis_u == "X" else 0)), wn.inputs["W"])
            car = math("MULTIPLY", math("GREATER_THAN", wn.outputs["Value"], 0.62), math("LESS_THAN", frac, 0.16))
            dot = math("MULTIPLY", in_lane, car)
            c = nt.nodes.new("ShaderNodeEmission"); c.inputs["Color"].default_value = (*color, 1)
            s = math("MULTIPLY", dot, 26.0)
            L(s, c.inputs["Strength"])
            lane_total = c.outputs[0] if lane_total is None else _add_shader(nt, lane_total, c.outputs[0])
        lamp = nt.nodes.new("ShaderNodeEmission"); lamp.inputs["Color"].default_value = (1.0, 0.5, 0.18, 1)
        glow = math("MULTIPLY", on_road, 0.07)
        L(glow, lamp.inputs["Strength"])
        lane_total = _add_shader(nt, lane_total, lamp.outputs[0])
    asphalt = nt.nodes.new("ShaderNodeBsdfPrincipled")
    asphalt.inputs["Base Color"].default_value = (0.012, 0.012, 0.014, 1)
    asphalt.inputs["Roughness"].default_value = 0.45
    total = _add_shader(nt, asphalt.outputs[0], lane_total)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    L(total, out.inputs[0])
    add_fog(m, *fog)
    return m


def _add_shader(nt, a, b):
    n = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(a, n.inputs[0])
    nt.links.new(b, n.inputs[1])
    return n.outputs[0]


# ------------------------------------------------------------------ shared sets
def build_city(rng, extent=520, block=46, road=14, hero=True, fog=((0.05, 0.034, 0.04), 430.0), min_y=None,
               frames=300):
    """Night city as ONE mesh (fast on CPU): towers, setbacks, roof tanks, road grid."""
    box("ground", (extent * 4, extent * 4, 1), (0, 0, -0.5), road_material(block, road, fog, frames))
    facades = [(0.02, 0.022, 0.028), (0.032, 0.03, 0.028), (0.018, 0.02, 0.024), (0.04, 0.038, 0.04)]
    mats = [tower_material(f"tower{i}", facades[i % 4], rng.random() * 100, lit=rng.uniform(0.62, 0.8),
                           strength=rng.uniform(2.0, 3.4), fog=fog) for i in range(8)]
    roof = add_fog(mat("roof", (0.025, 0.025, 0.027), 0.85), *fog)
    beacon = emission_mat("aviation_red", (1, 0.04, 0.02), 30)
    ROOF, BEACON = len(mats), len(mats) + 1
    verts, faces, mi = [], [], []

    def add_box(cx, cy, z0, w, d, h, m, top=None):
        b0 = len(verts)
        x0, x1, y0, y1, z1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, z0 + h
        verts.extend([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                      (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)])
        for qi, q in enumerate(((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7))):
            faces.append(tuple(b0 + i for i in q))
            mi.append(m if qi < 4 else (ROOF if top is None else top))

    n = int(extent / block)
    for gx in range(-n, n + 1):
        for gy in range(-n, n + 1):
            cx, cy = gx * block, gy * block
            if hero and gx == 0 and gy == 0:
                continue
            if min_y is not None and cy < min_y:
                continue
            lot = block - road
            for k in range(rng.choice((1, 1, 2, 2, 3))):
                w = rng.uniform(12, lot * (0.85 if k == 0 else 0.45))
                d = rng.uniform(12, lot * 0.85)
                dist = math.hypot(cx, cy)
                h = rng.uniform(18, 58) * (1.0 + 1.5 * math.exp(-dist / 260)) * rng.choice((0.55, 1, 1, 1.25))
                ox = rng.uniform(-(lot - w) / 2, (lot - w) / 2)
                oy = rng.uniform(-(lot - d) / 2, (lot - d) / 2)
                m = rng.randrange(len(mats))
                add_box(cx + ox, cy + oy, 0, w, d, h, m)
                top = h
                if h > 45 and rng.random() < 0.5:  # setback / crown
                    add_box(cx + ox, cy + oy, h, w * 0.7, d * 0.7, rng.uniform(4, 10), m)
                    top = h + 6
                for _ in range(rng.choice((1, 2))):  # water tanks / lift machine rooms
                    add_box(cx + ox + rng.uniform(-w / 4, w / 4), cy + oy + rng.uniform(-d / 4, d / 4), top,
                            rng.uniform(2.5, 4.5), rng.uniform(2.5, 4.5), rng.uniform(2, 3.5), ROOF, ROOF)
                if h > 70 and rng.random() < 0.6:
                    add_box(cx + ox, cy + oy, top + 3.5, 0.9, 0.9, 0.9, BEACON, BEACON)
    me = bpy.data.meshes.new("city")
    me.from_pydata(verts, [], faces)
    me.polygons.foreach_set("material_index", mi)
    me.update()
    city = bpy.data.objects.new("CITY_blocks", me)
    bpy.context.collection.objects.link(city)
    for m in mats + [roof, beacon]:
        me.materials.append(m)
    return city


def glass_elevator(x, y, z0, height, face_dir=-1):
    """External glass lift on the hero tower: lit shaft frame + bright cabin."""
    steel = mat("shaft_steel", (0.3, 0.32, 0.35), 0.35, 1.0)
    led = emission_mat("shaft_led", (0.1, 0.9, 0.85), 6)
    glass = mat("shaft_glass", (0.05, 0.08, 0.1), 0.05, 0.0, emit=(0.2, 0.5, 0.7), strength=0.35)
    w, d = 3.4, 3.0
    for sx in (-1, 1):
        for sy in (-1, 1):
            box("shaft_post", (0.3, 0.3, height), (x + sx * w / 2, y + sy * d / 2, z0 + height / 2), steel)
        box("shaft_led", (0.08, 0.08, height), (x + sx * (w / 2 + 0.16), y + face_dir * (d / 2 + 0.16),
                                               z0 + height / 2), led)
    for zz in range(int(z0), int(z0 + height), 6):
        box("shaft_ring", (w + 0.3, d + 0.3, 0.2), (x, y, zz), steel)
    box("shaft_glass_face", (w, 0.05, height), (x, y + face_dir * d / 2, z0 + height / 2), glass)
    cab_light = emission_mat("cabin_light", (1.0, 0.86, 0.62), 45)
    return box("cabin", (w - 0.5, d - 0.5, 2.7), (x, y, z0 + 1.35), cab_light)


# ------------------------------------------------------------------ P01 city aerial
def build_P01(frames):
    sc = reset("P01_CITY_NIGHT", frames)
    rng = random.Random(7)
    fog = ((0.05, 0.034, 0.04), 430.0)
    world_gradient(horizon=(0.075, 0.042, 0.04), zenith=(0.003, 0.005, 0.016), strength=1.0,
                   ground=(0.05, 0.034, 0.04))
    build_city(rng, extent=600, frames=frames, fog=fog)
    hero_m = tower_material("hero", (0.035, 0.038, 0.045), 3.3, lit=0.66, strength=3.2, fog=fog)
    H = 150
    box("hero_tower", (30, 26, H), (0, 0, H / 2), hero_m)
    box("hero_crown", (30.6, 26.6, 1.4), (0, 0, H + 0.7), emission_mat("crown", (0.1, 0.85, 0.8), 14))
    box("hero_sign", (12, 0.3, 2.2), (0, -13.2, H - 4), emission_mat("sign", (0.1, 0.85, 0.8), 10))
    cabin = glass_elevator(-8, -14.8, 0, H - 4, face_dir=-1)
    light("SUN", (0, 0, 100), 0.08, (0.55, 0.65, 1.0), rot=(math.radians(55), 0, math.radians(-30)), shadow=False)
    cam = camera(lens=32)
    T = frames / FPS

    def anim(f, t):
        p = ease(t / T)
        loc = Vector((-300, -460, 200)).lerp(Vector((-62, -128, 96)), p)
        key_cam(cam, f, loc, Vector((-4, -10, 62)).lerp(Vector((-8, -14, 88)), p), roll=math.radians(-1.5 + 1.5 * p))
        cabin.location.z = 1.35 + 10 + (H - 40) * (t / T)
        cabin.keyframe_insert("location", frame=f)
    bake(frames, anim)
    sc.view_settings.exposure = 0.6
    return sc


# ------------------------------------------------------------------ bedroom set (P02/P03)
def bedroom_set():
    wall = mat("wall", (0.3, 0.29, 0.28), 0.9)
    floor = mat("floor_wood", (0.07, 0.04, 0.025), 0.35, coat=0.3)
    wood = mat("nightstand_wood", (0.1, 0.06, 0.035), 0.45, coat=0.2)
    sheet = mat("sheet", (0.45, 0.47, 0.52), 0.95)
    blanket = mat("blanket", (0.06, 0.08, 0.15), 0.95)
    box("floor", (6, 6, 0.1), (0, 0, -0.05), floor)
    box("wall_back", (6, 0.1, 3), (0, 1.0, 1.5), wall)
    box("wall_left", (0.1, 6, 3), (-2.2, 0, 1.5), wall)
    # bed edge on the left
    box("bed_base", (1.8, 2.1, 0.35), (-1.25, -0.2, 0.18), wood, bevel=0.02)
    box("mattress", (1.75, 2.05, 0.22), (-1.25, -0.2, 0.46), sheet, bevel=0.06)
    box("blanket", (1.8, 1.4, 0.08), (-1.25, -0.55, 0.6), blanket, bevel=0.04)
    box("pillow", (0.6, 0.38, 0.14), (-0.8, 0.55, 0.64), sheet, bevel=0.06)
    # nightstand + props (kept clear of the camera axis)
    box("nightstand", (0.5, 0.42, 0.55), (0.0, 0.6, 0.275), wood, bevel=0.01)
    box("drawer_line", (0.46, 0.005, 0.01), (0.0, 0.388, 0.36), mat("gap", (0.01, 0.01, 0.01), 0.9))
    box("knob", (0.05, 0.02, 0.02), (0.0, 0.385, 0.45), mat("brass", (0.6, 0.45, 0.2), 0.3, 1.0))
    metal = mat("lamp_metal", (0.3, 0.3, 0.3), 0.3, 1.0)
    cyl("lamp_base", 0.06, 0.03, (-0.16, 0.74, 0.565), metal)
    cyl("lamp_stem", 0.008, 0.32, (-0.16, 0.74, 0.74), metal)
    cyl("lamp_shade", 0.11, 0.16, (-0.16, 0.74, 0.95), mat("shade", (0.5, 0.46, 0.38), 0.9))
    cyl("glass", 0.032, 0.11, (-0.19, 0.52, 0.605), mat("glass_w", (0.5, 0.6, 0.65), 0.05))
    box("book", (0.15, 0.21, 0.025), (0.17, 0.5, 0.5625), mat("book", (0.05, 0.07, 0.12), 0.7), rot=(0, 0, 0.25))
    # bedside clock at the back right, facing the camera
    box("clock_body", (0.15, 0.06, 0.065), (0.15, 0.73, 0.5825), mat("clock_body", (0.02, 0.02, 0.02), 0.4))
    plane("clock_face", 0.13, 0.049, (0.15, 0.6995, 0.585), (math.radians(90), 0, 0),
          image_emission_mat("clock_face", os.path.join(TEX, "clock.png"), 3.0))
    light("POINT", (0.15, 0.66, 0.59), 0.08, (1.0, 0.15, 0.05), size=0.03, name="clock_glow", shadow=False)
    # phone lying on the nightstand
    phone = box("phone", (0.076, 0.163, 0.008), (0.0, 0.0, 0.0), mat("phone_body", (0.02, 0.02, 0.025), 0.25, 0.6),
                bevel=0.004)
    screen = plane("phone_screen", 0.0705, 0.1575, (0, 0, 0.0042), (0, 0, 0),
                   image_emission_mat("screen_incoming", os.path.join(TEX, "phone_incoming.png"), 3.0))
    screen.parent = phone
    phone_rig = bpy.data.objects.new("phone_rig", None)
    bpy.context.collection.objects.link(phone_rig)
    phone_rig.location = (-0.02, 0.56, 0.554)
    phone_rig.rotation_euler.z = math.radians(-12)
    phone.parent = phone_rig
    # moonlit city through venetian blinds: spot + slat gobo throws stripes on wall and nightstand
    spot = light("SPOT", (-1.5, -0.9, 1.95), 220, (0.42, 0.58, 1.0), size=0.05, spot=(math.radians(40), 0.1),
                 name="blinds_spot")
    look_at(spot, (0.2, 1.0, 0.9))
    gobo_m = mat("slat", (0.4, 0.4, 0.42), 0.6)
    gobo = bpy.data.objects.new("blinds_gobo", None)
    bpy.context.collection.objects.link(gobo)
    for i in range(18):
        sl = box(f"slat{i}", (1.1, 0.012, 0.03), (0, 0, -0.49 + i * 0.055), gobo_m)
        sl.parent = gobo
    d = Vector((0.2, 1.0, 0.9)) - spot.location
    gobo.location = spot.location + d * 0.25
    gobo.rotation_euler = (0, 0, math.atan2(d.y, d.x) - math.pi / 2)
    glow = light("AREA", (-0.02, 0.56, 0.64), 3.0, (0.55, 0.75, 1.0), size=0.14, name="phone_glow")
    light("POINT", (-1.6, -2.0, 2.4), 3, (0.35, 0.45, 0.9), size=1.0, name="moon_fill", shadow=False)
    world_gradient((0.004, 0.005, 0.01), (0.002, 0.002, 0.005), 1.0)
    return phone_rig, phone, screen, glow


def vibrate(rig, glow, f, t, buzz_times, base_rot, base_energy):
    a = 0.0
    for bt in buzz_times:
        if bt <= t < bt + 0.55:
            a = 1.0
    rig.rotation_euler.z = base_rot + math.radians(1.1) * math.sin(t * 2 * math.pi * 31) * a
    rig.location.x = -0.02 + 0.0012 * math.sin(t * 2 * math.pi * 23) * a
    rig.keyframe_insert("rotation_euler", frame=f)
    rig.keyframe_insert("location", frame=f)
    glow.data.energy = base_energy * (1.0 + 0.3 * a)
    glow.data.keyframe_insert("energy", frame=f)


def build_P02(frames, buzz):
    sc = reset("P02_BEDROOM_2AM", frames)
    rig, phone, screen, glow = bedroom_set()
    cam = camera(lens=45, fstop=2.0, focus=phone)
    base = rig.rotation_euler.z
    T = frames / FPS

    def anim(f, t):
        p = ease(t / T)
        loc = Vector((0.33, -0.4, 1.04)).lerp(Vector((0.18, -0.07, 0.88)), p)
        key_cam(cam, f, loc, Vector((0.0, 0.66, 0.6)), roll=math.radians(1.5))
        vibrate(rig, glow, f, t, buzz, base, 3.0)
    bake(frames, anim)
    sc.view_settings.exposure = 0.8
    return sc


def build_P03(frames, notif_times):
    sc = reset("P03_PHONE_ALERT", frames)
    rig, phone, screen, glow = bedroom_set()
    screen.data.materials[0] = image_emission_mat("screen_call", os.path.join(TEX, "phone_call.png"), 4.5)
    cards = []
    for i, nt in enumerate(notif_times):
        m = image_emission_mat(f"notif_m{i}", os.path.join(TEX, f"notif_{i + 1}.png"), 4.8, alpha=True)
        c = plane(f"notif{i}", 0.0653, 0.0124, (0, 0, 0.0046 + i * 0.0002), (0, 0, 0), m)
        c.parent = phone
        cards.append((c, m, nt, i))
    cam = camera(lens=85, fstop=9.0, focus=phone)
    T = frames / FPS

    def anim(f, t):
        p = ease(t / T)
        target = Vector((-0.02, 0.56, 0.556))
        loc = target + Vector((0.035, -0.11, 0.31)).lerp(Vector((0.022, -0.075, 0.225)), p)
        key_cam(cam, f, loc, target + Vector((0.0, -0.01, 0)), roll=math.radians(-12 - 3 * p))
        for c, m, nt, i in cards:
            k = ease((t - nt) / 0.35)
            slot = sum(1 for _, _, nt2, _ in cards if nt < nt2 <= t)  # newer cards push older down
            y = -0.03 - 0.0136 * slot + 0.008 * (1 - k)
            c.location = (0, y, 0.0046 + i * 0.0002)
            c.keyframe_insert("location", frame=f)
            fade = m.node_tree.nodes["fade"]
            fade.inputs[1].default_value = k
            fade.inputs[1].keyframe_insert("default_value", frame=f)
        glow.data.energy = 2.0
        glow.data.keyframe_insert("energy", frame=f)
    bake(frames, anim)
    sc.view_settings.exposure = -0.4
    return sc


# ------------------------------------------------------------------ P04 Rajesh at the window
def rajesh_figure():
    """Stylised adult-male stand-in (skin-modifier proxy) for CHAR_RAJESH.
    Seen only from behind, back-lit, so it validates staging and light — the
    photoreal character asset replaces it on the production workstation."""
    verts = {
        "pelvis": (0, 0, 1.0), "spine": (0, 0, 1.2), "chest": (0, 0.01, 1.38), "neck": (0, 0.02, 1.56),
        "sh_l": (-0.21, 0.02, 1.47), "el_l": (-0.26, 0.04, 1.2), "wr_l": (-0.27, 0.0, 0.96),
        "sh_r": (0.21, 0.02, 1.47), "el_r": (0.31, -0.08, 1.33), "wr_r": (0.12, -0.03, 1.6),
        "hip_l": (-0.1, 0, 0.95), "kn_l": (-0.11, 0.0, 0.52), "an_l": (-0.12, 0.02, 0.08),
        "hip_r": (0.1, 0, 0.95), "kn_r": (0.12, 0.0, 0.52), "an_r": (0.14, 0.03, 0.08),
    }
    edges = [("pelvis", "spine"), ("spine", "chest"), ("chest", "neck"), ("chest", "sh_l"), ("sh_l", "el_l"),
             ("el_l", "wr_l"), ("chest", "sh_r"), ("sh_r", "el_r"), ("el_r", "wr_r"), ("pelvis", "hip_l"),
             ("hip_l", "kn_l"), ("kn_l", "an_l"), ("pelvis", "hip_r"), ("hip_r", "kn_r"), ("kn_r", "an_r")]
    radii = {"pelvis": (0.18, 0.13), "spine": (0.175, 0.12), "chest": (0.21, 0.13), "neck": (0.06, 0.06),
             "sh_l": (0.07, 0.07), "el_l": (0.058, 0.058), "wr_l": (0.045, 0.04), "sh_r": (0.07, 0.07),
             "el_r": (0.058, 0.058), "wr_r": (0.045, 0.04), "hip_l": (0.1, 0.1), "kn_l": (0.078, 0.078),
             "an_l": (0.06, 0.065), "hip_r": (0.1, 0.1), "kn_r": (0.078, 0.078), "an_r": (0.06, 0.065)}
    names = list(verts)
    me = bpy.data.meshes.new("rajesh_body")
    me.from_pydata([verts[n] for n in names], [(names.index(a), names.index(b)) for a, b in edges], [])
    body = bpy.data.objects.new("CHAR_RAJESH_proxy", me)
    bpy.context.collection.objects.link(body)
    bpy.context.view_layer.objects.active = body
    body.modifiers.new("skin", "SKIN")
    for i, n in enumerate(names):
        me.skin_vertices[0].data[i].radius = radii[n]
    me.skin_vertices[0].data[0].use_root = True
    sub = body.modifiers.new("subsurf", "SUBSURF")
    sub.levels = sub.render_levels = 2
    body.data.materials.append(mat("navy_suit", (0.025, 0.035, 0.07), 0.55, coat=0.05))
    skin = mat("skin", (0.22, 0.12, 0.08), 0.5)
    hair = mat("hair_saltpepper", (0.16, 0.155, 0.15), 0.5)

    def sphere(name, loc, scale, m, parent=None):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=loc, segments=32, ring_count=16)
        o = bpy.context.object
        o.name, o.scale = name, scale
        bpy.ops.object.shade_smooth()
        o.data.materials.append(m)
        if parent:
            o.parent = parent
        return o
    head = sphere("rajesh_head", (0, 0.03, 1.71), (0.088, 0.105, 0.118), skin)
    cap = sphere("rajesh_hair", (0, 0.045, 1.748), (0.092, 0.11, 0.1), hair)
    ph = box("rajesh_phone", (0.012, 0.075, 0.155), (0.1, -0.02, 1.66), mat("phone2", (0.02, 0.02, 0.02), 0.3, 0.5),
             bevel=0.003, rot=(math.radians(-18), 0, 0))
    hand = cyl("rajesh_hand", 0.035, 0.09, (0.115, -0.02, 1.6), skin, rot=(math.radians(-18), 0, 0))
    glow = light("POINT", (0.15, -0.07, 1.67), 0.5, (0.55, 0.75, 1.0), size=0.04, name="phone_ear_glow")
    rig = bpy.data.objects.new("rajesh_rig", None)
    bpy.context.collection.objects.link(rig)
    for o in (body, head, cap, ph, hand, glow):
        o.parent = rig
    return rig, head


def build_P04(frames):
    sc = reset("P04_WINDOW_RAJESH", frames)
    rng = random.Random(11)
    fog = ((0.05, 0.034, 0.04), 380.0)
    world_gradient(horizon=(0.075, 0.042, 0.04), zenith=(0.003, 0.005, 0.016), strength=1.0,
                   ground=(0.05, 0.034, 0.04))
    build_city(rng, extent=520, frames=frames, hero=False, min_y=90, fog=fog)
    Z = 66.0  # 22nd floor
    dark = mat("interior_wall", (0.03, 0.03, 0.035), 0.9)
    floor = mat("interior_floor", (0.015, 0.012, 0.01), 0.18, coat=0.5)
    frame_m = mat("window_frame", (0.015, 0.015, 0.017), 0.4, 0.8)
    box("int_floor", (8, 8, 0.2), (0, -3, Z - 0.1), floor)
    box("int_ceiling", (8, 8, 0.2), (0, -3, Z + 3.1), dark)
    box("int_wall_l", (0.2, 8, 3.2), (-3.0, -3, Z + 1.5), dark)
    box("int_wall_r", (0.2, 8, 3.2), (3.0, -3, Z + 1.5), dark)
    box("building_slab", (40, 6, 1.0), (0, 4.0, Z - 0.7), dark)  # our own tower's floor plate outside
    for x in (-2.0, -0.6, 0.8, 2.2):
        box("mullion", (0.07, 0.12, 3.0), (x, 0.9, Z + 1.5), frame_m)
    box("transom", (6, 0.12, 0.07), (0, 0.9, Z + 0.35), frame_m)
    box("sill", (6, 0.4, 0.06), (0, 0.8, Z + 0.32), frame_m)
    box("sofa", (2.2, 0.9, 0.45), (-1.4, -2.6, Z + 0.22), mat("sofa", (0.05, 0.04, 0.04), 0.9), bevel=0.08)
    light("AREA", (-1.6, -3.4, Z + 2.5), 6, (1.0, 0.6, 0.35), size=1.0, rot=(math.radians(40), 0, math.radians(-30)),
          name="warm_practical")
    rim = light("AREA", (0.6, 3.2, Z + 1.3), 90, (0.5, 0.58, 1.0), size=3.5, name="city_glow_rim")
    rim.rotation_euler = (math.radians(-90), 0, 0)  # faces into the room (-Y)
    rig, head = rajesh_figure()
    rig.location = (0.2, 0.3, Z)
    cam = camera(lens=35, fstop=2.0, focus=head)
    T = frames / FPS

    def anim(f, t):
        p = ease(t / T)
        loc = Vector((0.95, -1.55, Z + 1.6)).lerp(Vector((0.7, -0.92, Z + 1.63)), p)
        key_cam(cam, f, loc, Vector((-0.05, 4.0, Z + 1.42)))
        rig.rotation_euler.z = math.radians(1.2 * math.sin(t * 0.7))
        rig.location.z = Z + 0.004 * math.sin(t * 2 * math.pi / 4.2)
        rig.keyframe_insert("rotation_euler", frame=f)
        rig.keyframe_insert("location", frame=f)
    bake(frames, anim)
    sc.view_settings.exposure = 0.7
    return sc


# ------------------------------------------------------------------ P05 shaft
def concrete(name, base=(0.22, 0.21, 0.2)):
    m = mat(name, base, 0.92)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 3.0
    n.inputs["Detail"].default_value = 8.0
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = (base[0] * 0.45, base[1] * 0.45, base[2] * 0.45, 1)
    r.color_ramp.elements[1].color = (*base, 1)
    nt.links.new(n.outputs["Fac"], r.inputs["Fac"])
    nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.3
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def build_P05(frames):
    sc = reset("P05_SHAFT_STUCK", frames)
    W, D, H = 2.6, 2.4, 32.0
    wall = concrete("shaft_concrete")
    steel = mat("rail_steel", (0.4, 0.41, 0.43), 0.3, 1.0)
    dark_steel = mat("cabin_steel", (0.1, 0.105, 0.11), 0.45, 0.9)
    yellow = mat("safety_yellow", (0.8, 0.55, 0.03), 0.5)
    box("pit_floor", (W, D, 0.2), (0, 0, -0.1), concrete("pit", (0.16, 0.15, 0.14)))
    box("wall_l", (0.2, D, H), (-W / 2 - 0.1, 0, H / 2), wall)
    box("wall_r", (0.2, D, H), (W / 2 + 0.1, 0, H / 2), wall)
    box("wall_b", (W, 0.2, H), (0, D / 2 + 0.1, H / 2), wall)
    box("wall_f", (W, 0.2, H), (0, -D / 2 - 0.1, H / 2), wall)
    for sx in (-1, 1):  # T guide rails + brackets
        x = sx * (W / 2 - 0.12)
        box("rail_web", (0.016, 0.09, H), (x, 0, H / 2), steel)
        box("rail_flange", (0.12, 0.012, H), (x + sx * 0.05, 0, H / 2), steel)
        for z in [1.0 + i * 2.5 for i in range(int(H / 2.5))]:
            box("bracket", (0.12, 0.22, 0.012), (x + sx * 0.08, 0, z), mat("bracket", (0.25, 0.25, 0.25), 0.6, 0.8))
    for sx in (-1, 1):
        box("cw_rail", (0.05, 0.05, H), (sx * 0.45, D / 2 - 0.12, H / 2), steel)
    box("counterweight", (0.8, 0.18, 2.4), (0, D / 2 - 0.15, 14.0), mat("cw", (0.14, 0.14, 0.15), 0.7, 0.6))
    for i in range(4):
        cyl("rope", 0.006, H, (-0.15 + i * 0.1, D / 2 - 0.15, 15.2 + H / 2), steel, verts=8)
    for sx in (-0.55, 0.55):
        cyl("buffer", 0.12, 0.55, (sx, 0, 0.275), yellow)
    for i in range(10):
        box("rung", (0.42, 0.02, 0.02), (-0.7, -D / 2 + 0.06, 0.3 + i * 0.3), steel)
    leak = emission_mat("corridor_leak", (1.0, 0.85, 0.65), 2.5)
    for k in range(9):
        z = 0.1 + k * 3.2
        box("sill_land", (1.1, 0.12, 0.05), (0, -D / 2 + 0.06, z), mat("sill", (0.5, 0.5, 0.5), 0.4, 1.0))
        box("door_panel", (1.0, 0.03, 2.1), (0, -D / 2 + 0.02, z + 1.08), mat("door_back", (0.18, 0.18, 0.19), 0.6, 0.7))
        box("door_gap", (0.008, 0.035, 2.05), (0, -D / 2 + 0.035, z + 1.08), leak)
    CZ = 5.6  # stuck between floors 1 and 2
    cab = box("cabin_floor", (W - 0.36, D - 0.36, 0.25), (0, 0, CZ), dark_steel)
    box("cabin_walls", (W - 0.4, D - 0.4, 2.5), (0, 0, CZ + 1.37), dark_steel)
    box("toe_guard", (1.1, 0.02, 0.75), (0, -D / 2 + 0.2, CZ - 0.5), mat("apron", (0.6, 0.45, 0.05), 0.5, 0.4))
    for sx in (-1, 1):
        box("safety_gear", (0.16, 0.2, 0.3), (sx * (W / 2 - 0.25), 0, CZ - 0.1), yellow)
        box("guide_shoe", (0.12, 0.14, 0.12), (sx * (W / 2 - 0.2), 0, CZ + 0.3), steel)
    for i in range(6):
        box("cabin_rib", (W - 0.4, 0.04, 0.06), (0, -0.8 + i * 0.32, CZ - 0.15), dark_steel)
    strobe_m = emission_mat("strobe", (1.0, 0.5, 0.05), 0)
    cyl("strobe_lamp", 0.05, 0.06, (0.6, -0.6, CZ - 0.16), strobe_m, verts=12)
    amber = light("POINT", (0.6, -0.6, CZ - 0.3), 0, (1.0, 0.45, 0.06), size=0.08, name="strobe_light")
    # caged pit work lamp (practical) + cool fill so concrete and rails read
    cyl("pit_lamp", 0.04, 0.12, (-1.2, 0.7, 1.9), emission_mat("pit_bulb", (1.0, 0.85, 0.6), 40), rot=(0, math.radians(90), 0))
    light("POINT", (-1.1, 0.7, 1.9), 25, (1.0, 0.8, 0.55), size=0.05, name="pit_work_lamp")
    up = light("SPOT", (0.2, -0.3, 0.3), 260, (0.55, 0.7, 1.0), size=0.15, spot=(math.radians(60), 0.6), name="up_fill")
    up.rotation_euler = (math.radians(180), 0, 0)
    light("SPOT", (0.3, 0.2, H - 1), 2500, (0.6, 0.75, 1.0), size=0.2, spot=(math.radians(35), 0.4),
          name="top_work_light")
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, H / 2))
    vol = bpy.context.object
    vol.name = "dust_volume"
    vol.scale = (W, D, H)
    vm = bpy.data.materials.new("dust")
    nt = vm.node_tree
    nt.nodes.clear()
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Density"].default_value = 0.02
    pv.inputs["Anisotropy"].default_value = 0.4
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(pv.outputs[0], out.inputs["Volume"])
    vol.data.materials.append(vm)
    sc.eevee.volumetric_tile_size = "8"
    sc.eevee.volumetric_samples = 48
    sc.eevee.volumetric_end = 40
    world_gradient((0.0, 0.0, 0.0), (0.0, 0.0, 0.0), 0.0)
    cam = camera(lens=24, fstop=5.6, focus=5.0)
    sem = strobe_m.node_tree.nodes["Emission"]
    T = frames / FPS

    def anim(f, t):
        p = ease(t / T)
        loc = Vector((0.7, -0.75, 0.5)).lerp(Vector((0.6, -0.65, 1.5)), p)
        key_cam(cam, f, loc, Vector((0.0, 0.2, CZ + 1.5)), roll=math.radians(5 - 3 * p))
        on = 1.0 if (t % 0.9) < 0.18 else 0.0
        amber.data.energy = 60 * on + 3
        amber.data.keyframe_insert("energy", frame=f)
        sem.inputs["Strength"].default_value = 80 * on + 1.5
        sem.inputs["Strength"].keyframe_insert("default_value", frame=f)
        cab.location.z = CZ - 0.03 * math.exp(-t * 3) * math.sin(t * 14)
        cab.keyframe_insert("location", frame=f)
    bake(frames, anim)
    sc.view_settings.exposure = 1.0
    return sc


# ------------------------------------------------------------------ P06 command center
def build_P06(frames):
    sc = reset("P06_COMMAND_CENTER", frames)
    wall = mat("office_wall", (0.5, 0.47, 0.43), 0.85)
    floor = mat("office_floor", (0.16, 0.11, 0.075), 0.3, coat=0.3)
    desk = mat("desk_top", (0.24, 0.15, 0.09), 0.35, coat=0.4)
    black = mat("monitor_black", (0.01, 0.01, 0.012), 0.3, 0.4)
    metal = mat("brushed_metal", (0.5, 0.5, 0.52), 0.3, 1.0)
    box("floor", (10, 10, 0.1), (0, 0, -0.05), floor)
    box("wall_back", (10, 0.1, 3.2), (0, 1.6, 1.6), wall)
    box("wall_left_lo", (0.1, 10, 0.9), (-2.6, 0, 0.45), wall)
    box("wall_left_hi", (0.1, 10, 0.5), (-2.6, 0, 2.95), wall)
    for y in (-3, -1.6, -0.2, 1.2):
        box("win_mullion", (0.12, 0.08, 1.8), (-2.6, y, 1.8), metal)
    box("desk", (1.8, 0.85, 0.05), (0, 0.6, 0.75), desk, bevel=0.01)
    for sx in (-0.85, 0.85):
        box("desk_leg", (0.05, 0.75, 0.73), (sx, 0.6, 0.365), metal)
    MW, MH = 0.6, 0.3375
    mz = 0.75 + 0.12 + MH / 2
    box("monitor_body", (MW + 0.02, 0.025, MH + 0.02), (0, 0.78, mz), black, bevel=0.004)
    plane("monitor_screen", MW, MH, (0, 0.766, mz), (math.radians(90), 0, 0),
          image_emission_mat("dashboard", os.path.join(TEX, "dashboard.png"), 1.6))
    box("monitor_neck", (0.05, 0.03, 0.14), (0, 0.8, 0.83), metal)
    box("monitor_foot", (0.22, 0.16, 0.012), (0, 0.78, 0.78), metal)
    box("keyboard", (0.42, 0.13, 0.015), (0, 0.42, 0.785), mat("kb", (0.06, 0.06, 0.065), 0.5))
    cyl("cup", 0.04, 0.095, (0.42, 0.45, 0.82), mat("cup", (0.85, 0.83, 0.8), 0.3))
    box("notepad", (0.15, 0.21, 0.01), (-0.45, 0.42, 0.78), mat("paper", (0.85, 0.84, 0.8), 0.9), rot=(0, 0, -0.15))
    cyl("plant_pot", 0.12, 0.24, (1.15, 1.2, 0.12), mat("pot", (0.25, 0.22, 0.2), 0.8))
    leaf = mat("leaf", (0.03, 0.14, 0.04), 0.6)
    rng = random.Random(3)
    for i in range(14):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=(1.15 + rng.uniform(-0.15, 0.15),
                                                                     1.2 + rng.uniform(-0.15, 0.15),
                                                                     0.45 + rng.uniform(0, 0.6)))
        o = bpy.context.object
        o.scale = (1, 0.35, 0.6)
        o.rotation_euler = (rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3))
        o.data.materials.append(leaf)
    chair = mat("chair", (0.04, 0.04, 0.045), 0.7)
    box("chair_back", (0.5, 0.06, 0.65), (0.95, 0.1, 1.05), chair, bevel=0.04, rot=(0, 0, math.radians(35)))
    box("chair_seat", (0.5, 0.5, 0.08), (0.85, 0.3, 0.5), chair, bevel=0.03, rot=(0, 0, math.radians(35)))
    box("shelf", (1.2, 0.3, 0.03), (-1.2, 1.45, 1.6), desk)
    for i in range(7):
        box("binder", (0.06, 0.25, 0.3), (-1.65 + i * 0.08, 1.45, 1.77),
            mat(f"binder{i}", [(0.05, 0.15, 0.35), (0.35, 0.05, 0.05), (0.1, 0.1, 0.1)][i % 3], 0.6))
    light("SUN", (0, 0, 5), 3.0, (1.0, 0.76, 0.5), rot=(math.radians(62), 0, math.radians(-75)), name="morning_sun")
    light("AREA", (-2.4, -0.4, 1.8), 50, (0.75, 0.85, 1.0), size=3, rot=(0, math.radians(-90), 0), name="sky_fill",
          shadow=False)
    world_gradient((0.6, 0.55, 0.5), (0.25, 0.38, 0.65), 0.35)
    cam = camera(lens=35, fstop=2.2, focus=0.6)
    T = frames / FPS

    def anim(f, t):
        p = ease(min(1.0, t / (T * 0.82)))
        target = Vector((0, 0.77, mz - 0.005))
        loc = Vector((0.4, -0.7, 1.22)).lerp(Vector((0.0, 0.5, mz + 0.004)), p)
        key_cam(cam, f, loc, target)
        cam.data.dof.focus_distance = (target - loc).length
        cam.data.dof.keyframe_insert("focus_distance", frame=f)
    bake(frames, anim)
    sc.view_settings.exposure = -0.6
    return sc


# ------------------------------------------------------------------ entry
def build(shot_id, tl):
    s = next(x for x in tl["shots"] if x["id"] == shot_id)
    frames = s["frames"]
    if shot_id == "P01_CITY_NIGHT":
        return build_P01(frames)
    if shot_id == "P02_BEDROOM_2AM":
        return build_P02(frames, [o for o, n in s.get("sfx", []) if n == "vibrate"])
    if shot_id == "P03_PHONE_ALERT":
        rel = [l["start"] - s["start"] for l in s["lines"]]
        t0 = rel[0] if rel else 0.5
        return build_P03(frames, [t0 + 0.8, t0 + 3.0, t0 + 5.2, t0 + 7.0])
    if shot_id == "P04_WINDOW_RAJESH":
        return build_P04(frames)
    if shot_id == "P05_SHAFT_STUCK":
        return build_P05(frames)
    if shot_id == "P06_COMMAND_CENTER":
        return build_P06(frames)
    raise SystemExit("unknown shot " + shot_id)


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--shot")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--save", action="store_true", help="write aiec/build/proof/blend/<SHOT>.blend")
    a = ap.parse_args(argv)
    tl = json.load(open(os.path.join(BUILD, "timeline.json"), encoding="utf8"))
    ids = [s["id"] for s in tl["shots"]] if a.all else [a.shot]
    os.makedirs(os.path.join(BUILD, "blend"), exist_ok=True)
    for sid in ids:
        build(sid, tl)
        bpy.context.scene.frame_set(1)
        if a.save:
            p = os.path.join(BUILD, "blend", sid + ".blend")
            bpy.ops.wm.save_as_mainfile(filepath=p, compress=True)
            print("saved", p)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
