# -*- coding: utf-8 -*-
"""Layered B2 artwork for scene 10 (Shekhar, supplier). Writes transparent PNGs to ./art/.
usage: python3 film_stick/s10/make_art.py
Text on cards, chips and bubbles is drawn by the renderer (Kalam), not baked in here.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import b2ink as K  # noqa: E402
from b2ink import PAL  # noqa: E402

OUT = os.path.join(HERE, "art")
os.makedirs(OUT, exist_ok=True)
SHEKHAR = ("beard", "kurta_slate")
SAGAR = ("helmet_orange", "vest")
GREEN = (95, 128, 62, 255)
RED = (181, 82, 59, 255)
CARD = (205, 160, 110)


def save(img, name):
    img.save(os.path.join(OUT, name + ".png"))
    print("art", name, img.size)


def warehouse():
    img, d = K.canvas(1280, 1500)
    K.rect(d, 0, 0, 1280, 1500, (214, 206, 190), 0.1)
    K.rect(d, 0, 1180, 1280, 320, (168, 160, 146))
    K.rect(d, 860, 360, 340, 820, (240, 170, 110))                   # shutter half open: dawn outside
    for y in range(380, 760, 34):
        K.line(d, [(860, y), (1200, y)], 3, (120, 110, 100, 255), 0.4)
    K.rect(d, 860, 360, 340, 400, (190, 184, 172), 3)
    for sx in (60, 440):                                             # shelving with boxes
        for lvl, y in enumerate((300, 560, 820, 1080)):
            K.line(d, [(sx, y), (sx + 340, y)], 6, (110, 100, 90, 255))
            for bx in range(sx + 20, sx + 320, 100):
                if (bx + lvl) % 3:
                    K.rect(d, bx, y - 90, 80, 90, CARD, 3)
        K.line(d, [(sx, 200), (sx, 1180)], 6, (110, 100, 90, 255))
        K.line(d, [(sx + 340, 200), (sx + 340, 1180)], 6, (110, 100, 90, 255))
    save(img, "warehouse_room")


def box(name, open_=False, missing=False):
    img, d = K.canvas(320, 260)
    if open_:
        K.poly(d, [(30, 90), (290, 90), (300, 240), (20, 240)], CARD, 4)
        K.poly(d, [(30, 90), (10, 40), (130, 50), (150, 90)], (220, 180, 130), 3)
        K.poly(d, [(290, 90), (310, 40), (190, 50), (170, 90)], (220, 180, 130), 3)
        for i, x in enumerate((50, 130, 210)):                        # three slots for three parts
            K.rect(d, x, 110, 66, 110, (240, 226, 200), 2.6)
            if not (missing and i == 2):
                K.rect(d, x + 10, 124, 46, 80, (140, 150, 160), 2.6)
        if missing:
            K.line(d, [(232, 150), (252, 170)], 4, RED)
            K.line(d, [(252, 150), (232, 170)], 4, RED)
    else:
        K.poly(d, [(30, 70), (290, 70), (300, 240), (20, 240)], CARD, 4)
        K.line(d, [(160, 70), (160, 240)], 5, (150, 110, 70, 255))
        K.line(d, [(30, 70), (60, 30), (260, 30), (290, 70)], 4)
    save(img, name)


def parts():
    img, d = K.canvas(220, 200)                                      # the machine (motor)
    K.rect(d, 20, 50, 180, 120, (140, 150, 160), 4)
    K.circle(d, (110, 110), 40, (200, 205, 210), 3.4)
    K.circle(d, (110, 110), 10, (60, 60, 60), 2)
    save(img, "part_machine")
    img, d = K.canvas(220, 200)                                      # the controller
    K.rect(d, 30, 20, 160, 170, (176, 184, 190), 4)
    for y in (50, 90, 130):
        K.rect(d, 60, y, 100, 22, (60, 64, 70), 2.4)
    save(img, "part_controller")
    img, d = K.canvas(220, 200)                                      # the governor (speed limiter wheel)
    K.circle(d, (110, 100), 76, (200, 205, 210), 4)
    for a in range(0, 360, 45):
        K.line(d, [(110, 100), (110 + 70 * math.cos(math.radians(a)), 100 + 70 * math.sin(math.radians(a)))], 3)
    K.circle(d, (110, 100), 16, (60, 60, 60), 2.6)
    save(img, "part_governor")
    img, d = K.canvas(160, 90)                                       # a serial tag
    K.poly(d, [(30, 10), (150, 10), (150, 80), (30, 80), (6, 45)], PAL["white"], 3)
    K.circle(d, (30, 45), 6, None, 2)
    K.scribble(d, 50, 32, 80, 2, 22, 2.4, (90, 90, 90, 255))
    save(img, "tag")


def person(name, pose, mood, extras, hold=None, w=420, h=720):
    img, d = K.canvas(w, h)
    hip = (w / 2, h - 230)
    pose = {k: ((hip[0] + v[0], hip[1] + v[1]) if isinstance(v, tuple) else v) for k, v in pose.items()}
    pts = K.stickman(d, hip, pose, 1.0, mood, extras)
    for side, what in (hold or {}).items():
        hx, hy = pts[f"hand_{side}"]
        if what == "phone":
            K.phone(d, hx + (8 if side == "r" else -8), hy - 30, 46, 84, -8 if side == "r" else 8)
        elif what == "stamp":
            K.rect(d, hx - 12, hy - 10, 24, 40, (110, 70, 50), 3)
            K.rect(d, hx - 30, hy + 30, 60, 20, (60, 50, 46), 3)
        elif what == "ledger":
            K.poly(d, [(hx - 40, hy - 10), (hx + 40, hy - 16), (hx + 44, hy + 50), (hx - 36, hy + 56)], PAL["paper"], 3)
    save(img, name)


def props():
    img, d = K.canvas(400, 800)                                      # phone with a blank order screen
    K.poly(d, [(10, 10), (390, 10), (390, 790), (10, 790)], (36, 40, 48), 5)
    K.rect(d, 24, 30, 352, 740, PAL["white"], 2.4)
    K.rect(d, 24, 30, 352, 90, (79, 109, 138), 2.4)
    for y in (230, 350):
        K.line(d, [(50, y + 60), (350, y + 58)], 1.6, (150, 170, 200, 255), 0.6)
    save(img, "phone_order")
    for name, col in (("chip_ok", (214, 236, 214)), ("chip_no", (246, 222, 214))):
        img, d = K.canvas(180, 90)
        K.poly(d, [(14, 12), (166, 10), (170, 80), (10, 82)], col, 3.4)
        save(img, name)
    img, d = K.canvas(260, 260)                                      # calendar
    K.rect(d, 20, 40, 220, 200, PAL["white"], 4)
    K.rect(d, 20, 40, 220, 56, (246, 211, 207), 3)
    for x in (70, 190):
        K.line(d, [(x, 20), (x, 60)], 7)
    for r in range(3):
        for c in range(4):
            K.rect(d, 40 + c * 50, 112 + r * 40, 30, 24, PAL["paper"], 2)
    K.circle(d, (165, 164), 26, None, 4, segs=24)
    save(img, "calendar")
    img, d = K.canvas(240, 200)                                      # camera with a flash burst
    K.rect(d, 40, 70, 160, 110, (60, 64, 70), 4)
    K.circle(d, (120, 125), 34, (200, 205, 210), 3)
    K.rect(d, 70, 50, 50, 24, (60, 64, 70), 3)
    for a in range(-60, 61, 30):
        p0 = (190 + 20 * math.cos(math.radians(a - 90)), 50 + 20 * math.sin(math.radians(a - 90)))
        p1 = (190 + 44 * math.cos(math.radians(a - 90)), 50 + 44 * math.sin(math.radians(a - 90)))
        K.line(d, [p0, p1], 4, (236, 180, 60, 255))
    save(img, "camera")
    img, d = K.canvas(420, 240)                                      # delivery van with a box
    K.poly(d, [(20, 60), (280, 60), (280, 190), (20, 190)], PAL["white"], 4)
    K.poly(d, [(280, 100), (360, 100), (400, 150), (400, 190), (280, 190)], PAL["teal"], 4)
    K.rect(d, 300, 112, 50, 36, PAL["sky"], 2.6)
    for x in (90, 330):
        K.circle(d, (x, 196), 26, (60, 58, 56), 4)
    K.rect(d, 110, 90, 90, 70, CARD, 3)
    save(img, "van")
    img, d = K.canvas(360, 300)                                      # three workers left waiting
    for i, x in enumerate((70, 180, 290)):
        K.stickman(d, (x, 220), {"torso": 0, "arm_l": -6, "arm_r": 6, "head": (i - 1) * 6}, 0.42, "tired", ())
    K.poly(d, [(150, 30), (210, 30), (210, 70), (150, 70)], RED[:3], 3)
    save(img, "idle_workers")
    img, d = K.canvas(820, 360)
    K.poly(d, [(14, 18), (806, 8), (810, 340), (8, 352)], PAL["paper"], 4)
    save(img, "card_wide")
    img, d = K.canvas(420, 240)
    K.poly(d, [(20, 20), (400, 20), (400, 170), (150, 170), (90, 228), (104, 170), (20, 170)], PAL["white"], 4)
    save(img, "bubble")
    img, d = K.canvas(420, 240)
    K.poly(d, [(20, 20), (400, 20), (400, 170), (316, 170), (330, 228), (270, 170), (20, 170)], PAL["white"], 4)
    save(img, "bubble_r")
    img, d = K.canvas(760, 900)
    K.poly(d, [(20, 24), (742, 10), (748, 880), (12, 890)], PAL["paper"], 4)
    for yy in range(170, 860, 120):
        K.line(d, [(50, yy), (710, yy - 6)], 1.6, (150, 170, 200, 255), 0.6)
    save(img, "card_summary")
    img, d = K.canvas(140, 140)
    K.line(d, [(20, 74), (56, 112), (122, 26)], 12, GREEN, 1.4)
    save(img, "tick")
    img, d = K.canvas(140, 140)
    K.line(d, [(26, 26), (114, 114)], 11, RED, 1.2)
    K.line(d, [(114, 26), (26, 114)], 11, RED, 1.2)
    save(img, "cross")
    img, d = K.canvas(200, 200)
    K.circle(d, (100, 100), 84, None, 7, segs=40)
    save(img, "ring")
    img, d = K.canvas(240, 420)                                      # phone photo of the short crate
    K.poly(d, [(20, 10), (220, 10), (220, 410), (20, 410)], (40, 44, 52), 4)
    K.rect(d, 36, 40, 168, 330, (240, 230, 214), 2)
    K.poly(d, [(60, 170), (180, 170), (186, 290), (54, 290)], CARD, 3)
    for i, x in enumerate((70, 106, 142)):
        K.rect(d, x, 186, 28, 80, (240, 226, 200), 2)
        if i < 2:
            K.rect(d, x + 4, 194, 20, 62, (140, 150, 160), 2)
    K.circle(d, (156, 226), 26, None, 4, segs=24)
    save(img, "phone_crate")
    img, d = K.canvas(140, 80)
    K.line(d, [(10, 40), (120, 40)], 6)
    K.line(d, [(96, 16), (124, 40), (96, 64)], 6)
    save(img, "arrow")
    img, d = K.canvas(180, 120)                                      # a red stamp mark
    K.circle(d, (90, 60), 50, None, 5, segs=30)
    K.line(d, [(60, 60), (120, 60)], 5, RED)
    save(img, "stamp_mark")


def table():
    img, d = K.canvas(360, 240)
    K.rect(d, 10, 10, 340, 30, (150, 108, 72), 3.6)
    for x in (30, 310):
        K.line(d, [(x, 40), (x, 232)], 7)
    save(img, "table")


def main():
    warehouse()
    table()
    box("box_closed")
    box("box_open")
    box("box_short", open_=True, missing=True)
    parts()
    props()
    person("shekhar_stamp", {"head": -10, "torso": 8, "reach_l": (-150, -40), "arm_r": 16}, "calm", SHEKHAR, {"l": "stamp"})
    person("shekhar_worry", {"head": 8, "reach_r": (40, -262), "arm_l": -14}, "puzzled", SHEKHAR)
    person("shekhar_order", {"head": -8, "reach_l": (-80, -180), "arm_r": 14}, "calm", SHEKHAR, {"l": "phone"})
    person("shekhar_photo", {"head": -8, "reach_l": (-130, -200), "reach_r": (-110, -190), "elbow_out": -1}, "calm", SHEKHAR, {"l": "phone"})
    person("shekhar_phone", {"head": 8, "reach_r": (62, -200), "reach_l": (-40, -120)}, "calm", SHEKHAR, {"r": "phone", "l": "ledger"})
    person("shekhar_smile", {"head": -6, "arm_l": -18, "arm_r": 18}, "smile", SHEKHAR)
    person("sagar_count", {"head": 10, "reach_r": (130, -60), "arm_l": -10, "torso": -10}, "puzzled", SAGAR)


if __name__ == "__main__":
    main()
