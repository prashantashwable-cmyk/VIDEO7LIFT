# -*- coding: utf-8 -*-
"""Layered B2 artwork for scene 13 (Rohit, administrator). Writes transparent PNGs to ./art/.
usage: python3 film_stick/s13/make_art.py
The office background is scene 08's (the AIEC office). Text is drawn by the renderer (Kalam).
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import b2ink as K  # noqa: E402
from b2ink import PAL  # noqa: E402

OUT = os.path.join(HERE, "art")
os.makedirs(OUT, exist_ok=True)
ROHIT = ("glasses", "tie")
VIJAY = ("moustache", "kurta_brick")
SHEKHAR = ("beard", "kurta_slate")
VINAYAK = ("glasses", "moustache", "kurta_cream")
GREEN = (95, 128, 62, 255)
RED = (181, 82, 59, 255)


def save(img, name):
    img.save(os.path.join(OUT, name + ".png"))
    print("art", name, img.size)


def chair(d, x, seat):
    K.rect(d, x, seat, 170, 22, PAL["slate"], 3.2)
    K.rect(d, x - 6, seat - 190, 22, 200, PAL["slate"], 3.2)
    K.line(d, [(x + 20, seat + 22), (x + 10, seat + 140)], 5)
    K.line(d, [(x + 150, seat + 22), (x + 160, seat + 140)], 5)


def desk(d, x, top, w=460):
    K.rect(d, x, top, w, 26, PAL["brick"], 3.4)
    K.line(d, [(x + 80, top + 26), (x + 80, top + 170)], 6)
    K.line(d, [(x + w - 24, top + 26), (x + w - 24, top + 170)], 6)
    K.rect(d, x + 170, top - 190, 240, 160, (40, 44, 52), 3.6)
    K.rect(d, x + 184, top - 176, 212, 132, PAL["white"], 2.4)
    for i, col in enumerate(((246, 211, 207), (247, 226, 140), (247, 226, 140), (214, 236, 214))):
        K.rect(d, x + 192, top - 166 + i * 30, 196, 20, col, 1.4)
    K.line(d, [(x + 290, top - 30), (x + 290, top)], 8)
    K.rect(d, x + 50, top - 14, 130, 12, (60, 60, 64), 2)


def rohit_desk(name, mood, head=10):
    img, d = K.canvas(900, 780)
    chair(d, 270, 470)
    K.stickman(d, (360, 462), {"torso": -14, "head": head, "reach_r": (508, 422), "reach_l": (494, 428), "elbow_out": -1,
                               "leg_r": 84, "shin_r": -84, "leg_l": 78, "shin_l": -76}, 1.0, mood, ROHIT)
    desk(d, 420, 440)
    save(img, name)


def person(name, pose, mood, extras, hold=None, w=420, h=720):
    img, d = K.canvas(w, h)
    hip = (w / 2, h - 230)
    pose = {k: ((hip[0] + v[0], hip[1] + v[1]) if isinstance(v, tuple) else v) for k, v in pose.items()}
    pts = K.stickman(d, hip, pose, 1.0, mood, extras)
    for side, what in (hold or {}).items():
        hx, hy = pts[f"hand_{side}"]
        if what == "phone":
            K.phone(d, hx + (8 if side == "r" else -8), hy - 30, 46, 84, -8 if side == "r" else 8)
    save(img, name)


def props():
    img, d = K.canvas(240, 200)                                      # ringing desk phone
    K.poly(d, [(40, 110), (200, 110), (220, 180), (20, 180)], (60, 64, 70), 4)
    K.poly(d, [(30, 90), (60, 60), (180, 60), (210, 90), (180, 100), (60, 100)], (60, 64, 70), 3.4)
    K.circle(d, (120, 145), 18, (200, 205, 210), 2.6)
    for s in (-1, 1):
        K.line(d, [(120 + s * 110, 40), (120 + s * 126, 70), (120 + s * 110, 100)], 4, RED)
    save(img, "phone_ring")
    for name, col in (("bar_red", (196, 62, 52)), ("bar_amber", (226, 170, 60)), ("bar_green", (95, 128, 62))):
        img, d = K.canvas(30, 90)
        K.rect(d, 4, 4, 22, 82, col, 2.4)
        save(img, name)
    img, d = K.canvas(400, 240)                                      # delivery van with a clock: delayed
    K.poly(d, [(20, 80), (260, 80), (260, 200), (20, 200)], PAL["white"], 4)
    K.poly(d, [(260, 120), (330, 120), (370, 165), (370, 200), (260, 200)], PAL["teal"], 4)
    for x in (80, 310):
        K.circle(d, (x, 206), 24, (60, 58, 56), 4)
    K.circle(d, (140, 70), 54, PAL["cream"], 4)
    K.line(d, [(140, 70), (140, 34)], 4)
    K.line(d, [(140, 70), (168, 84)], 4)
    save(img, "van_late")
    for name, col in (("tag_amber", (247, 220, 150)), ("tag_red", (246, 211, 207))):
        img, d = K.canvas(600, 200)
        K.poly(d, [(80, 20), (580, 16), (586, 184), (80, 180), (14, 100)], col, 4)
        K.circle(d, (80, 100), 16, None, 3)
        save(img, name)
    img, d = K.canvas(120, 120)                                      # pause sign
    K.circle(d, (60, 60), 50, PAL["white"], 4)
    K.rect(d, 38, 34, 14, 52, (60, 60, 60), 2)
    K.rect(d, 68, 34, 14, 52, (60, 60, 60), 2)
    save(img, "pause")
    img, d = K.canvas(140, 140)
    K.line(d, [(26, 26), (114, 114)], 11, RED, 1.2)
    K.line(d, [(114, 26), (26, 114)], 11, RED, 1.2)
    save(img, "cross")
    img, d = K.canvas(140, 140)
    K.line(d, [(20, 74), (56, 112), (122, 26)], 12, GREEN, 1.4)
    save(img, "tick")
    img, d = K.canvas(760, 900)
    K.poly(d, [(20, 24), (742, 10), (748, 880), (12, 890)], PAL["paper"], 4)
    for yy in range(170, 860, 120):
        K.line(d, [(50, yy), (710, yy - 6)], 1.6, (150, 170, 200, 255), 0.6)
    save(img, "card_summary")
    img, d = K.canvas(400, 150)                                      # small note chip
    K.poly(d, [(14, 14), (386, 10), (390, 136), (10, 140)], PAL["white"], 3.4)
    save(img, "chip")


def main():
    shutil.copyfile(os.path.join(HERE, "..", "s08", "art", "office_room.png"), os.path.join(OUT, "office_room.png"))
    props()
    rohit_desk("rohit_desk_busy", "puzzled", head=6)
    person("rohit_point", {"head": -8, "reach_l": (-130, -250), "arm_r": 14}, "calm", ROHIT)
    person("rohit_phone", {"head": 8, "reach_r": (62, -200), "arm_l": -14}, "calm", ROHIT, {"r": "phone"})
    person("rohit_smile", {"head": -6, "arm_l": -18, "arm_r": 18}, "smile", ROHIT)
    person("vijay_mini", {"head": -8, "arm_l": -12, "arm_r": 12}, "calm", VIJAY, {"l": "phone"})
    person("shekhar_mini", {"head": -8, "arm_l": -12, "arm_r": 12}, "calm", SHEKHAR, {"l": "phone"})
    person("vinayak_mini", {"head": -8, "arm_l": -12, "arm_r": 12}, "calm", VINAYAK, {"l": "phone"})


if __name__ == "__main__":
    main()
