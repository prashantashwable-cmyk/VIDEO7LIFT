# -*- coding: utf-8 -*-
"""Body poses and held expressions for shots (IK, so poses survive cast rebuilds).

    pose.phone(arm, cid, "ear" | "chest", side="r")   wrist -> beside the ear / in front of the chest,
                                                      and unhides <CID>_prop_phone if the character has one
    pose.expression(meshes, {"eyebrows-left-inner-up": 0.3, ...})   adds a held offset on top of any
                                                      lip-sync / blink / brow animation already baked
Character frame: faces -Y, right side = -X (MakeHuman game_engine rig).
"""
import math
import bpy
from mathutils import Vector


def ik_arm(arm, side, target, pole, name):
    """IK on lowerarm_<side>: wrist goes to `target` (world), elbow toward `pole` (world)."""
    coll = bpy.context.scene.collection
    t = bpy.data.objects.new(f"{name}_ik", None)
    p = bpy.data.objects.new(f"{name}_pole", None)
    t.location, p.location = target, pole
    coll.objects.link(t)
    coll.objects.link(p)
    c = arm.pose.bones[f"lowerarm_{side}"].constraints.new("IK")
    c.target, c.pole_target, c.chain_count = t, p, 2
    c.pole_angle = math.radians(-90)
    return t


def phone(arm, cid, mode, side="r"):
    bpy.context.view_layer.update()
    s = -1.0 if side == "r" else 1.0
    hl = arm.matrix_world.inverted() @ (arm.matrix_world @ arm.pose.bones["head"].head)
    if mode == "ear":
        tgt, pole = hl + Vector((0.11 * s, -0.07, -0.07)), hl + Vector((0.4 * s, 0.0, -0.5))
    else:  # chest: phone held up, screen toward the face
        tgt, pole = hl + Vector((0.06 * s, -0.3, -0.42)), hl + Vector((0.4 * s, 0.1, -0.5))
    t = ik_arm(arm, side, arm.matrix_world @ tgt, arm.matrix_world @ pole, f"{cid}_{side}")
    ph = bpy.data.objects.get(f"{cid}_prop_phone")
    if ph:
        ph.hide_render = ph.hide_viewport = False
    return t


def expression(meshes, units):
    """Held facial offsets on top of whatever is already keyed (clamped to the key's range)."""
    import lipsync
    for ob in meshes:
        sk = ob.data.shape_keys
        if not sk:
            continue
        for unit, val in units.items():
            kb = sk.key_blocks.get(unit)
            if kb is None:
                continue
            fc = lipsync._fcurve(sk, f'key_blocks["{unit}"].value')  # find or create (layered actions)
            if len(fc.keyframe_points):
                for kp in fc.keyframe_points:
                    kp.co.y = min(kb.slider_max, max(0.0, kp.co.y + val))
                    kp.handle_left.y = kp.handle_right.y = kp.co.y
            else:
                fc.keyframe_points.add(1)
                fc.keyframe_points[0].co = (1.0, min(kb.slider_max, max(0.0, val)))
            fc.update()
