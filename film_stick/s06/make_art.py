# -*- coding: utf-8 -*-
"""Layered B2 artwork for scene 06 (Nikhil's day). Writes transparent PNGs to ./art/.
usage: python3 film_stick/s06/make_art.py
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import b2ink as K  # noqa: E402
from b2ink import PAL  # noqa: E402

OUT = os.path.join(HERE, "art")
UI = os.path.join(HERE, "..", "..", "film3d", "assets", "ui")
os.makedirs(OUT, exist_ok=True)


def save(img, name):
    img.save(os.path.join(OUT, name + ".png"))
    print("art", name, img.size)


def street(sky=PAL["sky"], name="street_dawn", lit=False):
    img, d = K.canvas(1280, 900)
    blocks = [(40, 300, 230, PAL["cream"]), (290, 180, 260, PAL["brick"]), (570, 330, 200, PAL["mustard"]),
              (790, 220, 250, PAL["slate"]), (1060, 360, 190, PAL["olive"])]
    for x, top, w, col in blocks:
        K.rect(d, x, top, w, 700 - top, col)
        for row in range(top + 40, 640, 90):
            for cx in range(x + 30, x + w - 40, 70):
                win = PAL["mustard"] if (lit and K.rng.random() < 0.5) else PAL["white"]
                K.rect(d, cx, row, 38, 50, win, 2.6)
    K.rect(d, 0, 700, 1280, 30, PAL["warmgrey"])           # footpath
    K.rect(d, 0, 730, 1280, 170, (110, 108, 104))          # road
    for x in range(40, 1280, 180):
        K.line(d, [(x, 815), (x + 90, 815)], 5, (240, 232, 210, 255))
    save(img, name)


def sun(col=PAL["sun"], name="sun"):
    img, d = K.canvas(260, 260)
    K.circle(d, (130, 130), 70, col, 4)
    for i in range(12):
        a = i * 30
        p0, p1 = K._pt((130, 130), a, 88), K._pt((130, 130), a, 118)
        K.line(d, [p0, p1], 4)
    save(img, name)


def scooter_shape(d, x, y, col=PAL["teal"]):
    """Side-view scooter; (x, y) = rear wheel centre."""
    K.circle(d, (x, y), 46, (60, 58, 56), 4)
    K.circle(d, (x, y), 18, PAL["warmgrey"], 3)
    K.circle(d, (x + 300, y), 46, (60, 58, 56), 4)
    K.circle(d, (x + 300, y), 18, PAL["warmgrey"], 3)
    K.poly(d, [(x - 40, y - 40), (x + 150, y - 40), (x + 180, y - 10), (x + 250, y - 20), (x + 290, y - 160), (x + 320, y - 160),
               (x + 300, y - 30), (x + 340, y - 10), (x - 50, y - 10)], col, 4)
    K.poly(d, [(x - 30, y - 70), (x + 150, y - 70), (x + 140, y - 40), (x - 40, y - 40)], (50, 46, 42), 3.5)     # seat
    K.line(d, [(x + 290, y - 160), (x + 270, y - 210), (x + 330, y - 220)], 5)                               # handlebar
    K.circle(d, (x + 335, y - 120), 16, PAL["mustard"], 3)                                                    # lamp


def scooter_rider():
    img, d = K.canvas(560, 640)
    scooter_shape(d, 90, 560)
    # sitting on the seat, both hands on the handlebar, feet on the floorboard
    K.stickman(d, (222, 478), {"torso": 10, "head": 4, "reach_l": (356, 352), "reach_r": (372, 346), "elbow_out": -1,
                               "step_l": (285, 540), "step_r": (300, 545)}, 0.95, "calm", ("bag",))
    save(img, "scooter_rider")


def scooter_parked():
    img, d = K.canvas(520, 380)
    scooter_shape(d, 80, 300, PAL["teal"])
    K.line(d, [(200, 300), (180, 350)], 5)                                                                   # side stand
    save(img, "scooter_parked")


def nikhil(name, pose, mood, extras=("bag",), phone_hand=None, w=420, h=720):
    img, d = K.canvas(w, h)
    hip = (w / 2, h - 230)
    pose = {k: ((hip[0] + v[0], hip[1] + v[1]) if isinstance(v, tuple) else v) for k, v in pose.items()}   # targets relative to hip
    pts = K.stickman(d, hip, pose, 1.0, mood, extras)
    if phone_hand:
        hx, hy = pts[f"hand_{phone_hand}"]
        K.phone(d, hx + (8 if phone_hand == "r" else -8), hy - 30, 46, 84, -8)
    save(img, name)
    return pts


def props():
    img, d = K.canvas(220, 300)                                  # phone with a photo of a building
    K.poly(d, [(20, 10), (200, 10), (200, 290), (20, 290)], (40, 44, 52), 4)
    K.rect(d, 36, 40, 148, 210, PAL["sky"], 2)
    K.rect(d, 70, 100, 80, 150, PAL["cream"], 3)
    for yy in range(118, 240, 34):
        K.rect(d, 86, yy, 18, 20, PAL["white"], 2)
        K.rect(d, 116, yy, 18, 20, PAL["white"], 2)
    save(img, "prop_phone_photo")
    img, d = K.canvas(300, 240)                                  # notebook with an address
    K.poly(d, [(14, 20), (286, 10), (290, 228), (10, 232)], PAL["paper"], 4)
    for yy in range(60, 220, 34):
        K.line(d, [(30, yy), (270, yy - 4)], 1.6, (150, 170, 200, 255), 0.6)
    K.scribble(d, 40, 70, 210, 4, 34, 3)
    save(img, "prop_notebook")
    img, d = K.canvas(300, 220)                                  # message bubble
    K.poly(d, [(20, 20), (280, 20), (280, 150), (110, 150), (60, 205), (70, 150), (20, 150)], PAL["white"], 4)
    K.scribble(d, 50, 60, 190, 3, 30, 3, (79, 109, 138, 255))
    save(img, "prop_msg")
    img, d = K.canvas(280, 260)                                  # thought cloud with a tangle
    for cx, cy, r in ((90, 110, 60), (160, 90, 70), (210, 140, 55), (130, 160, 60)):
        K.circle(d, (cx, cy), r, PAL["white"], 3.6)
    import math as _m
    tangle = [(150 + 60 * _m.cos(t / 3) * _m.sin(t / 5), 125 + 40 * _m.sin(t / 2.3)) for t in range(0, 60)]
    K.line(d, tangle, 2.6, (128, 40, 44, 255), 1.0)
    K.circle(d, (60, 225), 12, PAL["white"], 3)
    K.circle(d, (30, 248), 7, PAL["white"], 3)
    save(img, "prop_thought")
    for name, col in (("pin_grey", PAL["warmgrey"]), ("pin_red", (196, 62, 52))):
        img, d = K.canvas(120, 170)
        K.poly(d, [(60, 160), (18, 70), (30, 30), (60, 14), (90, 30), (102, 70)], col, 4)
        K.circle(d, (60, 62), 18, PAL["white"], 3)
        save(img, name)
    for name, draw in (("icon_camera", 0), ("icon_pin", 1), ("icon_contact", 2)):
        img, d = K.canvas(150, 150)
        K.circle(d, (75, 75), 62, PAL["cream"], 3.6)
        if draw == 0:
            K.rect(d, 35, 55, 80, 52, PAL["slate"], 3.2)
            K.circle(d, (75, 81), 16, PAL["white"], 3)
        elif draw == 1:
            K.poly(d, [(75, 118), (48, 70), (56, 46), (75, 36), (94, 46), (102, 70)], (196, 62, 52), 3.2)
            K.circle(d, (75, 66), 10, PAL["white"], 2.6)
        else:
            K.circle(d, (75, 58), 18, PAL["white"], 3)
            K.poly(d, [(40, 112), (48, 86), (75, 78), (102, 86), (110, 112)], PAL["olive"], 3)
        save(img, name)
    img, d = K.canvas(360, 560)                                  # the building in question
    K.rect(d, 40, 60, 280, 480, PAL["cream"])
    for yy in range(100, 500, 70):
        for xx in (70, 150, 230):
            K.rect(d, xx, yy, 50, 40, PAL["white"], 2.6)
    K.rect(d, 60, 20, 240, 50, PAL["brick"])
    save(img, "building")
    img, d = K.canvas(820, 360)                                  # paper cards (text drawn by the runtime)
    K.poly(d, [(14, 18), (806, 8), (810, 340), (8, 352)], PAL["paper"], 4)
    save(img, "card_wide")
    img, d = K.canvas(760, 900)
    K.poly(d, [(20, 24), (742, 10), (748, 880), (12, 890)], PAL["paper"], 4)
    for yy in range(170, 860, 120):
        K.line(d, [(50, yy), (710, yy - 6)], 1.6, (150, 170, 200, 255), 0.6)
    save(img, "card_summary")


def big_phone():
    ui = Image.open(os.path.join(UI, "app_form.png")).convert("RGBA")
    img, d = K.canvas(400, 800)
    K.poly(d, [(10, 10), (390, 10), (390, 790), (10, 790)], (36, 40, 48), 5)
    sw, sh = int(352 * K.S), int(740 * K.S)
    img.alpha_composite(ui.resize((sw, sh)), (int(24 * K.S), int(30 * K.S)))
    K.line(d, [(24, 30), (376, 30), (376, 770), (24, 770)], 3, closed=True)
    save(img, "phone_app")


def evening():
    img, d = K.canvas(1280, 700)
    K.rect(d, 0, 0, 1280, 700, PAL["dusk"], 0.1)
    for i, col in enumerate((PAL["rose"], PAL["dusk"], PAL["mustard"])):
        K.poly(d, [(0, 420 + i * 60), (1280, 380 + i * 60), (1280, 700), (0, 700)], col, 0.1, outline=False)
    save(img, "sky_evening")
    sun((230, 120, 70), "sun_low")


def home():
    img, d = K.canvas(1280, 1500)
    K.rect(d, 0, 0, 1280, 1500, (234, 214, 182), 0.1)            # wall
    K.rect(d, 0, 1180, 1280, 320, (160, 120, 86))                # floor
    K.rect(d, 120, 420, 330, 760, PAL["slate"])                  # door
    K.circle(d, (410, 820), 14, PAL["mustard"], 3)
    K.rect(d, 760, 380, 360, 300, PAL["night"])                  # window, evening
    K.line(d, [(940, 380), (940, 680)], 4)
    K.line(d, [(760, 530), (1120, 530)], 4)
    K.circle(d, (1040, 450), 26, PAL["cream"], 3)                # moon
    K.line(d, [(640, 0), (640, 260)], 3)                         # hanging lamp
    K.poly(d, [(580, 260), (700, 260), (670, 210), (610, 210)], PAL["mustard"], 3.5)
    K.rect(d, 820, 1000, 300, 30, PAL["brick"])                  # low table
    K.line(d, [(840, 1030), (840, 1180)], 5)
    K.line(d, [(1100, 1030), (1100, 1180)], 5)
    save(img, "home_room")


def main():
    street()
    street(PAL["dusk"], "street_evening", lit=True)
    sun()
    evening()
    scooter_rider()
    scooter_parked()
    nikhil("nikhil_puzzled", {"head": -10, "reach_l": (-62, -268), "arm_r": 22}, "puzzled")          # scratching his head
    nikhil("nikhil_phone", {"head": 14, "reach_r": (64, -196), "arm_l": -15}, "calm", phone_hand="r")  # phone beside his face
    nikhil("nikhil_walk", {"torso": 6, "leg_l": -24, "shin_l": 12, "leg_r": 22, "shin_r": 6, "arm_l": 24, "arm_r": -20}, "calm")
    nikhil("nikhil_tired", {"torso": 8, "head": 10, "arm_l": -6, "arm_r": 6}, "tired")
    nikhil("nikhil_smile", {"head": -6, "reach_r": (96, -232), "arm_l": -12}, "smile", phone_hand="r")      # shows the phone
    img, d = K.canvas(420, 720)                                  # Aai with a cup of tea
    pts = K.stickman(d, (210, 490), {"head": -8, "reach_l": (150, 360), "arm_r": 16}, 1.0, "calm", ("bun", "saree"))
    hx, hy = pts["hand_l"]
    K.poly(d, [(hx - 22, hy - 30), (hx + 22, hy - 30), (hx + 16, hy + 8), (hx - 16, hy + 8)], PAL["white"], 3)
    save(img, "aai_tea")
    props()
    big_phone()
    home()


if __name__ == "__main__":
    main()
