# -*- coding: utf-8 -*-
"""Layered B2 artwork for scene 14 (Arun Deshmukh, headquarters). Writes transparent PNGs to ./art/.
usage: python3 film_stick/s14/make_art.py
Text on screens and cards is drawn by the renderer (Kalam).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import b2ink as K  # noqa: E402
from b2ink import PAL  # noqa: E402

OUT = os.path.join(HERE, "art")
os.makedirs(OUT, exist_ok=True)
ARUN = ("glasses", "kurta_maroon")
ROHIT = ("glasses", "tie")
AAJI = ("bun", "saree")
GREEN = (95, 128, 62, 255)
RED = (181, 82, 59, 255)


def save(img, name):
    img.save(os.path.join(OUT, name + ".png"))
    print("art", name, img.size)


def hq():
    img, d = K.canvas(1280, 1500)
    K.rect(d, 0, 0, 1280, 1500, (206, 196, 184), 0.1)                # dim evening wall
    K.rect(d, 0, 1180, 1280, 320, (120, 100, 86))
    K.rect(d, 140, 120, 1000, 760, PAL["night"])                     # the big window
    rng = K.rng
    for i in range(16):                                              # skyline
        x0 = 150 + i * 62
        top = 420 + rng.randint(-160, 160)
        K.rect(d, x0, top, 56, 860 - top, (52, 56, 84), 1.6)
        for yy in range(top + 20, 840, 40):
            for xx in (x0 + 10, x0 + 32):
                if rng.random() < 0.45:
                    K.rect(d, xx, yy, 12, 16, (236, 196, 110), 0.1)
    K.line(d, [(640, 120), (640, 880)], 6)
    K.line(d, [(140, 500), (1140, 500)], 6)
    K.rect(d, 820, 1000, 380, 30, (110, 76, 50), 3)                  # desk with a lamp
    K.line(d, [(850, 1030), (850, 1180)], 6)
    K.line(d, [(1170, 1030), (1170, 1180)], 6)
    K.line(d, [(1100, 1000), (1080, 900), (1130, 860)], 5)
    K.poly(d, [(1110, 840), (1170, 840), (1160, 880), (1120, 880)], PAL["mustard"], 3)
    save(img, "hq_night")
    img, d = K.canvas(1000, 760)                                     # a few window lights that switch on
    for i in range(14):
        K.rect(d, 40 + rng.randint(0, 900), 320 + rng.randint(0, 380), 12, 16, (250, 220, 140), 0.1)
    save(img, "lights")


def person(name, pose, mood, extras, hold=None, w=420, h=720):
    img, d = K.canvas(w, h)
    hip = (w / 2, h - 230)
    pose = {k: ((hip[0] + v[0], hip[1] + v[1]) if isinstance(v, tuple) else v) for k, v in pose.items()}
    pts = K.stickman(d, hip, pose, 1.0, mood, extras)
    for side, what in (hold or {}).items():
        hx, hy = pts[f"hand_{side}"]
        if what == "phone":
            K.phone(d, hx + (8 if side == "r" else -8), hy - 30, 46, 84, -8 if side == "r" else 8)
        elif what == "list":
            K.poly(d, [(hx - 34, hy - 10), (hx + 34, hy - 14), (hx + 38, hy + 50), (hx - 30, hy + 54)], PAL["paper"], 3)
        elif what == "bag":                                           # vegetable bag
            K.poly(d, [(hx - 26, hy + 10), (hx + 26, hy + 10), (hx + 30, hy + 70), (hx - 30, hy + 70)], PAL["olive"], 3)
            K.line(d, [(hx - 14, hy + 10), (hx, hy - 4), (hx + 14, hy + 10)], 3)
            K.circle(d, (hx - 8, hy + 4), 9, (98, 140, 72), 2)
            K.circle(d, (hx + 10, hy + 2), 8, (196, 84, 60), 2)
    save(img, name)


def props():
    img, d = K.canvas(400, 800)
    K.poly(d, [(10, 10), (390, 10), (390, 790), (10, 790)], (36, 40, 48), 5)
    K.rect(d, 24, 30, 352, 740, (226, 230, 236), 2.4)
    for y in range(80, 720, 90):                                     # a flood of message rows
        K.rect(d, 44, y, 300 - (y % 3) * 40, 56, PAL["white"], 2)
    save(img, "phone_flood")
    img, d = K.canvas(340, 200)
    K.poly(d, [(20, 20), (320, 20), (320, 140), (130, 140), (80, 190), (92, 140), (20, 140)], PAL["white"], 3.6)
    save(img, "qbubble")
    img, d = K.canvas(1000, 640)                                     # the business overview screen
    K.rect(d, 20, 20, 960, 560, (40, 44, 52), 5)
    K.rect(d, 44, 44, 912, 512, (240, 240, 236), 2.4)
    for i, x in enumerate((70, 370, 670)):
        K.rect(d, x, 80, 260, 440, PAL["white"], 3)
    for j, h in enumerate((120, 200, 160, 260)):                      # running jobs: bars
        K.rect(d, 100 + j * 52, 470 - h, 36, h, PAL["teal"], 2.4)
    for j in range(5):                                               # money in: a coin stack
        K.poly(d, [(430, 460 - j * 34), (570, 460 - j * 34), (570, 486 - j * 34), (430, 486 - j * 34)], PAL["mustard"], 2.6)
    K.poly(d, [(800, 220), (900, 400), (700, 400)], (246, 211, 207), 4)  # stuck work: an alert
    K.line(d, [(800, 280), (800, 350)], 9, RED)
    K.dot(d, (800, 378), 7, RED)
    K.rect(d, 480, 580, 40, 40, (40, 44, 52), 3)
    save(img, "dashboard")
    img, d = K.canvas(760, 900)
    K.poly(d, [(20, 24), (742, 10), (748, 880), (12, 890)], PAL["paper"], 4)
    for yy in range(170, 860, 120):
        K.line(d, [(50, yy), (710, yy - 6)], 1.6, (150, 170, 200, 255), 0.6)
    save(img, "card_summary")
    img, d = K.canvas(700, 800)                                      # framed photo of Vinayak's building lobby
    K.rect(d, 10, 10, 680, 780, (150, 108, 72), 6)
    K.rect(d, 40, 40, 620, 720, (238, 230, 214), 3)
    K.rect(d, 40, 600, 620, 160, (200, 190, 176), 2)
    K.rect(d, 300, 220, 220, 380, (176, 184, 190), 4)                 # lift, doors open
    K.rect(d, 320, 240, 180, 360, (236, 222, 180), 2.4)
    K.rect(d, 380, 150, 60, 50, (40, 44, 52), 3)
    save(img, "photo_lobby")
    img, d = K.canvas(120, 120)                                      # "going up" indicator
    K.poly(d, [(60, 16), (104, 70), (76, 70), (76, 104), (44, 104), (44, 70), (16, 70)], (95, 160, 90), 3)
    save(img, "arrow_up")
    img, d = K.canvas(140, 140)
    K.line(d, [(20, 74), (56, 112), (122, 26)], 12, GREEN, 1.4)
    save(img, "tick")
    img, d = K.canvas(140, 80)
    K.line(d, [(10, 40), (120, 40)], 6)
    K.line(d, [(96, 16), (124, 40), (96, 64)], 6)
    save(img, "arrow")


def main():
    hq()
    props()
    person("arun_window", {"head": 4, "arm_l": -8, "arm_r": 8}, "calm", ARUN)
    person("arun_flooded", {"head": 6, "reach_l": (-50, -262), "reach_r": (54, -258)}, "tired", ARUN)
    person("arun_point", {"head": -8, "reach_l": (-130, -270), "arm_r": 14}, "calm", ARUN)
    person("arun_rules", {"head": -8, "reach_l": (-110, -200), "arm_r": 14}, "calm", ARUN)
    person("arun_smile", {"head": -6, "arm_l": -18, "arm_r": 18}, "smile", ARUN)
    person("rohit_list", {"head": 8, "reach_r": (40, -150), "arm_l": -14}, "calm", ROHIT, {"r": "list"})
    person("aaji_bag", {"head": 8, "torso": -4, "reach_r": (40, -110), "arm_l": -10, "leg_l": -16, "leg_r": 14}, "smile", AAJI, {"r": "bag"})


if __name__ == "__main__":
    main()
