# -*- coding: utf-8 -*-
"""Shared 3D building blocks for "एका लिफ्टची गोष्ट" (Blender 5.3, bpy).

Scenes import this:  sys.path.insert(0, <repo>/film3d/lib); import aiec3d as A
Materials live in A.M after A.build_materials(); 1 unit = 1 m; characters face -Y in local space.
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
ASSETS = os.path.join(ROOT, "film3d", "assets")
SIGN = os.path.join(ASSETS, "sign_sahyadri.png")
FPS = 24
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
    # interiors, props and more wardrobe
    M["bindi"] = mat("M_Bindi", (0.6, 0.02, 0.03), 0.4)
    M["idcard"] = mat("M_IDCard", (0.9, 0.9, 0.88), 0.4)
    M["lanyard"] = mat("M_Lanyard", (0.05, 0.15, 0.45), 0.6)
    M["salwar_teal"] = mat("M_Kurta_Teal", (0.05, 0.32, 0.33), 0.75)
    M["leggings"] = mat("M_Leggings", (0.82, 0.80, 0.74), 0.8)
    M["jeans"] = mat("M_Jeans", (0.10, 0.16, 0.30), 0.85)
    M["shirt_maroon"] = mat("M_Shirt_Maroon", (0.38, 0.06, 0.08), 0.8)
    M["shirt_check"] = grime(mat("M_Shirt_Check", (0.70, 0.62, 0.45), 0.8), 60.0, 0.3)
    M["wall_office"] = grime(mat("M_Wall_Office", (0.78, 0.74, 0.66), 0.9), 3.0, 0.08)
    M["wall_aiec"] = grime(mat("M_Wall_AIEC", (0.82, 0.83, 0.84), 0.9), 3.0, 0.06)
    M["accent_aiec"] = mat("M_Accent_AIEC", (0.05, 0.20, 0.42), 0.6)
    M["ceiling"] = mat("M_Ceiling", (0.88, 0.88, 0.86), 0.95)
    M["floor_tile"] = grime(mat("M_Floor_Tile", (0.70, 0.66, 0.60), 0.25), 2.0, 0.1)
    M["wood"] = grime(mat("M_Wood_Desk", (0.33, 0.18, 0.09), 0.45), 40.0, 0.25)
    M["wood_light"] = grime(mat("M_Wood_Light", (0.62, 0.48, 0.32), 0.5), 40.0, 0.2)
    M["leather"] = mat("M_Chair_Leather", (0.04, 0.035, 0.03), 0.45)
    M["metal_dark"] = mat("M_Metal_Dark", (0.12, 0.12, 0.13), 0.35, 1.0)
    M["paper"] = mat("M_Paper", (0.92, 0.91, 0.87), 0.85)
    M["plan_blue"] = mat("M_Blueprint", (0.06, 0.20, 0.45), 0.8)
    M["file_red"] = mat("M_File_Red", (0.55, 0.08, 0.06), 0.7)
    M["file_blue"] = mat("M_File_Blue", (0.08, 0.20, 0.50), 0.7)
    M["file_yellow"] = mat("M_File_Yellow", (0.75, 0.55, 0.10), 0.7)
    M["file_green"] = mat("M_File_Green", (0.10, 0.40, 0.18), 0.7)
    M["phone_body"] = mat("M_Phone", (0.02, 0.02, 0.025), 0.25, 0.3)
    M["fan"] = mat("M_Fan", (0.85, 0.84, 0.80), 0.4)
    M["lampshade"] = mat("M_Lamp", (0.15, 0.15, 0.16), 0.3, 0.8)
    M["bulb_warm"] = mat("M_Bulb", (1, 0.9, 0.7), 0.5, emit=(1.0, 0.75, 0.45), emit_strength=25.0)
    M["panel_light"] = mat("M_Panel", (1, 1, 1), 0.5, emit=(1.0, 0.95, 0.88), emit_strength=6.0)
    M["pot"] = mat("M_Pot", (0.45, 0.20, 0.10), 0.8)
    M["window_frame"] = mat("M_Window_Frame", (0.85, 0.85, 0.82), 0.4)
    M["grill"] = mat("M_Grill", (0.10, 0.10, 0.10), 0.5, 0.8)
    M["night_city"] = mat("M_Night_City", (0.02, 0.02, 0.04), 0.9, emit=(1.0, 0.7, 0.4), emit_strength=0.0)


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
           sleeves="half", glasses=False, moustache=None, pose="stand", hair_style=None, bindi=False,
           id_card=False, width=1.0):
    """A stylised clay-animation figure parented to <name>_Root at the feet (front = -Y).
    pose "sit" puts the hips at chair height with thighs forward. hair_style: None, "bun" or "long".
    Returns (root, parts) with pivots spine, neck, shoulder-1/1, elbow-1/1 and hand-1/1."""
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

    legs = []
    if pose == "sit":
        hip = 0.52 * s
        for side in (-1, 1):
            x = side * 0.095 * s
            legs += [((x, -0.22 * s, hip - 0.01 * s), (0.082 * s, 0.24 * s, 0.085 * s)),
                     ((x * 0.95, -0.45 * s, 0.27 * s), (0.062 * s, 0.066 * s, 0.25 * s))]
        legs.append(((0, -0.02 * s, hip), (0.175 * s, 0.13 * s, 0.11 * s)))
        foot_y = -0.52 * s
    else:
        hip = 0.90 * s if not child else 0.74 * s
        k = hip / 0.90
        for side in (-1, 1):
            x = side * 0.095 * s
            legs += [((x, 0, 0.68 * k), (0.080 * s, 0.085 * s, 0.24 * k)),
                     ((x * 0.95, 0.01, 0.30 * k), (0.062 * s, 0.066 * s, 0.24 * k))]
        legs.append(((0, 0, hip), (0.175 * s, 0.115 * s, 0.11 * s)))
        foot_y = -0.05 * s
    attach(soft_body(f"{name}_Legs", legs, bottom, c, vox), root)
    for side in (-1, 1):
        sh = soft_body(f"{name}_Shoe{side}", [((side * 0.095 * s, foot_y, 0.045 * s), (0.065 * s, 0.13 * s, 0.05 * s))],
                       shoes, c, vox)
        attach(sh, root)
    spine = empty(f"{name}_Spine", root, (0, 0, hip))
    spine.rotation_euler = (stoop, 0, 0)
    parts["spine"] = spine
    th = 0.56 * s if not child else 0.46 * s
    W = width
    torso = [((0, 0, th * 0.66), (0.162 * s * W, 0.098 * s, 0.24 * s)),      # chest, one long soft shape
             ((0, 0.004, th * 0.30), (0.152 * s * W, 0.096 * s, 0.22 * s)),  # belly
             ((0, 0, th * 0.06), (0.158 * s, 0.10 * s, 0.11 * s))]          # hips
    for side in (-1, 1):
        torso.append(((side * 0.135 * s * W, 0, th * 0.84), (0.058 * s, 0.056 * s, 0.05 * s)))  # shoulders
    if kurta:  # long kurta flaring to the knee
        torso += [((0, 0, -0.14 * s), (0.20 * s, 0.13 * s, 0.17 * s)), ((0, 0, -0.32 * s), (0.215 * s, 0.135 * s, 0.10 * s))]
    attach(soft_body(f"{name}_Torso", torso, top, c, vox), spine, "torso")
    arm = 0.62 * s if not child else 0.50 * s
    for side in (-1, 1):
        sp = empty(f"{name}_Shoulder{side}", spine, (side * 0.18 * s * W, 0, th * 0.84))
        parts[f"shoulder{side}"] = sp
        el = empty(f"{name}_Elbow{side}", sp, (0, 0, -arm * 0.48))
        parts[f"elbow{side}"] = el
        up = [((0, 0, -arm * 0.24), (0.045 * s, 0.047 * s, arm * 0.28)),
              ((0, -0.01 * s, -arm * 0.47), (0.04 * s, 0.042 * s, 0.045 * s))]   # elbow cap
        fore = [((0, -0.03 * s, -arm * 0.22), (0.037 * s, 0.039 * s, arm * 0.27))]
        attach(soft_body(f"{name}_UpperArm{side}", up, top, c, vox), sp)
        attach(soft_body(f"{name}_Forearm{side}", fore, top if sleeves == "full" else skin, c, vox), el)
        hand = sphere(f"{name}_Hand{side}", 0.048 * s, (0, -0.05 * s, -arm * 0.50), skin, c, scale=(0.75, 0.9, 1.25), seg=14, rings=8)
        attach(hand, el, f"hand{side}")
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
    if hair_style == "bun":
        attach(sphere(f"{name}_Bun", hr * 0.42, (0, hr * 0.98, hz + hr * 0.05), hair, c, seg=16, rings=10), neck)
    elif hair_style == "long":
        attach(sphere(f"{name}_LongHair", hr, (0, hr * 0.55, hz - hr * 0.95), hair, c, scale=(0.9, 0.4, 1.15)), neck)
    if bindi:
        attach(sphere(f"{name}_Bindi", hr * 0.05, (0, -hr * 0.975, hz + hr * 0.3), M["bindi"], c, seg=8, rings=6), neck)
    if id_card:
        attach(box(f"{name}_IDCard", (0.065 * s, 0.008 * s, 0.09 * s), (0, -0.11 * s, th * 0.52), M["idcard"], c), spine)
        attach(cone(f"{name}_Lanyard", 0.006 * s, 0.006 * s, th * 0.42, (0, -0.105 * s, th * 0.78), M["lanyard"], c,
                    seg=6, rot=(math.radians(-6), 0, 0)), spine)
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





# ----------------------------------------------------------------- scene plumbing

def scene_args(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", required=True)
    ap.add_argument("--frames", type=int, default=None)
    ap.add_argument("--lipsync", default=None, help="viseme plan from make_scene (MPFB characters)")
    return ap.parse_args(argv)


def new_scene(frames):
    sc = bpy.context.scene
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, frames
    return sc


def save_and_report(path):
    import json
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(path))
    tris = 0
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in bpy.data.objects:
        if ob.type == "MESH":
            ev = ob.evaluated_get(dg)
            me = ev.to_mesh()
            me.calc_loop_triangles()
            tris += len(me.loop_triangles)
            ev.to_mesh_clear()
    sc = bpy.context.scene
    print("@@JSON@@" + json.dumps({"saved": path, "objects": len(bpy.data.objects), "materials": len(bpy.data.materials),
                                   "triangles": tris, "frames": sc.frame_end}))


def street_trees(c):
    for i, (x, y, h, leaf) in enumerate([(-9.5, -8.5, 7.5, "leaf2"), (11.5, -10.5, 6.5, "leaf"),
                                          (-12.5, -15.5, 8.0, "leaf"), (16.0, -16.0, 7.0, "leaf2"),
                                          (-18.0, -4.0, 9.0, "leaf")]):
        tree(f"Tree{i}", (x, y, 0), h, c, leaf)


def keyed_camera(c, keys, fstop=4.0, name="CAM_Main"):
    """keys: [(frame, cam_location, target_location, lens_mm), ...]; the camera tracks an empty."""
    cd = bpy.data.cameras.new(name)
    cd.sensor_fit = "VERTICAL"
    cam = bpy.data.objects.new(name, cd)
    c.objects.link(cam)
    target = bpy.data.objects.new(f"{name}_Target", None)
    c.objects.link(target)
    tr = cam.constraints.new("TRACK_TO")
    tr.target = target
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"
    cd.dof.use_dof = True
    cd.dof.focus_object = target
    cd.dof.aperture_fstop = fstop
    for f, cl, tl, lens in keys:
        key(cam, "location", f, cl)
        key(target, "location", f, tl)
        cd.lens = lens
        cd.keyframe_insert("lens", frame=f)
    bpy.context.scene.camera = cam
    return cam, target


def light(c, name, kind, loc, energy, size=1.0, color=(1, 1, 1), rot=(0, 0, 0)):
    ld = bpy.data.lights.new(name, type=kind)
    ld.energy = energy
    ld.color = color
    if kind == "AREA":
        ld.size = size
    elif kind in ("POINT", "SPOT"):
        ld.shadow_soft_size = size
    ob = bpy.data.objects.new(name, ld)
    c.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def image_mat(name, path, emit=0.0, rough=0.5):
    """Material showing an image (a screen if emit > 0, printed paper otherwise)."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    tex.extension = "CLIP"
    bsdf.inputs["Roughness"].default_value = rough
    if emit > 0:   # a screen: dark glass, little reflection, so the picture keeps its contrast
        bsdf.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1.0)
        bsdf.inputs["Specular IOR Level"].default_value = 0.15
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit
    else:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def picture(name, path, w, h, c, emit=0.0, loc=(0, 0, 0), rot=(math.radians(90), 0, 0), rough=0.5):
    """A w x h plane carrying an image; by default standing upright and facing -Y."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bm.to_mesh(me)
    bm.free()
    uv = me.uv_layers.new(name="UVMap")
    for loop in me.loops:
        co = me.vertices[loop.vertex_index].co
        uv.data[loop.index].uv = (co.x + 0.5, co.y + 0.5)
    me.materials.append(image_mat(f"M_{name}", path, emit, rough))
    ob = bpy.data.objects.new(name, me)
    c.objects.link(ob)
    ob.scale = (w, h, 1)
    ob.rotation_euler = rot
    ob.location = loc
    return ob


def phone(name, screens, c, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), emit=3.0, flip=False):
    """A smartphone whose screen faces +Y in its own space (toward the person holding it in
    front of them). screens: [(image, first_frame), ...] switched by keyed visibility."""
    root = bpy.data.objects.new(f"{name}_Root", None)
    c.objects.link(root)
    root.parent = parent
    root.location = loc
    root.rotation_euler = rot
    body = box(f"{name}_Body", (0.075, 0.009, 0.157), (0, 0, 0), M["phone_body"], c)
    bevel(body, 0.006, 3)
    body.parent = root
    order = sorted(screens, key=lambda t: t[1])
    for i, (img, first) in enumerate(order):
        # both orientations face +Y; flip turns the picture 180 degrees within the screen
        scr = picture(f"{name}_Screen{i}", img, 0.068, 0.147, c, emit=emit, loc=(0, 0.0049, 0),
                      rot=(math.radians(-90), 0, 0) if flip else (math.radians(90), 0, math.radians(180)))
        scr.parent = root
        if len(order) > 1:
            last = order[i + 1][1] - 1 if i + 1 < len(order) else None
            for f, hidden in ((1, first > 1), (first, False)) + (((last + 1, True),) if last else ()):
                scr.hide_render = hidden
                scr.keyframe_insert("hide_render", frame=f)
    return root


def room(c, w, d, h, wall, floor, ceiling=True, window=None, open_side="front"):
    """A box room centred on x=0 from y=-d/2 to y=+d/2, open at the front (-Y) for the camera.
    window: dict(wall="left"|"right"|"back", centre=metres along the wall, width, height, sill)."""
    b = Batch()
    t = 0.15
    b.box(floor, -w / 2 - t, -d / 2 - 3, -t, w / 2 + t, d / 2 + t, 0.0)
    if ceiling:
        b.box("ceiling", -w / 2 - t, -d / 2 - 3, h, w / 2 + t, d / 2 + t, h + t)

    def wall_with_hole(x0, y0, x1, y1, hole):
        if not hole:
            b.box(wall, x0, y0, 0, x1, y1, h)
            return
        along_x = abs(x1 - x0) > abs(y1 - y0)
        a0, a1 = (x0, x1) if along_x else (y0, y1)
        hc, hw, hh, sill = hole["centre"], hole["width"], hole["height"], hole.get("sill", 0.9)
        ha0, ha1 = hc - hw / 2, hc + hw / 2

        def seg(p0, p1, z0, z1):
            if along_x:
                b.box(wall, p0, y0, z0, p1, y1, z1)
            else:
                b.box(wall, x0, p0, z0, x1, p1, z1)
        seg(a0, ha0, 0, h)
        seg(ha1, a1, 0, h)
        seg(ha0, ha1, 0, sill)
        seg(ha0, ha1, sill + hh, h)
        # frame and the classic Indian window grill
        fr = 0.06
        for z0, z1 in ((sill, sill + fr), (sill + hh - fr, sill + hh)):
            seg_frame = (ha0, ha1, z0, z1)
            if along_x:
                b.box("window_frame", seg_frame[0], y0 - 0.02, z0, seg_frame[1], y1 + 0.02, z1)
            else:
                b.box("window_frame", x0 - 0.02, seg_frame[0], z0, x1 + 0.02, seg_frame[1], z1)
        n = int(hw / 0.14)
        for i in range(1, n):
            pa = ha0 + i * hw / n
            if along_x:
                b.box("grill", pa - 0.008, (y0 + y1) / 2 - 0.008, sill, pa + 0.008, (y0 + y1) / 2 + 0.008, sill + hh)
            else:
                b.box("grill", (x0 + x1) / 2 - 0.008, pa - 0.008, sill, (x0 + x1) / 2 + 0.008, pa + 0.008, sill + hh)
        for zz in (sill + hh * 0.33, sill + hh * 0.66):
            if along_x:
                b.box("grill", ha0, (y0 + y1) / 2 - 0.008, zz - 0.008, ha1, (y0 + y1) / 2 + 0.008, zz + 0.008)
            else:
                b.box("grill", (x0 + x1) / 2 - 0.008, ha0, zz - 0.008, (x0 + x1) / 2 + 0.008, ha1, zz + 0.008)

    win = window or {}
    wall_with_hole(-w / 2 - t, d / 2, w / 2 + t, d / 2 + t, win if win.get("wall") == "back" else None)
    wall_with_hole(-w / 2 - t, -d / 2 - 3, -w / 2, d / 2 + t, win if win.get("wall") == "left" else None)
    wall_with_hole(w / 2, -d / 2 - 3, w / 2 + t, d / 2 + t, win if win.get("wall") == "right" else None)
    b.box(wall, -w / 2, d / 2 - 0.12, 0, w / 2, d / 2 - 0.0, 0.1)      # skirting
    return b.flush("ROOM", c)


def desk(c, loc, w=1.6, d=0.8, h=0.76, top="wood"):
    b = Batch()
    x, y, z = loc
    b.box(top, x - w / 2, y - d / 2, z + h - 0.04, x + w / 2, y + d / 2, z + h)
    b.box(top, x - w / 2, y - d / 2 + 0.02, z, x - w / 2 + 0.04, y + d / 2, z + h - 0.04)
    b.box(top, x + w / 2 - 0.04, y - d / 2 + 0.02, z, x + w / 2, y + d / 2, z + h - 0.04)
    b.box(top, x - w / 2 + 0.04, y + d / 2 - 0.04, z + 0.25, x + w / 2 - 0.04, y + d / 2, z + h - 0.04)   # modesty panel
    b.box(top, x + w / 2 - 0.5, y - d / 2 + 0.05, z, x + w / 2 - 0.04, y + d / 2 - 0.04, z + h - 0.04)   # drawers
    return b.flush("DESK", c)


def chair(c, name, loc, rot_z=0.0, back_h=0.62):
    root = bpy.data.objects.new(f"{name}_Root", None)
    c.objects.link(root)
    root.location = loc
    root.rotation_euler = (0, 0, rot_z)
    seat = soft_body(f"{name}_Seat", [((0, 0, 0.48), (0.25, 0.24, 0.05))], M["leather"], c, 0.015)
    back = soft_body(f"{name}_Back", [((0, 0.24, 0.48 + back_h / 2 + 0.05), (0.24, 0.05, back_h / 2))], M["leather"], c, 0.015)
    post = cone(f"{name}_Post", 0.025, 0.025, 0.42, (0, 0, 0.23), M["metal_dark"], c, seg=10)
    base = cone(f"{name}_Base", 0.28, 0.28, 0.03, (0, 0, 0.04), M["metal_dark"], c, seg=5)
    for ob in (seat, back, post, base):
        ob.parent = root
    return root


def shelf(c, loc, w=1.2, h=1.9, d=0.35, rot_z=0.0):
    b = Batch()
    for i in range(5):
        z = i * (h / 4)
        b.box("wood_light", -w / 2, -d / 2, z, w / 2, d / 2, z + 0.03)
    b.box("wood_light", -w / 2, -d / 2, 0, -w / 2 + 0.03, d / 2, h)
    b.box("wood_light", w / 2 - 0.03, -d / 2, 0, w / 2, d / 2, h)
    b.box("wood_light", -w / 2, d / 2 - 0.02, 0, w / 2, d / 2, h)
    files = ["file_red", "file_blue", "file_yellow", "file_green", "file_blue", "file_red"]
    for i in range(4):
        z = i * (h / 4) + 0.03
        x = -w / 2 + 0.06
        while x < w / 2 - 0.12:
            fw = rnd.uniform(0.05, 0.09)
            fh = rnd.uniform(0.25, 0.36)
            b.box(rnd.choice(files), x, -d / 2 + 0.04, z, x + fw, d / 2 - 0.04, z + fh)
            x += fw + rnd.uniform(0.003, 0.02)
    obs = b.flush("SHELF", c)
    root = bpy.data.objects.new("Shelf_Root", None)
    c.objects.link(root)
    root.location = loc
    root.rotation_euler = (0, 0, rot_z)
    for ob in obs:
        ob.parent = root
    return root


def ceiling_fan(c, loc, speed=0.35):
    root = bpy.data.objects.new("Fan_Root", None)
    c.objects.link(root)
    root.location = loc
    rod = cone("Fan_Rod", 0.015, 0.015, 0.4, (0, 0, -0.2), M["fan"], c, seg=8)
    rod.parent = root
    hub = bpy.data.objects.new("Fan_Hub", None)
    c.objects.link(hub)
    hub.parent = root
    hub.location = (0, 0, -0.42)
    motor = sphere("Fan_Motor", 0.12, (0, 0, 0), M["fan"], c, scale=(1, 1, 0.5))
    motor.parent = hub
    for i in range(3):
        a = i * 2 * math.pi / 3
        blade = box(f"Fan_Blade{i}", (0.62, 0.11, 0.008), (math.cos(a) * 0.42, math.sin(a) * 0.42, 0), M["fan"], c)
        blade.rotation_euler = (math.radians(8), 0, a)
        blade.parent = hub
    fc = hub.driver_add("rotation_euler", 2)
    fc.driver.type = "SCRIPTED"
    fc.driver.expression = f"frame*{speed}"
    return root


def desk_lamp(c, loc, energy=25.0, rot_z=0.0):
    root = bpy.data.objects.new("Lamp_Root", None)
    c.objects.link(root)
    root.location = loc
    root.rotation_euler = (0, 0, rot_z)
    base = cone("Lamp_Base", 0.08, 0.09, 0.025, (0, 0, 0.012), M["lampshade"], c, seg=16)
    arm = cone("Lamp_Arm", 0.01, 0.01, 0.42, (0, 0.06, 0.21), M["lampshade"], c, seg=8, rot=(math.radians(-18), 0, 0))
    shade = cone("Lamp_Shade", 0.03, 0.1, 0.12, (0, -0.02, 0.43), M["lampshade"], c, seg=18, rot=(math.radians(-35), 0, 0))
    bulb = sphere("Lamp_Bulb", 0.03, (0, -0.05, 0.40), M["bulb_warm"], c, seg=10, rings=6)
    for ob in (base, arm, shade, bulb):
        ob.parent = root
    lt = light(c, "Lamp_Light", "POINT", (0, -0.05, 0.38), energy, size=0.05, color=(1.0, 0.72, 0.42))
    lt.parent = root
    return root


def notebook(c, name, loc, image, rot_z=0.0, w=0.21, h=0.30):
    """An open notebook lying on a desk with the given page image on top."""
    root = bpy.data.objects.new(f"{name}_Root", None)
    c.objects.link(root)
    root.location = loc
    root.rotation_euler = (0, 0, rot_z)
    cover = box(f"{name}_Cover", (w * 2 + 0.02, h + 0.02, 0.006), (0, 0, 0.003), M["file_blue"], c)
    pages = box(f"{name}_Pages", (w * 2, h, 0.008), (0, 0, 0.01), M["paper"], c)
    top = picture(f"{name}_Page", image, w * 2, h, c, loc=(0, 0, 0.0145), rot=(0, 0, 0), rough=0.8)
    for ob in (cover, pages, top):
        ob.parent = root
    return root


def potted_plant(c, name, loc, size=0.5):
    tex = bpy.data.textures.get("T_Leaves") or bpy.data.textures.new("T_Leaves", type="CLOUDS")
    pot = cone(f"{name}_Pot", size * 0.28, size * 0.34, size * 0.5, (loc[0], loc[1], loc[2] + size * 0.25), M["pot"], c, seg=16)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=size * 0.5)
    g = mesh_obj(f"{name}_Leaves", bm, M["leaf"], c, smooth=True)
    g.location = (loc[0], loc[1], loc[2] + size * 0.95)
    g.scale = (1, 1, 1.25)
    d = g.modifiers.new("Displace", "DISPLACE")
    d.texture = tex
    d.strength = size * 0.35
    return pot


def visibility_keys(ob, ranges, frames):
    """Show ob only during [(first, last), ...] frame ranges."""
    ob.hide_render = True
    ob.keyframe_insert("hide_render", frame=1)
    for a, b in ranges:
        ob.hide_render = False
        ob.keyframe_insert("hide_render", frame=a)
        ob.hide_render = True
        ob.keyframe_insert("hide_render", frame=b + 1)


def world_frame(ob, frame):
    """World matrix of ob at a frame (after parenting and animation)."""
    sc = bpy.context.scene
    sc.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    return ob.evaluated_get(dg).matrix_world.copy()


def screen_view(screen_ob, frame, back=0.35, right=0.0, up=0.0):
    """Camera position looking at a picture/screen plane from in front of it, plus its centre.
    right/up shift the camera in the screen's own axes (for over-the-shoulder framings)."""
    mw = world_frame(screen_ob, frame)
    centre = mw.translation.copy()
    normal = (mw.to_3x3() @ Vector((0, 0, 1))).normalized()     # picture planes face their local +Z
    ax = (mw.to_3x3() @ Vector((1, 0, 0))).normalized()
    ay = (mw.to_3x3() @ Vector((0, 1, 0))).normalized()
    cam = centre + normal * back + ax * right + ay * up
    return tuple(cam), tuple(centre)


def over_shoulder(head_ob, target_ob, frame, behind=0.28, side=0.22, up=0.12, side_axis=(1, 0, 0)):
    """Camera just behind and beside a head, looking past it at target (e.g. the phone screen)."""
    h = world_frame(head_ob, frame).translation.copy()
    t = world_frame(target_ob, frame).translation.copy()
    d = (h - t).normalized()
    cam = h + d * behind + Vector(side_axis).normalized() * side + Vector((0, 0, up))
    return tuple(cam), tuple(t)


def screen_camera(c, name, screen_ob, frame, backs, lens=40, fstop=2.8):
    """A camera squared up to a screen (its up = the screen's up), keyed at [(frame, distance), ...].
    Use for inserts of a phone or monitor held at any angle."""
    mw = world_frame(screen_ob, frame)
    r = mw.to_3x3()
    z = (r @ Vector((0, 0, 1))).normalized()          # out of the screen, toward the camera
    up = r @ Vector((0, 1, 0))
    y = (up - z * up.dot(z)).normalized()
    x = y.cross(z)
    rot = Matrix((x, y, z)).transposed().to_euler()
    centre = mw.translation.copy()
    cd = bpy.data.cameras.new(name)
    cd.sensor_fit = "VERTICAL"
    cd.lens = lens
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new(name, cd)
    c.objects.link(cam)
    cam.rotation_euler = rot
    for f, dist in backs:
        key(cam, "location", f, tuple(centre + z * dist))
        cd.dof.focus_distance = dist
        cd.keyframe_insert("dof.focus_distance", frame=f)
    return cam


# ----------------------------------------------------------------- realistic characters (MPFB2)
# Needs the MPFB extension and the MakeHuman CC0 asset packs (film3d/tools/install_mpfb.sh).

CAST = {
    "Vinayak": dict(phenotype={"gender": 1.0, "age": 0.68, "muscle": 0.5, "weight": 0.62, "height": 0.56, "proportions": 0.55,
                               "race": {"asian": 0.3, "caucasian": 0.5, "african": 0.2}},
                    hair="short02.mhclo", eyebrows="eyebrow006.mhclo", clothes=["male_casualsuit01.mhclo", "shoes02.mhclo"],
                    skin="middleage_asian_male.mhmat", tint=(0.42, 0.24, 0.13), tint_strength=0.5, brightness=-0.06),
    "Nikhil": dict(phenotype={"gender": 1.0, "age": 0.55, "muscle": 0.55, "weight": 0.45, "height": 0.55, "proportions": 0.6,
                              "race": {"asian": 0.3, "caucasian": 0.45, "african": 0.25}},
                   hair="short01.mhclo", eyebrows="eyebrow002.mhclo", clothes=["male_casualsuit03.mhclo", "shoes01.mhclo"],
                   skin="young_asian_male.mhmat", tint=(0.40, 0.22, 0.12), tint_strength=0.55, brightness=-0.08),
    "Swati": dict(phenotype={"gender": 0.0, "age": 0.55, "muscle": 0.45, "weight": 0.48, "height": 0.45, "proportions": 0.6,
                             "cupsize": 0.5, "race": {"asian": 0.3, "caucasian": 0.5, "african": 0.2}},
                  hair="ponytail01.mhclo", eyebrows="eyebrow009.mhclo", clothes=["female_elegantsuit01.mhclo", "shoes04.mhclo"],
                  skin="cutoff3d_indian_female_skin.mhmat", tint=(0.45, 0.27, 0.16), tint_strength=0.15, brightness=0.0),
}


def mpfb():
    from bl_ext.user_default.mpfb.services import HumanService, FaceService, ObjectService
    return HumanService, FaceService, ObjectService


def _darken(ob, rgb=(0.02, 0.016, 0.012), fac=0.85):
    """Pull a MakeHuman asset's texture toward a colour (black hair, etc.)."""
    for slot in ob.material_slots:
        m = slot.material
        if not m or not m.node_tree:
            continue
        nt = m.node_tree
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not bsdf or not bsdf.inputs["Base Color"].is_linked:
            continue
        link = bsdf.inputs["Base Color"].links[0]
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = fac
        nt.links.new(link.from_socket, mix.inputs["A"])
        mix.inputs["B"].default_value = (*rgb, 1.0)
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])


def real_person(name, c, preset=None, loc=(0, 0, 0), rot_z=0.0, **override):
    """A realistic MPFB human from CAST[preset or name] (+ overrides). Returns a dict:
    root (empty to place/turn), rig (armature), body (basemesh, has viseme shape keys), name."""
    HumanService, FaceService, ObjectService = mpfb()
    spec = dict(CAST[preset or name])
    spec.update(override)
    info = HumanService._create_default_human_info_dict()
    info["phenotype"].update(spec["phenotype"])
    info.update({"rig": "default", "eyes": "low-poly.mhclo", "eyebrows": spec["eyebrows"], "eyelashes": "eyelashes01.mhclo",
                 "teeth": "teeth_base.mhclo", "tongue": "tongue01.mhclo", "hair": spec["hair"], "clothes": spec["clothes"],
                 "skin_mhmat": spec["skin"], "skin_material_type": "ENHANCED", "eyes_material_type": "MAKESKIN"})
    before = set(bpy.data.objects)
    body = HumanService.deserialize_from_dict(info, HumanService.get_default_deserialization_settings())
    FaceService.load_targets(body, load_microsoft_visemes=True)
    rig = ObjectService.find_object_of_type_amongst_nearest_relatives(body, "Skeleton")
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:                                   # move everything into the scene collection we were given
        for uc in list(o.users_collection):
            uc.objects.unlink(o)
        c.objects.link(o)
        o.name = o.name.replace("Human", name, 1)
    g = next((n for n in body.material_slots[0].material.node_tree.nodes if n.type == "GROUP"), None)
    if g and "colorMixIn" in g.inputs:
        g.inputs["colorMixIn"].default_value = (*spec["tint"], 1.0)
        g.inputs["colorMixInStrength"].default_value = spec["tint_strength"]
        g.inputs["Brightness"].default_value = spec["brightness"]
    for o in new:
        if o.type == "MESH" and any(k in o.name for k in (spec["hair"].split(".")[0], spec["eyebrows"].split(".")[0])):
            _darken(o)
    root = bpy.data.objects.new(f"{name}_Root", None)
    c.objects.link(root)
    rig.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, rot_z)
    for pb in rig.pose.bones:
        pb.rotation_mode = "XYZ"
    return {"root": root, "rig": rig, "body": body, "name": name}


ARMS_DOWN = {"upperarm01.L": (0, 0, -38), "upperarm01.R": (0, 0, 38), "lowerarm01.L": (12, 0, 0), "lowerarm01.R": (12, 0, 0)}
SEATED = {"upperleg01.L": (-88, 0, 0), "upperleg01.R": (-88, 0, 0), "lowerleg01.L": (95, 0, 0), "lowerleg01.R": (95, 0, 0)}


def pose(person, frame, bones):
    """Key bone rotations (degrees, XYZ, relative to MPFB's rest pose) at a frame."""
    rig = person["rig"]
    for bone, (x, y, z) in bones.items():
        pb = rig.pose.bones[bone]
        pb.rotation_euler = (math.radians(x), math.radians(y), math.radians(z))
        pb.keyframe_insert("rotation_euler", frame=frame)


def apply_visemes(person, cues, start_s, fps=FPS):
    """Key the viseme shape keys from lipsync.py cues ([t, {viseme: weight}]) starting at start_s seconds."""
    kb = person["body"].data.shape_keys.key_blocks
    used = sorted({v for _, d in cues for v in d if v in kb and v != "sil_00"})
    f0 = int(round(start_s * fps)) + 1
    for name in used:
        kb[name].value = 0.0
        kb[name].keyframe_insert("value", frame=max(1, f0 - 2))
    last = {}
    for t, d in cues:
        f = f0 + int(round(t * fps))
        for name in used:
            v = float(d.get(name, 0.0))
            if abs(v - last.get(name, -1)) > 0.02:
                kb[name].value = v
                kb[name].keyframe_insert("value", frame=f)
                last[name] = v
    end = f0 + int(round(cues[-1][0] * fps)) + 2 if cues else f0
    for name in used:
        kb[name].value = 0.0
        kb[name].keyframe_insert("value", frame=end)


def load_lipsync(path):
    import json
    return json.loads(open(path, encoding="utf-8").read()) if path and os.path.exists(path) else []
