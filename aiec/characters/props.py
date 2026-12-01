# -*- coding: utf-8 -*-
"""Procedural character props the CC0 pack lacks: headset, spectacles, helmet, phone.

Each prop is measured from the character's own meshes (eyes, hair, head vertices),
parented to the `head` (or `hand_r`) bone so it follows nods and gestures, and
named <CID>_prop_<name> so shots can hide it.  Built by build_characters.py from
specs.py ("props": [...]) -> it lives in the master CHAR_<ID>.blend (continuity).
"""
import math
import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

import mh


def _world_verts(ob, group=None, thresh=0.5):
    """Evaluated world-space vertices (optionally only those weighted to `group`)."""
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    co = np.array([ev.matrix_world @ v.co for v in me.vertices])
    if group is not None:
        gi = ob.vertex_groups[group].index
        keep = [any(g.group == gi and g.weight >= thresh for g in v.groups) for v in ob.data.vertices]
        co = co[np.array(keep[:len(co)])]
    ev.to_mesh_clear()
    return co


def _mat(name, color, rough=0.45, metal=0.0, alpha=1.0):
    m = mh.simple_material(name, color, roughness=rough, metallic=metal, alpha=alpha)
    if alpha < 1:
        m.surface_render_method = "BLENDED"
    return m


def _curve_obj(name, pts, radius, mat, closed=False, coll=None):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = radius, 3
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (*q, 1)
    sp.use_cyclic_u = closed
    ob = bpy.data.objects.new(name, cu)
    cu.materials.append(mat)
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def _to_mesh(objs, name, coll):
    """Join curve/mesh objects into one mesh object."""
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    mats = []
    for o in objs:
        ev = o.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev)
        me.transform(o.matrix_world)
        offs = len(mats)
        mats += list(me.materials)
        for p in me.polygons:
            p.material_index += offs
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    for o in objs:
        bpy.data.objects.remove(o)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def _parent_bone(ob, arm, bone):
    mw = ob.matrix_world.copy()
    ob.parent, ob.parent_type, ob.parent_bone = arm, "BONE", bone
    bpy.context.view_layer.update()
    ob.matrix_world = mw


def _measure(arm, cid, spec):
    eyes = bpy.data.objects[f"{cid}_high-poly"]
    ev = _world_verts(eyes)
    le, re_ = ev[ev[:, 0] > 0].mean(0), ev[ev[:, 0] < 0].mean(0)
    head = _world_verts(bpy.data.objects[f"{cid}_body"], "head")
    hair = bpy.data.objects.get(f"{cid}_{spec.get('hair')}")
    return {"le": Vector(le), "re": Vector(re_), "head": head,
            "hair": _world_verts(hair) if hair else head}


def spectacles(arm, cid, spec, coll, color=(0.03, 0.025, 0.02)):
    m = _measure(arm, cid, spec)
    frame, glass = _mat(f"{cid}_specs", color, 0.35, 0.3), _mat(f"{cid}_lens", (0.6, 0.65, 0.7), 0.05, alpha=0.05)
    hw, hh, r = 0.025, 0.0175, 0.008
    parts = []
    front_y = min(m["le"].y, m["re"].y) - 0.021
    inner = []
    for e in (m["le"], m["re"]):
        c = Vector((e.x, front_y, e.z + 0.002))
        pts = []
        for k in range(32):
            a = 2 * math.pi * k / 32
            x, z = math.cos(a), math.sin(a)
            x = math.copysign(min(1, abs(x) * 1.25), x) * (hw - r) + r * math.cos(a)
            z = math.copysign(min(1, abs(z) * 1.25), z) * (hh - r) + r * math.sin(a)
            pts.append((c.x + x, c.y, c.z + z))
        parts.append(_curve_obj(f"{cid}_rim", pts, 0.0013, frame, True, coll))
        lens = bpy.data.meshes.new("lens")
        lens.from_pydata([(c.x, c.y + 0.0005, c.z)] + [(p[0], p[1] + 0.0005, p[2]) for p in pts], [],
                         [(0, i + 1, (i + 1) % 32 + 1) for i in range(32)])
        lo = bpy.data.objects.new("lens", lens)
        lens.materials.append(glass)
        coll.objects.link(lo)
        parts.append(lo)
        inner.append(c)
    sgn = 1 if inner[0].x > inner[1].x else -1
    a = inner[0] + Vector((-sgn * hw, 0, 0.006))
    b = inner[1] + Vector((sgn * hw, 0, 0.006))
    parts.append(_curve_obj(f"{cid}_bridge", [a, (a + b) / 2 + Vector((0, -0.002, 0.004)), b], 0.0012, frame, False, coll))
    head = m["head"]
    band = head[np.abs(head[:, 2] - m["le"].z) < 0.02]

    def width_at(y, side):
        sel = band[(np.abs(band[:, 1] - y) < 0.012) & (np.sign(band[:, 0]) == side)]
        return float(np.abs(sel[:, 0]).max()) if len(sel) else float(np.abs(band[:, 0]).max())
    for c, s in ((inner[0], sgn), (inner[1], -sgn)):
        p0 = c + Vector((s * hw, 0, 0.004))
        ys = [p0.y + d for d in (0.02, 0.045, 0.07, 0.095)]
        pts = [p0] + [Vector((s * (width_at(y, s) + 0.003), y, p0.z + (0.002 if k < 2 else -0.006 * (k - 1))))
                      for k, y in enumerate(ys)]
        parts.append(_curve_obj(f"{cid}_temple", pts, 0.0012, frame, False, coll))
    ob = _to_mesh(parts, f"{cid}_prop_spectacles", coll)
    _parent_bone(ob, arm, "head")
    return ob


def headset(arm, cid, spec, coll):
    m = _measure(arm, cid, spec)
    plastic, pad = _mat(f"{cid}_hs", (0.02, 0.02, 0.022), 0.4), _mat(f"{cid}_hs_pad", (0.01, 0.01, 0.01), 0.8)
    head, hair = m["head"], m["hair"]
    eye_z = (m["le"].z + m["re"].z) / 2
    band = head[np.abs(head[:, 2] - (eye_z - 0.025)) < 0.015]
    half = np.abs(band[:, 0]).max()
    hb = hair[np.abs(hair[:, 0]) < 0.03]
    ear_y = float(np.median(band[np.abs(band[:, 0]) > half - 0.01][:, 1])) if len(band) else m["le"].y + 0.09
    ear_z = eye_z - 0.03
    top = float(hair[:, 2].max()) + 0.006
    xr = float(np.abs(hair[np.abs(hair[:, 2] - (eye_z + 0.04)) < 0.015][:, 0]).max()) + 0.012 \
        if len(hair) else half + 0.02
    parts = []
    for s in (1, -1):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.033, depth=0.02, vertices=32,
                                            location=(s * (half + 0.012), ear_y, ear_z), rotation=(0, math.pi / 2, 0))
        cup = bpy.context.active_object
        cup.data.materials.append(plastic)
        for c in cup.users_collection:
            c.objects.unlink(cup)
        coll.objects.link(cup)
        parts.append(cup)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.026, minor_radius=0.008,
                                         location=(s * (half + 0.002), ear_y, ear_z), rotation=(0, math.pi / 2, 0))
        cush = bpy.context.active_object
        cush.data.materials.append(pad)
        for c in cush.users_collection:
            c.objects.unlink(cush)
        coll.objects.link(cush)
        parts.append(cush)
    arc = []
    for k in range(25):
        a = math.pi * k / 24
        x = math.cos(a) * max(xr, half + 0.014)
        z = ear_z + 0.03 + math.sin(a) * (top - ear_z - 0.03)
        arc.append((x, ear_y + 0.004, z))
    parts.append(_curve_obj(f"{cid}_band", arc, 0.0045, plastic, False, coll))
    s = 1 if m["le"].x > 0 else -1  # boom on the character's left
    mouth = (m["le"] + m["re"]) / 2 + Vector((0, -0.035, -0.075))
    p0 = Vector((s * (half + 0.02), ear_y - 0.01, ear_z - 0.01))
    p2 = mouth + Vector((s * 0.035, 0.0, 0.0))
    p1 = Vector((p0.x * 0.95, (p0.y + p2.y) / 2, (p0.z + p2.z) / 2 - 0.01))
    parts.append(_curve_obj(f"{cid}_boom", [p0, p1, p2], 0.0022, plastic, False, coll))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.006, location=p2)
    mic = bpy.context.active_object
    mic.data.materials.append(pad)
    for c in mic.users_collection:
        c.objects.unlink(mic)
    coll.objects.link(mic)
    parts.append(mic)
    ob = _to_mesh(parts, f"{cid}_prop_headset", coll)
    _parent_bone(ob, arm, "head")
    return ob


def helmet(arm, cid, spec, coll, color=(0.92, 0.9, 0.86)):
    m = _measure(arm, cid, spec)
    hair, head = m["hair"], m["head"]
    eye_z = (m["le"].z + m["re"].z) / 2
    cap = np.vstack([hair, head[head[:, 2] > eye_z + 0.02]])
    lo, hi = cap.min(0), cap.max(0)
    cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2 + 0.006
    cz = eye_z + 0.032
    rx, ry, rz = (hi[0] - lo[0]) / 2 + 0.016, (hi[1] - lo[1]) / 2 + 0.018, hi[2] - cz + 0.016
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=1.0)
    for v in list(bm.verts):
        if v.co.z < -0.02:
            bm.verts.remove(v)
    zp = 0.75  # < 1 -> flatter crown, steeper sides (hard-hat profile)
    for v in bm.verts:
        zn = max(v.co.z, 0.0)
        x, y, z = v.co.x * rx, v.co.y * ry, rz * zn ** zp
        if zn < 0.12:  # flared brim all round
            f = 1.0 + 0.10 * (1 - zn / 0.12)
            x, y = x * f, y * f
        if zn < 0.2 and v.co.y < -0.35:  # front peak
            k = (1 - zn / 0.2) * min(1.0, (-v.co.y - 0.35) / 0.4)
            y -= 0.032 * k
            z -= 0.006 * k
        v.co = Vector((x, y, z))
    me = bpy.data.meshes.new(f"{cid}_prop_helmet")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(_mat(f"{cid}_helmet", color, 0.32))
    ob = bpy.data.objects.new(f"{cid}_prop_helmet", me)
    ob.location = (cx, cy, cz)
    coll.objects.link(ob)
    sol = ob.modifiers.new("shell", "SOLIDIFY")
    sol.thickness, sol.offset = 0.005, 1.0
    rib_pts = []
    for t in np.linspace(-0.7, 0.9, 17):
        rib_pts.append((cx, cy + t * ry, cz + rz * (1 - t * t) ** (zp / 2) + 0.003))
    rib = _curve_obj(f"{cid}_rib", rib_pts, 0.0055, me.materials[0], False, coll)
    rib.data.bevel_resolution = 1
    rib.scale = (0.6, 1.0, 1.0)
    bpy.context.view_layer.update()
    ob = _to_mesh([ob, rib], f"{cid}_prop_helmet", coll)
    _parent_bone(ob, arm, "head")
    return ob


def phone(arm, cid, spec, coll, screen=(0.25, 0.45, 0.8)):
    """Smartphone in the right hand (hidden by default; shots pose the arm and unhide)."""
    hand = arm.matrix_world @ arm.pose.bones["hand_r"].tail
    bpy.ops.mesh.primitive_cube_add(size=1, location=hand)
    ob = bpy.context.active_object
    ob.scale = (0.036, 0.0075, 0.074)
    bpy.ops.object.transform_apply(scale=True)
    bev = ob.modifiers.new("bevel", "BEVEL")
    bev.width, bev.segments = 0.004, 3
    ob.data.materials.append(_mat(f"{cid}_phone", (0.015, 0.015, 0.017), 0.3, 0.4))
    for c in ob.users_collection:
        c.objects.unlink(ob)
    coll.objects.link(ob)
    ob.name = f"{cid}_prop_phone"
    _parent_bone(ob, arm, "hand_r")
    ob.hide_render = ob.hide_viewport = True
    return ob


BUILDERS = {"spectacles": spectacles, "headset": headset, "helmet": helmet, "phone": phone}


def add_props(arm, cid, spec, coll):
    out = {}
    for n in spec.get("props", []):
        out[n] = BUILDERS[n](arm, cid, spec, coll)
    return out
