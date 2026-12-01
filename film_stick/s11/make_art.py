# -*- coding: utf-8 -*-
"""Layered B2 artwork for scene 11 (Vijay Kadam, licensed partner company). Writes transparent PNGs to ./art/.
usage: python3 film_stick/s11/make_art.py
Text on cards and screens is drawn by the renderer (Kalam), not baked in here.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import b2ink as K  # noqa: E402
from b2ink import PAL  # noqa: E402

OUT = os.path.join(HERE, "art")
os.makedirs(OUT, exist_ok=True)
VIJAY = ("moustache", "kurta_brick")
SAGAR = ("helmet_orange", "vest")
GREEN = (95, 128, 62, 255)
RED = (181, 82, 59, 255)


def save(img, name):
    img.save(os.path.join(OUT, name + ".png"))
    print("art", name, img.size)


def office():
    img, d = K.canvas(1280, 1500)
    K.rect(d, 0, 0, 1280, 1500, (226, 218, 200), 0.1)
    K.rect(d, 0, 1180, 1280, 320, (160, 138, 110))
    K.rect(d, 740, 100, 380, 280, (150, 108, 72), 4)                 # framed licence
    K.rect(d, 770, 130, 320, 220, PAL["paper"], 3)
    K.circle(d, (1040, 300), 30, (196, 62, 52), 3)
    K.rect(d, 90, 160, 300, 240, PAL["sky"], 4)                      # window
    K.line(d, [(240, 160), (240, 400)], 4)
    K.rect(d, 80, 1080, 520, 100, (150, 108, 72), 3.4)               # a low bench along the wall
    save(img, "office_kadam")


def person(name, pose, mood, extras, hold=None, w=420, h=720):
    img, d = K.canvas(w, h)
    hip = (w / 2, h - 230)
    pose = {k: ((hip[0] + v[0], hip[1] + v[1]) if isinstance(v, tuple) else v) for k, v in pose.items()}
    pts = K.stickman(d, hip, pose, 1.0, mood, extras)
    for side, what in (hold or {}).items():
        hx, hy = pts[f"hand_{side}"]
        if what == "phone":
            K.phone(d, hx + (8 if side == "r" else -8), hy - 30, 46, 84, -8 if side == "r" else 8)
        elif what == "ledger":
            K.poly(d, [(hx - 40, hy - 10), (hx + 40, hy - 16), (hx + 44, hy + 50), (hx - 36, hy + 56)], PAL["paper"], 3)
        elif what == "bag":
            K.rect(d, hx - 30, hy, 60, 46, PAL["slate"], 3)
    save(img, name)


def props():
    img, d = K.canvas(400, 800)                                      # phone with a blank opportunity screen
    K.poly(d, [(10, 10), (390, 10), (390, 790), (10, 790)], (36, 40, 48), 5)
    K.rect(d, 24, 30, 352, 740, PAL["white"], 2.4)
    K.rect(d, 24, 30, 352, 90, PAL["teal"], 2.4)
    for y in (560, 610, 660):                                        # hidden customer details, blurred
        K.rect(d, 50, y, 230, 26, (210, 210, 212), 1.2)
    save(img, "phone_opp")
    for name, open_ in (("lock_closed", False), ("lock_open", True)):
        img, d = K.canvas(200, 240)
        if open_:
            K.line(d, [(60, 110), (60, 50), (100, 24), (140, 50), (140, 70)], 10)
        else:
            K.line(d, [(60, 110), (60, 60), (100, 30), (140, 60), (140, 110)], 10)
        K.rect(d, 36, 108, 128, 110, PAL["mustard"] if open_ else PAL["brick"], 4)
        K.circle(d, (100, 150), 14, (40, 36, 30), 3)
        save(img, name)
    img, d = K.canvas(400, 300)                                      # three experienced technicians
    for i, (x, hel) in enumerate(((80, "helmet_orange"), (200, "helmet"), (320, "helmet"))):
        K.stickman(d, (x, 220), {"head": (i - 1) * 6, "arm_l": -10, "arm_r": 10}, 0.42, "smile", (hel,))
    save(img, "team3")
    img, d = K.canvas(140, 140)                                      # leader's star badge
    pts = []
    import math
    for i in range(10):
        r = 60 if i % 2 == 0 else 26
        a = math.radians(-90 + i * 36)
        pts.append((70 + r * math.cos(a), 70 + r * math.sin(a)))
    K.poly(d, pts, PAL["mustard"], 3)
    save(img, "badge")
    img, d = K.canvas(160, 190)                                      # a document with a tick
    K.poly(d, [(20, 14), (110, 10), (140, 40), (140, 176), (20, 180)], PAL["white"], 3.4)
    for y in (60, 90, 120):
        K.line(d, [(40, y), (116, y - 2)], 2.2, (120, 120, 120, 255), 0.5)
    K.line(d, [(64, 150), (84, 168), (124, 130)], 8, GREEN, 1.0)
    save(img, "doc_ok")
    img, d = K.canvas(220, 220)                                      # AIEC office building
    K.rect(d, 40, 40, 140, 160, PAL["slate"], 4)
    for y in (70, 110, 150):
        for x in (60, 120):
            K.rect(d, x, y, 30, 24, PAL["white"], 2)
    K.rect(d, 30, 26, 160, 18, PAL["teal"], 3)
    save(img, "icon_aiec")
    img, d = K.canvas(220, 220)                                      # the partner company: a small shop front
    K.rect(d, 30, 80, 160, 120, PAL["cream"], 4)
    K.poly(d, [(20, 80), (200, 80), (180, 40), (40, 40)], PAL["brick"], 3.4)
    K.rect(d, 90, 130, 40, 70, PAL["slate"], 3)
    save(img, "icon_company")
    img, d = K.canvas(220, 220)                                      # the technicians
    for x in (70, 150):
        K.stickman(d, (x, 170), {"arm_l": -12, "arm_r": 12}, 0.32, "smile", ("helmet",))
    save(img, "icon_techs")
    img, d = K.canvas(140, 140)
    K.circle(d, (70, 70), 56, PAL["mustard"], 4)
    K.circle(d, (70, 70), 40, None, 2.4)
    save(img, "coin")
    img, d = K.canvas(140, 80)
    K.line(d, [(10, 40), (120, 40)], 6)
    K.line(d, [(96, 16), (124, 40), (96, 64)], 6)
    save(img, "arrow")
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


def main():
    office()
    props()
    person("vijay_licence", {"head": 8, "reach_r": (150, -300), "arm_l": -14}, "smile", VIJAY)
    person("vijay_think", {"head": 8, "reach_r": (40, -262), "arm_l": -14}, "puzzled", VIJAY)
    person("vijay_phone", {"head": -8, "reach_l": (-80, -180), "arm_r": 14}, "calm", VIJAY, {"l": "phone"})
    person("vijay_choose", {"head": 8, "reach_r": (150, -230), "arm_l": -14}, "calm", VIJAY)
    person("vijay_check", {"head": -6, "reach_r": (40, -150), "reach_l": (-20, -140), "elbow_out": -1}, "calm", VIJAY, {"r": "ledger"})
    person("vijay_talk", {"head": 8, "arm_r": 60, "fore_r": 50, "arm_l": -14}, "smile", VIJAY)
    person("sagar_lead", {"head": -6, "arm_l": -14, "arm_r": 14}, "smile", SAGAR)
    person("helper_a", {"head": -6, "arm_l": -12, "arm_r": 12}, "calm", ("helmet",))
    person("helper_b", {"head": -6, "arm_l": -12}, "calm", ("helmet",), {"r": "bag"})
    person("sagar_listen", {"head": -8, "arm_l": -12, "arm_r": 12}, "smile", SAGAR)


if __name__ == "__main__":
    main()
