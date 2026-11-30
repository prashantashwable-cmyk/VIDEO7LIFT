# -*- coding: utf-8 -*-
"""Scene 01 of "एका लिफ्टची गोष्ट" in 3D, 9:16.

Exterior, Pimpri-Chinchwad, 7 a.m. A new 8-storey building, "सह्याद्री निवास". An old man with a
medicine bag and his grandson stand at the entrance looking at the stairs. The camera cranes up the
facade to the top-floor balcony where the builder, Vinayak, watches.

Build:  blender -b --factory-startup -P film3d/scenes/s01_building.py -- --save film3d/build/s01.blend
Then light it with the blender-time-of-day skill (scene_mood.py --time morning) and render.
Everything is procedural (no downloaded assets); 1 unit = 1 m; the facade faces -Y.
"""
import argparse
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SIGN = os.path.join(ROOT, "film3d", "assets", "sign_sahyadri.png")
FPS = 24
FRAMES = 192            # 8 s
FLOOR_H = 3.0
FLOORS = 8
BW, BD = 16.0, 12.0     # building width (x), depth (y)
rnd = random.Random(7)


# ----------------------------------------------------------------- materials

def mat(name, color, rough=0.6, metal=0.0, emit=None, emit_strength=0.0, image=None):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    if image:
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(image, check_existing=True)
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 0.15
    return m


def grime(m, scale=6.0, amount=0.18):
    """Break up a flat paint colour with noise so walls don't look like plastic."""
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    base = tuple(bsdf.inputs["Base Color"].default_value)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 8.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    dark = tuple(c * (1 - amount) for c in base[:3]) + (1,)
    ramp.color_ramp.elements[0].color = dark
    ramp.color_ramp.elements[1].color = base
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[1].position = 0.7
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return m


M = {}


def build_materials():
    M["paint"] = grime(mat("M_Paint_Cream", (0.80, 0.68, 0.48), 0.85), 4.0, 0.12)
    M["band"] = grime(mat("M_Paint_Terracotta", (0.55, 0.22, 0.12), 0.8), 5.0, 0.15)
    M["glass"] = mat("M_Glass", (0.05, 0.07, 0.09), 0.06, 0.0)
    M["frame"] = mat("M_Frame_Alu", (0.75, 0.75, 0.72), 0.35, 1.0)
    M["steel"] = mat("M_Railing", (0.62, 0.63, 0.64), 0.3, 1.0)
    M["slab"] = grime(mat("M_Concrete", (0.58, 0.56, 0.52), 0.9), 9.0, 0.2)
    M["asphalt"] = grime(mat("M_Asphalt", (0.08, 0.08, 0.085), 0.92), 30.0, 0.3)
    M["paving"] = grime(mat("M_Paving", (0.45, 0.42, 0.38), 0.85), 14.0, 0.25)
    M["wall"] = grime(mat("M_CompoundWall", (0.72, 0.70, 0.64), 0.9), 7.0, 0.2)
    M["tank"] = mat("M_WaterTank", (0.05, 0.12, 0.35), 0.5)
    M["dark"] = mat("M_Lobby_Dark", (0.03, 0.03, 0.03), 0.9)
    M["door"] = mat("M_Door_Wood", (0.30, 0.16, 0.08), 0.55)
    M["sand"] = grime(mat("M_Sand", (0.62, 0.50, 0.33), 1.0), 25.0, 0.25)
    M["brick"] = grime(mat("M_Brick", (0.52, 0.20, 0.12), 0.9), 18.0, 0.25)
    M["bark"] = grime(mat("M_Bark", (0.20, 0.13, 0.08), 0.95), 20.0, 0.3)
    M["leaf"] = grime(mat("M_Leaves", (0.10, 0.25, 0.06), 0.8), 12.0, 0.35)
    M["leaf2"] = grime(mat("M_Leaves_Gulmohar", (0.55, 0.10, 0.04), 0.8), 12.0, 0.3)
    M["sign"] = mat("M_Sign", (1, 1, 1), 0.5, image=SIGN)
    M["curtain_a"] = mat("M_Curtain_A", (0.45, 0.33, 0.16), 0.35)   # curtain seen through glass
    M["curtain_b"] = mat("M_Curtain_B", (0.20, 0.27, 0.33), 0.35)
    M["warm_room"] = mat("M_Room_Warm", (0.2, 0.15, 0.1), 0.9, emit=(1.0, 0.75, 0.45), emit_strength=1.5)
    for n, c in {"n1": (0.85, 0.80, 0.62), "n2": (0.88, 0.86, 0.82), "n3": (0.84, 0.66, 0.55),
                 "n4": (0.70, 0.74, 0.70)}.items():
        M[n] = grime(mat(f"M_Neighbour_{n}", c, 0.85), 3.0, 0.15)
    # people
    M["skin"] = mat("M_Skin", (0.42, 0.26, 0.17), 0.5)
    M["skin_old"] = mat("M_Skin_Old", (0.38, 0.24, 0.16), 0.55)
    M["kurta"] = mat("M_Kurta_White", (0.86, 0.84, 0.78), 0.85)
    M["pyjama"] = mat("M_Pyjama", (0.80, 0.78, 0.72), 0.85)
    M["hair_grey"] = mat("M_Hair_Grey", (0.55, 0.55, 0.53), 0.7)
    M["hair_black"] = mat("M_Hair_Black", (0.02, 0.018, 0.015), 0.45)
    M["shirt_white"] = mat("M_Shirt_School", (0.85, 0.86, 0.88), 0.8)
    M["shorts_navy"] = mat("M_Shorts_Navy", (0.03, 0.05, 0.14), 0.8)
    M["shirt_blue"] = mat("M_Shirt_Blue", (0.30, 0.45, 0.65), 0.75)
    M["trouser"] = mat("M_Trouser_Grey", (0.12, 0.12, 0.13), 0.8)
    M["shoe"] = mat("M_Shoe", (0.05, 0.04, 0.03), 0.4)
    M["chappal"] = mat("M_Chappal", (0.25, 0.15, 0.08), 0.6)
    M["bag"] = mat("M_Cloth_Bag", (0.75, 0.62, 0.30), 0.9)
    M["bagpack"] = mat("M_School_Bag", (0.55, 0.08, 0.06), 0.7)
    M["eye"] = mat("M_Eye", (0.012, 0.008, 0.006), 0.15)
    M["eye_white"] = mat("M_Eye_White", (0.85, 0.83, 0.80), 0.3)
    M["lips"] = mat("M_Lips", (0.30, 0.12, 0.10), 0.5)
    M["moustache_white"] = mat("M_Moustache_White", (0.78, 0.78, 0.76), 0.7)
    M["moustache_black"] = mat("M_Moustache_Black", (0.02, 0.018, 0.015), 0.6)
    M["glasses"] = mat("M_Glasses", (0.05, 0.04, 0.03), 0.3, 0.6)
    M["scooter"] = mat("M_Scooter", (0.55, 0.05, 0.05), 0.3)
    M["seat"] = mat("M_Seat", (0.03, 0.03, 0.03), 0.6)
    M["tyre"] = mat("M_Tyre", (0.02, 0.02, 0.02), 0.8)


# ----------------------------------------------------------------- geometry helpers

class Batch:
    """Accumulate many boxes into one mesh per material (fast to build and render)."""

    def __init__(self):
        self.bms = {}

    def box(self, key, x0, y0, z0, x1, y1, z1):
        bm = self.bms.setdefault(key, bmesh.new())
        cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
        sx, sy, sz = abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1)))

    def cyl(self, key, x, y, z0, z1, r, seg=16):
        bm = self.bms.setdefault(key, bmesh.new())
        h = z1 - z0
        bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h,
                              matrix=Matrix.Translation((x, y, z0 + h / 2)))

    def flush(self, prefix, coll):
        out = []
        for key, bm in self.bms.items():
            me = bpy.data.meshes.new(f"{prefix}_{key}")
            bm.to_mesh(me)
            bm.free()
            me.materials.append(M[key])
            ob = bpy.data.objects.new(f"{prefix}_{key}", me)
            coll.objects.link(ob)
            out.append(ob)
        self.bms = {}
        return out


def coll(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)
    return c


def mesh_obj(name, bm, material, c, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    c.objects.link(ob)
    return ob


def sphere(name, r, loc, material, c, scale=(1, 1, 1), seg=24, rings=12):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    ob = mesh_obj(name, bm, material, c, smooth=True)
    ob.location = loc
    return ob


def cone(name, r1, r2, h, loc, material, c, seg=20, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=h)
    ob = mesh_obj(name, bm, material, c, smooth=True)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def box(name, size, loc, material, c):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((*size, 1)))
    ob = mesh_obj(name, bm, material, c)
    ob.location = loc
    return ob


def bevel(ob, width=0.02, segs=2):
    m = ob.modifiers.new("Bevel", "BEVEL")
    m.width = width
    m.segments = segs
    m.limit_method = "ANGLE"
    return m


# ----------------------------------------------------------------- the building

def window(b, x0, x1, z0, z1, y_face, frame_d=0.08, glass_inset=0.06, curtain=None):
    """A framed window on a facade plane at y=y_face (facing -Y)."""
    t = 0.07
    b.box("frame", x0, y_face - frame_d, z0, x1, y_face + 0.02, z0 + t)
    b.box("frame", x0, y_face - frame_d, z1 - t, x1, y_face + 0.02, z1)
    b.box("frame", x0, y_face - frame_d, z0, x0 + t, y_face + 0.02, z1)
    b.box("frame", x1 - t, y_face - frame_d, z0, x1, y_face + 0.02, z1)
    xm = (x0 + x1) / 2
    b.box("frame", xm - t / 2, y_face - frame_d * 0.7, z0, xm + t / 2, y_face + 0.02, z1)
    gy0, gy1 = y_face - 0.022, y_face - 0.006   # pane just in front of the wall face
    if curtain:
        cx1 = x0 + (x1 - x0) * rnd.uniform(0.3, 0.6)
        b.box(curtain, x0, gy0, z0, cx1, gy1, z1)
        b.box("glass", cx1, gy0, z0, x1, gy1, z1)
    else:
        b.box("glass", x0, gy0, z0, x1, gy1, z1)


def build_building(c):
    b = Batch()
    x0, x1 = -BW / 2, BW / 2
    H = FLOORS * FLOOR_H
    # core volume, slightly recessed behind the balcony line
    b.box("paint", x0, 0.0, 0.0, x1, BD, H)
    # parapet and roof
    b.box("paint", x0, 0.0, H, x1, 0.25, H + 1.0)
    b.box("paint", x0, BD - 0.25, H, x1, BD, H + 1.0)
    b.box("paint", x0, 0.0, H, x0 + 0.25, BD, H + 1.0)
    b.box("paint", x1 - 0.25, 0.0, H, x1, BD, H + 1.0)
    b.box("band", x0 - 0.05, -0.05, H + 0.95, x1 + 0.05, BD + 0.05, H + 1.1)
    # stair/lift core rising above the roof
    b.box("paint", -1.8, 4.0, H, 1.8, 8.0, H + 3.2)
    b.box("band", -1.9, 3.9, H + 3.2, 1.9, 8.1, H + 3.4)
    # floor bands on the facade
    for f in range(1, FLOORS + 1):
        z = f * FLOOR_H
        b.box("band", x0 - 0.06, -0.12, z - 0.18, x1 + 0.06, 0.02, z)
    # vertical terracotta fins framing the centre stair column
    for fx in (-2.0, 1.75):
        b.box("band", fx, -0.35, FLOOR_H, fx + 0.25, 0.0, H + 1.0)
    for f in range(FLOORS):
        z = f * FLOOR_H
        # centre column: stair windows (ground floor is the entrance)
        if f > 0:
            window(b, -1.2, 1.2, z + 1.0, z + 2.3, 0.0)
        for side in (-1, 1):
            bx0, bx1 = (x0 + 1.0, -2.6) if side < 0 else (2.4, x1 - 1.0)
            if f == 0:
                # ground floor: windows of the society office / flats
                window(b, bx0 + 0.6, bx0 + 2.4, z + 0.9, z + 2.3, 0.0, curtain="curtain_a")
                window(b, bx1 - 2.4, bx1 - 0.6, z + 0.9, z + 2.3, 0.0, curtain="curtain_b")
                continue
            # balcony slab + railing
            b.box("slab", bx0, -1.4, z - 0.02, bx1, 0.0, z + 0.14)
            b.box("band", bx0, -1.45, z - 0.12, bx1, -1.35, z + 0.16)
            rail_y = -1.35
            b.box("steel", bx0, rail_y - 0.03, z + 1.02, bx1, rail_y + 0.03, z + 1.08)
            b.box("steel", bx0, rail_y - 0.015, z + 0.55, bx1, rail_y + 0.015, z + 0.58)
            n = int((bx1 - bx0) / 0.12)
            for i in range(n + 1):
                px = bx0 + i * (bx1 - bx0) / n
                b.box("steel", px - 0.012, rail_y - 0.012, z + 0.14, px + 0.012, rail_y + 0.012, z + 1.04)
            for ex in (bx0, bx1):  # side rails
                b.box("steel", ex - 0.02, -1.35, z + 1.02, ex + 0.02, 0.0, z + 1.08)
            # sliding door to the flat + a side window
            curtain = rnd.choice(["curtain_a", "curtain_b", None, None])
            window(b, bx0 + 0.4, bx0 + 2.6, z + 0.15, z + 2.4, 0.0, curtain=curtain)
            window(b, bx1 - 1.6, bx1 - 0.4, z + 1.0, z + 2.2, 0.0, curtain=rnd.choice(["curtain_a", None]))
            if rnd.random() < 0.18:  # a room with a warm light on at 7 a.m.
                b.box("warm_room", bx0 + 0.5, -0.03, z + 0.25, bx0 + 1.45, -0.024, z + 2.3)
        # side facades
        if f > 0:
            for yy in (2.0, 6.0, 9.5):
                for xs, face in ((x0, -1), (x1, 1)):
                    gx = xs - 0.0 if face < 0 else xs
                    b.box("glass", gx - 0.02 if face < 0 else gx - 0.0, yy, z + 1.0, gx + (0.0 if face < 0 else 0.02), yy + 1.4, z + 2.3)
                    b.box("frame", gx - 0.06 if face < 0 else gx, yy - 0.06, z + 2.3, gx + (0.0 if face < 0 else 0.06), yy + 1.46, z + 2.38)
    # entrance: steps, canopy, door opening, a glimpse of the stairs inside
    for i in range(4):
        b.box("slab", -1.6, -2.2 + i * 0.32, 0.0, 1.6, 0.0, 0.16 * (i + 1))
    b.box("dark", -1.3, -0.02, 0.64, 1.3, 0.05, 2.8)
    b.box("door", -1.3, 0.05, 0.64, -0.15, 0.12, 2.75)       # one leaf open
    b.box("slab", -2.1, -2.0, 2.9, 2.1, 0.0, 3.05)             # canopy
    b.box("band", -2.1, -2.06, 2.82, 2.1, -1.94, 3.12)
    for i in range(7):  # stairs seen through the door
        b.box("slab", -1.1, 0.4 + i * 0.3, 0.64 + i * 0.17, 1.1, 3.0, 0.64 + (i + 1) * 0.17)
    # water tank on the roof
    b.cyl("tank", -5.0, 8.5, H, H + 1.6, 0.8, 24)
    b.cyl("tank", 4.5, 8.5, H, H + 1.6, 0.8, 24)
    objs = b.flush("BLD", c)
    for ob in objs:
        if ob.name.endswith(("paint", "band", "slab")):
            bevel(ob, 0.015, 1)
    # name board with the shaped Marathi text
    sign = bpy.data.meshes.new("SignBoard")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bm.to_mesh(sign)
    bm.free()
    uv = sign.uv_layers.new(name="UVMap")
    for loop in sign.loops:
        co = sign.vertices[loop.vertex_index].co
        uv.data[loop.index].uv = (co.x + 0.5, co.y + 0.5)
    sign.materials.append(M["sign"])
    so = bpy.data.objects.new("SignBoard", sign)
    c.objects.link(so)
    so.scale = (3.6, 0.9, 1)
    so.rotation_euler = (math.radians(90), 0, 0)
    so.location = (0, -2.09, 3.5)
    return objs + [so]


def build_surroundings(c):
    b = Batch()
    # ground: road, compound paving, footpath kerb
    b.box("asphalt", -120, -60, -0.05, 120, -12.5, 0.0)
    b.box("paving", -40, -12.5, -0.05, 40, 60, 0.0)
    b.box("slab", -40, -13.0, 0.0, 40, -12.5, 0.18)            # kerb
    # compound wall with a gate gap in front of the entrance
    for xa, xb in ((-14, -2.5), (2.5, 14)):
        b.box("wall", xa, -12.4, 0.0, xb, -12.2, 1.5)
        b.box("band", xa, -12.45, 1.5, xb, -12.15, 1.6)
    for gx in (-2.5, 2.5):
        b.box("band", gx - 0.25, -12.55, 0.0, gx + 0.25, -12.05, 2.0)
    b.box("wall", -14.2, -12.4, 0.0, -14.0, 12, 1.5)
    b.box("wall", 14.0, -12.4, 0.0, 14.2, 12, 1.5)
    # construction leftovers: bricks, cement bags
    for i in range(5):
        for j in range(3):
            for k in range(4):
                b.box("brick", 7.0 + i * 0.24, -7.0 + j * 0.12, k * 0.075, 7.22 + i * 0.24, -6.9 + j * 0.12, k * 0.075 + 0.07)
    # neighbours and a hazy city behind
    def tower(key, xa, ya, w, d, floors):
        h = floors * 3.0
        b.box(key, xa, ya, 0, xa + w, ya + d, h)
        for f in range(1, floors):
            z = f * 3.0
            b.box("band", xa - 0.05, ya - 0.05, z - 0.12, xa + w + 0.05, ya + 0.02, z)
            nw = int(w / 2.2)
            for i in range(nw):
                wx = xa + 0.6 + i * (w - 1.2) / max(1, nw)
                b.box("glass", wx, ya - 0.03, z + 1.0, wx + 1.2, ya + 0.0, z + 2.2)
        b.box(key, xa - 0.1, ya - 0.1, h, xa + w + 0.1, ya + d + 0.1, h + 0.8)
    tower("n1", -34, 2, 14, 12, 6)
    tower("n2", 20, -2, 12, 14, 9)
    tower("n3", -26, 30, 16, 12, 11)
    tower("n4", 10, 34, 14, 12, 7)
    for i in range(16):
        xa = rnd.uniform(-90, 90)
        ya = rnd.uniform(60, 150)
        tower(rnd.choice(["n1", "n2", "n3", "n4"]), xa, ya, rnd.uniform(10, 20), rnd.uniform(10, 16), rnd.randint(4, 14))
    # far ground so the horizon never shows the sky's dark lower half
    b.box("paving", -400, 60, -0.06, 400, 400, -0.01)
    objs = b.flush("ENV", c)
    # sand pile
    sp = cone("SandPile", 1.6, 0.05, 1.0, (9.5, -9.0, 0.45), M["sand"], c, seg=32)
    sp.scale = (1.0, 0.8, 1.0)
    return objs + [sp]


def tree(name, loc, height, c, leaf="leaf"):
    bark = cone(f"{name}_Trunk", 0.22, 0.12, height * 0.55, (loc[0], loc[1], height * 0.275), M["bark"], c, seg=10)
    tex = bpy.data.textures.get("T_Leaves") or bpy.data.textures.new("T_Leaves", type="CLOUDS")
    tex.noise_scale = 0.35
    for i in range(7):
        r = height * rnd.uniform(0.16, 0.24)
        p = (loc[0] + rnd.uniform(-1, 1) * height * 0.22, loc[1] + rnd.uniform(-1, 1) * height * 0.22,
             height * rnd.uniform(0.62, 0.9))
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
        ob = mesh_obj(f"{name}_Crown{i}", bm, M[leaf], c, smooth=True)
        ob.location = p
        d = ob.modifiers.new("Displace", "DISPLACE")
        d.texture = tex
        d.strength = r * 0.55
        d.texture_coords = "GLOBAL"
    return bark


# ----------------------------------------------------------------- people

def hair_cap(name, r, center, material, c):
    """Hair as a shell over the head, cut by a plane that sits above the eyes at the front
    and low at the back, so the hairline reads from any angle."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=16, radius=r * 1.07)
    bmesh.ops.scale(bm, vec=Vector((0.93, 1.04, 1.13)), verts=bm.verts)
    cut = [v for v in bm.verts if v.co.z < (0.02 * r - 0.42 * v.co.y)]
    bmesh.ops.delete(bm, geom=cut, context="VERTS")
    ob = mesh_obj(name, bm, material, c, smooth=True)
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = r * 0.06
    ob.location = center
    return ob


def ellipsoid(bm, center, radii, rot=(0, 0, 0), seg=20, rings=12):
    geom = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    vs = geom["verts"]
    bmesh.ops.scale(bm, vec=Vector(radii), verts=vs)
    from mathutils import Euler
    bmesh.ops.rotate(bm, verts=vs, cent=(0, 0, 0), matrix=Euler(rot).to_matrix())
    bmesh.ops.translate(bm, vec=Vector(center), verts=vs)


def soft_body(name, blobs, material, c, voxel):
    """Overlapping ellipsoids fused by a voxel remesh into one smooth clay-like surface."""
    bm = bmesh.new()
    for blob in blobs:
        ellipsoid(bm, *blob)
    ob = mesh_obj(name, bm, material, c, smooth=True)
    rm = ob.modifiers.new("Fuse", "REMESH")
    rm.mode = "VOXEL"
    rm.voxel_size = voxel
    rm.use_smooth_shade = True
    sm = ob.modifiers.new("Soften", "SMOOTH")
    sm.factor = 0.75
    sm.iterations = 8
    return ob


def torus(name, R, r, loc, rot, material, c, seg=24, ring=8):
    bm = bmesh.new()
    verts = []
    for i in range(seg):
        u = 2 * math.pi * i / seg
        row = []
        for j in range(ring):
            v = 2 * math.pi * j / ring
            row.append(bm.verts.new(((R + r * math.cos(v)) * math.cos(u), (R + r * math.cos(v)) * math.sin(u), r * math.sin(v))))
        verts.append(row)
    for i in range(seg):
        for j in range(ring):
            bm.faces.new((verts[i][j], verts[(i + 1) % seg][j], verts[(i + 1) % seg][(j + 1) % ring], verts[i][(j + 1) % ring]))
    ob = mesh_obj(name, bm, material, c, smooth=True)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def person(name, c, height, top, bottom, skin, hair, shoes, kurta=False, stoop=0.0, child=False,
           sleeves="half", glasses=False, moustache=None):
    """A stylised clay-animation figure parented to <name>_Root at the feet (front = -Y).
    Returns (root, parts) with pivots spine, neck, shoulder-1/1 and hand-1/1 for animation."""
    root = bpy.data.objects.new(f"{name}_Root", None)
    c.objects.link(root)
    s = height / (1.75 if not child else 1.45)
    vox = 0.011 * s
    parts = {}

    def empty(nm, parent, loc):
        e = bpy.data.objects.new(nm, None)
        c.objects.link(e)
        e.parent = parent
        e.location = loc
        return e

    def attach(ob, parent, key=None):
        ob.parent = parent
        if key:
            parts[key] = ob
        return ob

    hip = 0.90 * s if not child else 0.74 * s
    k = hip / 0.90
    # legs + pelvis (bottom material)
    legs = []
    for side in (-1, 1):
        x = side * 0.095 * s
        legs += [((x, 0, 0.68 * k), (0.080 * s, 0.085 * s, 0.24 * k)),
                 ((x * 0.95, 0.01, 0.30 * k), (0.062 * s, 0.066 * s, 0.24 * k))]
    legs.append(((0, 0, hip), (0.175 * s, 0.115 * s, 0.11 * s)))
    attach(soft_body(f"{name}_Legs", legs, bottom, c, vox), root)
    for side in (-1, 1):
        sh = soft_body(f"{name}_Shoe{side}", [((side * 0.095 * s, -0.05 * s, 0.045 * s), (0.065 * s, 0.13 * s, 0.05 * s))],
                       shoes, c, vox)
        attach(sh, root)
    spine = empty(f"{name}_Spine", root, (0, 0, hip))
    spine.rotation_euler = (stoop, 0, 0)
    parts["spine"] = spine
    th = 0.56 * s if not child else 0.46 * s
    torso = [((0, 0, th * 0.66), (0.162 * s, 0.098 * s, 0.24 * s)),      # chest, one long soft shape
             ((0, 0.004, th * 0.30), (0.152 * s, 0.096 * s, 0.22 * s)),  # belly
             ((0, 0, th * 0.06), (0.158 * s, 0.10 * s, 0.11 * s))]      # hips
    for side in (-1, 1):
        torso.append(((side * 0.135 * s, 0, th * 0.84), (0.058 * s, 0.056 * s, 0.05 * s)))  # shoulders
    if kurta:  # long kurta flaring to the knee
        torso += [((0, 0, -0.14 * s), (0.20 * s, 0.13 * s, 0.17 * s)), ((0, 0, -0.32 * s), (0.215 * s, 0.135 * s, 0.10 * s))]
    attach(soft_body(f"{name}_Torso", torso, top, c, vox), spine, "torso")
    arm = 0.62 * s if not child else 0.50 * s
    for side in (-1, 1):
        sp = empty(f"{name}_Shoulder{side}", spine, (side * 0.18 * s, 0, th * 0.84))
        parts[f"shoulder{side}"] = sp
        up = [((0, 0, -arm * 0.24), (0.045 * s, 0.047 * s, arm * 0.28))]
        fore = [((0, -0.03 * s, -arm * 0.70), (0.037 * s, 0.039 * s, arm * 0.27))]
        if sleeves == "full":
            attach(soft_body(f"{name}_Arm{side}", up + fore, top, c, vox), sp)
        else:
            attach(soft_body(f"{name}_Sleeve{side}", up, top, c, vox), sp)
            attach(soft_body(f"{name}_Forearm{side}", fore, skin, c, vox), sp)
        hand = sphere(f"{name}_Hand{side}", 0.048 * s, (0, -0.05 * s, -arm * 0.98), skin, c, scale=(0.75, 0.9, 1.25), seg=14, rings=8)
        attach(hand, sp, f"hand{side}")
        sp.rotation_euler = (0, side * math.radians(5), 0)
    neck = empty(f"{name}_Neck", spine, (0, 0, th))
    parts["neck"] = neck
    attach(cone(f"{name}_NeckGeo", 0.052 * s, 0.048 * s, 0.11 * s, (0, 0.005, 0.045 * s), skin, c, seg=14), neck)
    hr = (0.112 if not child else 0.125) * s
    hz = 0.10 * s + hr
    attach(sphere(f"{name}_Head", hr, (0, 0, hz), skin, c, scale=(0.88, 0.98, 1.12), seg=28, rings=16), neck, "head")
    attach(hair_cap(f"{name}_Hair", hr, (0, 0, hz), hair, c), neck)
    attach(sphere(f"{name}_Nose", hr * 0.17, (0, -hr * 0.95, hz - hr * 0.05), skin, c, scale=(0.75, 1.0, 1.25), seg=12, rings=8), neck)
    for side in (-1, 1):
        ex = side * hr * 0.34
        attach(sphere(f"{name}_Ear{side}", hr * 0.2, (side * hr * 0.86, hr * 0.05, hz), skin, c, scale=(0.45, 0.8, 1.1), seg=12, rings=8), neck)
        attach(sphere(f"{name}_EyeW{side}", hr * 0.15, (ex, -hr * 0.80, hz + hr * 0.12), M["eye_white"], c, scale=(1.1, 0.6, 0.9), seg=12, rings=8), neck)
        attach(sphere(f"{name}_Iris{side}", hr * 0.085, (ex, -hr * 0.885, hz + hr * 0.12), M["eye"], c, scale=(1, 0.5, 1), seg=10, rings=6), neck)
        brow = sphere(f"{name}_Brow{side}", hr * 0.16, (ex, -hr * 0.84, hz + hr * 0.34), hair, c, scale=(1.3, 0.35, 0.28), seg=10, rings=6)
        brow.rotation_euler = (0, side * math.radians(-8), 0)
        attach(brow, neck)
    attach(sphere(f"{name}_Mouth", hr * 0.2, (0, -hr * 0.87, hz - hr * 0.42), M["lips"], c, scale=(1.3, 0.35, 0.22), seg=12, rings=6), neck)
    if moustache:
        attach(sphere(f"{name}_Moustache", hr * 0.24, (0, -hr * 0.92, hz - hr * 0.27), M[moustache], c, scale=(1.35, 0.4, 0.3), seg=12, rings=6), neck)
    if glasses:
        for side in (-1, 1):
            attach(torus(f"{name}_Lens{side}", hr * 0.19, hr * 0.018, (side * hr * 0.34, -hr * 0.95, hz + hr * 0.12),
                         (math.radians(90), 0, 0), M["glasses"], c), neck)
        attach(cone(f"{name}_Bridge", hr * 0.015, hr * 0.015, hr * 0.3, (0, -hr * 0.97, hz + hr * 0.16), M["glasses"], c,
                    seg=6, rot=(0, math.radians(90), 0)), neck)
    return root, parts


def scooter(name, loc, rot_z, c):
    """A parked two-wheeler, the most Pune thing in any frame."""
    root = bpy.data.objects.new(f"{name}_Root", None)
    c.objects.link(root)
    root.location = loc
    root.rotation_euler = (0, 0, rot_z)
    body = soft_body(f"{name}_Body", [((0, 0.25, 0.45), (0.22, 0.45, 0.22)), ((0, -0.45, 0.62), (0.16, 0.12, 0.38)),
                                      ((0, 0.15, 0.72), (0.17, 0.38, 0.07))], M["scooter"], c, 0.02)
    body.parent = root
    seat = soft_body(f"{name}_Seat", [((0, 0.25, 0.80), (0.15, 0.36, 0.05))], M["seat"], c, 0.02)
    seat.parent = root
    for y in (-0.55, 0.62):
        w = torus(f"{name}_Wheel{y}", 0.17, 0.06, (0, y, 0.22), (0, math.radians(90), 0), M["tyre"], c, seg=24, ring=10)
        w.parent = root
    bar = cone(f"{name}_Handle", 0.022, 0.022, 0.48, (0, -0.52, 1.02), M["steel"], c, seg=8, rot=(0, math.radians(90), 0))
    bar.parent = root
    lamp = sphere(f"{name}_Lamp", 0.07, (0, -0.6, 0.95), M["frame"], c, seg=12, rings=8)
    lamp.parent = root
    return root


def plants(c):
    """Potted plants on a few balconies."""
    tex = bpy.data.textures.get("T_Leaves") or bpy.data.textures.new("T_Leaves", type="CLOUDS")
    for f in (2, 3, 5, 6):
        for xs in ((-6.0, -4.9) if f % 2 else (3.0, 6.1)):
            if rnd.random() < 0.35:
                continue
            z = f * FLOOR_H + 0.14
            pot = cone(f"Pot_{f}_{xs}", 0.16, 0.2, 0.3, (xs, -1.15, z + 0.15), M["brick"], c, seg=14)
            bm = bmesh.new()
            bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.28)
            g = mesh_obj(f"Plant_{f}_{xs}", bm, M["leaf"], c, smooth=True)
            g.location = (xs, -1.15, z + 0.52)
            d = g.modifiers.new("Displace", "DISPLACE")
            d.texture = tex
            d.strength = 0.18


def key(ob, path, frame, value):
    setattr(ob, path, value)
    ob.keyframe_insert(data_path=path, frame=frame)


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
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", required=True)
    args = ap.parse_args(argv)
    sc = bpy.context.scene
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, FRAMES
    build_materials()
    cb, ce, cp, cc = coll("Building"), coll("Environment"), coll("People"), coll("Camera")
    nb = build_building(cb)
    ne = build_surroundings(ce)
    for i, (x, y, h, leaf) in enumerate([(-9.5, -8.5, 7.5, "leaf2"), (11.5, -10.5, 6.5, "leaf"),
                                          (-12.5, -15.5, 8.0, "leaf"), (16.0, -16.0, 7.0, "leaf2"),
                                          (-18.0, -4.0, 9.0, "leaf")]):
        tree(f"Tree{i}", (x, y, 0), h, ce, leaf)
    build_people(cp)
    scooter("Scooter", (-5.2, -6.2, 0.0), math.radians(25), ce)
    plants(cb)
    build_camera(cc)
    os.makedirs(os.path.dirname(os.path.abspath(args.save)), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.save))
    tris = 0
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in bpy.data.objects:
        if ob.type == "MESH":
            ev = ob.evaluated_get(dg)
            me = ev.to_mesh()
            me.calc_loop_triangles()
            tris += len(me.loop_triangles)
            ev.to_mesh_clear()
    print("@@JSON@@" + __import__("json").dumps({"saved": args.save, "objects": len(bpy.data.objects),
                                                 "materials": len(bpy.data.materials), "triangles": tris,
                                                 "frames": FRAMES}))


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
