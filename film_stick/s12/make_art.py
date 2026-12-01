# -*- coding: utf-8 -*-
"""Layered B2 artwork for scene 12 (Sagar, technician). Writes transparent PNGs to ./art/.
usage: python3 film_stick/s12/make_art.py
The site background is scene 09's (same building). Text is drawn by the renderer (Kalam).
"""
import math
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import b2ink as K  # noqa: E402
from b2ink import PAL  # noqa: E402

OUT = os.path.join(HERE, "art")
os.makedirs(OUT, exist_ok=True)
SAGAR = ("helmet_orange", "vest")
TECH2 = ("helmet", "moustache")
GREEN = (95, 128, 62, 255)
RED = (181, 82, 59, 255)
CARD = (205, 160, 110)


def save(img, name):
    img.save(os.path.join(OUT, name + ".png"))
    print("art", name, img.size)


def person(name, pose, mood, extras, hold=None, w=420, h=720):
    img, d = K.canvas(w, h)
    hip = (w / 2, h - 230)
    pose = {k: ((hip[0] + v[0], hip[1] + v[1]) if isinstance(v, tuple) else v) for k, v in pose.items()}
    pts = K.stickman(d, hip, pose, 1.0, mood, extras)
    for side, what in (hold or {}).items():
        hx, hy = pts[f"hand_{side}"]
        if what == "phone":
            K.phone(d, hx + (8 if side == "r" else -8), hy - 30, 46, 84, -8 if side == "r" else 8)
        elif what == "bag":
            K.rect(d, hx - 30, hy, 60, 46, PAL["slate"], 3)
            K.line(d, [(hx - 18, hy), (hx - 14, hy - 14), (hx + 14, hy - 14), (hx + 18, hy)], 3)
    save(img, name)


def icons():
    img, d = K.canvas(240, 200)                                      # whistle with sound lines
    K.poly(d, [(40, 90), (150, 90), (190, 120), (150, 150), (40, 150)], (200, 205, 210), 4)
    K.circle(d, (80, 120), 16, None, 3)
    K.line(d, [(40, 100), (20, 80)], 4)
    for r in (40, 64):
        K.line(d, [(190 + r * 0.3 * math.cos(math.radians(a)), 110 + r * 0.6 * math.sin(math.radians(a))) for a in range(-50, 51, 10)], 4, RED)
    save(img, "whistle")
    img, d = K.canvas(400, 800)                                      # phone with a blank task screen
    K.poly(d, [(10, 10), (390, 10), (390, 790), (10, 790)], (36, 40, 48), 5)
    K.rect(d, 24, 30, 352, 740, PAL["white"], 2.4)
    K.rect(d, 24, 30, 352, 90, (232, 120, 40), 2.4)
    K.rect(d, 40, 300, 320, 110, (214, 236, 214), 2.4)               # today's step, highlighted
    save(img, "phone_task")
    img, d = K.canvas(140, 180)                                      # location pin
    K.poly(d, [(70, 170), (24, 74), (36, 34), (70, 16), (104, 34), (116, 74)], (196, 62, 52), 4)
    K.circle(d, (70, 66), 20, PAL["white"], 3)
    save(img, "pin")
    img, d = K.canvas(240, 200)                                      # helmet
    K.poly(d, [(30, 150), (40, 90), (120, 50), (200, 90), (210, 150)], (232, 120, 40), 4)
    K.line(d, [(10, 150), (230, 150)], 8)
    save(img, "g_helmet")
    img, d = K.canvas(240, 240)                                      # safety harness
    K.line(d, [(70, 20), (110, 140), (170, 20)], 9, (226, 190, 60, 255))
    K.line(d, [(110, 140), (80, 220)], 9, (226, 190, 60, 255))
    K.line(d, [(110, 140), (150, 220)], 9, (226, 190, 60, 255))
    K.circle(d, (110, 140), 14, (90, 90, 90), 3)
    save(img, "g_harness")
    img, d = K.canvas(260, 200)                                      # barricade
    K.rect(d, 20, 50, 220, 50, PAL["white"], 4)
    for x in range(30, 230, 50):
        K.poly(d, [(x, 50), (x + 24, 50), (x + 4, 100), (x - 20, 100)], (196, 62, 52), 0.1, outline=False)
    K.line(d, [(50, 100), (40, 190)], 6)
    K.line(d, [(210, 100), (220, 190)], 6)
    save(img, "g_barricade")
    img, d = K.canvas(240, 260)                                      # scaffold
    for x in (40, 200):
        K.line(d, [(x, 20), (x, 250)], 7, (120, 110, 100, 255))
    for y in (60, 150, 240):
        K.line(d, [(40, y), (200, y)], 7, (120, 110, 100, 255))
    K.line(d, [(40, 60), (200, 150)], 4, (120, 110, 100, 255))
    save(img, "g_scaffold")
    img, d = K.canvas(240, 200)                                      # camera with flash
    K.rect(d, 40, 70, 160, 110, (60, 64, 70), 4)
    K.circle(d, (120, 125), 34, (200, 205, 210), 3)
    K.rect(d, 70, 50, 50, 24, (60, 64, 70), 3)
    for a in range(-60, 61, 30):
        p0 = (190 + 20 * math.cos(math.radians(a - 90)), 50 + 20 * math.sin(math.radians(a - 90)))
        p1 = (190 + 44 * math.cos(math.radians(a - 90)), 50 + 44 * math.sin(math.radians(a - 90)))
        K.line(d, [p0, p1], 4, (236, 180, 60, 255))
    save(img, "camera")
    img, d = K.canvas(260, 460)                                      # phone photo of the lift door
    K.poly(d, [(20, 10), (240, 10), (240, 450), (20, 450)], (40, 44, 52), 4)
    K.rect(d, 36, 40, 188, 370, (226, 222, 210), 2)
    K.rect(d, 60, 90, 140, 280, (176, 184, 190), 3)
    K.line(d, [(130, 90), (130, 370)], 3)
    K.rect(d, 196, 200, 14, 40, (60, 60, 60), 2)                     # the door lock
    save(img, "phone_door")
    img, d = K.canvas(200, 200)
    K.circle(d, (100, 100), 84, None, 7, segs=40)
    save(img, "ring")
    img, d = K.canvas(320, 240)                                      # rain cloud
    for cx, cy, r in ((110, 90, 60), (180, 70, 70), (240, 100, 52)):
        K.circle(d, (cx, cy), r, (200, 206, 214), 3.4)
    for x in (90, 150, 210, 260):
        K.line(d, [(x, 160), (x - 14, 210)], 4, (79, 109, 138, 255))
    save(img, "rain")
    img, d = K.canvas(320, 260)                                      # crate short of a part
    K.poly(d, [(30, 90), (290, 90), (300, 240), (20, 240)], CARD, 4)
    for i, x in enumerate((50, 130, 210)):
        K.rect(d, x, 110, 66, 110, (240, 226, 200), 2.6)
        if i < 2:
            K.rect(d, x + 10, 124, 46, 80, (140, 150, 160), 2.6)
    save(img, "crate_short")
    img, d = K.canvas(320, 320)
    K.circle(d, (160, 160), 140, None, 7, segs=48)
    K.circle(d, (160, 160), 118, None, 3, segs=48)
    save(img, "stamp_ring")
    img, d = K.canvas(820, 360)
    K.poly(d, [(14, 18), (806, 8), (810, 340), (8, 352)], PAL["paper"], 4)
    save(img, "card_wide")
    img, d = K.canvas(420, 240)                                      # thought cloud
    blobs = ((120, 100, 70), (210, 80, 80), (300, 110, 64), (200, 140, 70))
    for cx, cy, r in blobs:                                          # outlines first ...
        K.circle(d, (cx, cy), r, PAL["white"], 3.4)
    for cx, cy, r in blobs:                                          # ... then fill over the inner arcs, leaving the outer edge
        rr = (r - 4) * K.S
        d.ellipse([cx * K.S - rr, cy * K.S - rr, cx * K.S + rr, cy * K.S + rr], fill=PAL["white"] + (255,))
    K.circle(d, (90, 200), 14, PAL["white"], 3)
    save(img, "thought")
    img, d = K.canvas(760, 900)
    K.poly(d, [(20, 24), (742, 10), (748, 880), (12, 890)], PAL["paper"], 4)
    for yy in range(170, 860, 120):
        K.line(d, [(50, yy), (710, yy - 6)], 1.6, (150, 170, 200, 255), 0.6)
    save(img, "card_summary")
    img, d = K.canvas(140, 140)
    K.line(d, [(20, 74), (56, 112), (122, 26)], 12, GREEN, 1.4)
    save(img, "tick")


def main():
    shutil.copyfile(os.path.join(HERE, "..", "s09", "art", "site_room.png"), os.path.join(OUT, "site_room.png"))
    icons()
    person("sagar_walk", {"torso": 4, "head": -6, "leg_l": -22, "shin_l": 10, "leg_r": 20, "shin_r": 6, "arm_l": 20, "arm_r": -16},
           "smile", SAGAR, {"r": "bag"})
    person("sagar_phone", {"head": -8, "reach_l": (-80, -180), "arm_r": 14}, "calm", SAGAR, {"l": "phone"})
    person("sagar_photo", {"head": -8, "reach_l": (-130, -200), "reach_r": (-110, -190), "elbow_out": -1}, "calm", SAGAR, {"l": "phone"})
    person("sagar_show", {"head": 8, "reach_r": (120, -190), "arm_l": -12}, "tired", SAGAR, {"r": "phone"})
    person("sagar_smile", {"head": 8, "arm_l": -16, "arm_r": 16}, "smile", SAGAR)
    person("sagar_stop", {"head": -8, "reach_l": (-120, -230), "arm_r": 14}, "calm", SAGAR)
    person("tech2_look", {"head": -8, "reach_l": (-90, -170), "arm_r": 12}, "calm", TECH2)
    person("tech2_point", {"head": -8, "reach_l": (-130, -250), "arm_r": 12}, "puzzled", TECH2)
    person("tech2_smile", {"head": -8, "arm_l": -14, "arm_r": 14}, "smile", TECH2)


if __name__ == "__main__":
    main()
