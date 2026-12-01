# -*- coding: utf-8 -*-
"""Layered B2 artwork for scene 09 (Nilesh, quality inspector). Writes transparent PNGs to ./art/.
usage: python3 film_stick/s09/make_art.py
Text on cards, bubbles and the checklist is drawn by the renderer (Kalam), not baked in here.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import b2ink as K  # noqa: E402
from b2ink import PAL  # noqa: E402

OUT = os.path.join(HERE, "art")
os.makedirs(OUT, exist_ok=True)
NILESH = ("helmet_white", "glasses", "moustache")
SAGAR = ("helmet_orange", "vest")
GREEN = (95, 128, 62, 255)
RED = (181, 82, 59, 255)
CONCRETE = (196, 190, 178)


def save(img, name):
    img.save(os.path.join(OUT, name + ".png"))
    print("art", name, img.size)


def site():
    img, d = K.canvas(1280, 1500)
    K.rect(d, 0, 0, 1280, 1500, (226, 220, 206), 0.1)               # bare plaster
    K.rect(d, 0, 1180, 1280, 320, CONCRETE)                          # concrete floor
    K.rect(d, 440, 260, 400, 920, (70, 74, 84))                      # the lift shaft opening
    for y in (560, 760):                                             # safety bars across it
        K.rect(d, 420, y, 440, 22, PAL["mustard"], 3)
    for x in (120, 1160):                                            # scaffolding
        K.line(d, [(x, 120), (x, 1180)], 7, (120, 110, 100, 255))
    for y in (300, 620, 940):
        K.line(d, [(120, y), (300, y + 30)], 5, (120, 110, 100, 255))
        K.line(d, [(1160, y), (980, y + 30)], 5, (120, 110, 100, 255))
    K.rect(d, 920, 1080, 180, 100, PAL["warmgrey"], 3)               # cement bags
    K.rect(d, 940, 1010, 160, 70, PAL["cream"], 3)
    save(img, "site_room")


def clipboard(d, hx, hy, ang=0):
    K.poly(d, [(hx - 26, hy - 44), (hx + 30, hy - 40), (hx + 26, hy + 34), (hx - 30, hy + 30)], PAL["cream"], 3)
    K.rect(d, hx - 10, hy - 52, 22, 12, (90, 90, 90), 2)
    K.line(d, [(hx - 16, hy - 14), (hx + 16, hy - 12)], 2)
    K.line(d, [(hx - 16, hy + 2), (hx + 12, hy + 4)], 2)


def person(name, pose, mood, extras, hold=None, w=420, h=720):
    img, d = K.canvas(w, h)
    hip = (w / 2, h - 230)
    pose = {k: ((hip[0] + v[0], hip[1] + v[1]) if isinstance(v, tuple) else v) for k, v in pose.items()}
    pts = K.stickman(d, hip, pose, 1.0, mood, extras)
    for side, what in (hold or {}).items():
        hx, hy = pts[f"hand_{side}"]
        if what == "clip":
            clipboard(d, hx + (14 if side == "r" else -14), hy)
        elif what == "phone":
            K.phone(d, hx + (8 if side == "r" else -8), hy - 30, 46, 84, -8 if side == "r" else 8)
        elif what == "tape":                                          # a tape measure pulled out to the side
            K.rect(d, hx - 22, hy - 22, 44, 44, PAL["mustard"], 3)
            K.line(d, [(hx + 22, hy), (hx + 170, hy + 6)], 5, (226, 190, 60, 255), 0.6)
        elif what == "bag":                                           # tool bag
            K.rect(d, hx - 30, hy, 60, 46, PAL["slate"], 3)
            K.line(d, [(hx - 18, hy), (hx - 14, hy - 14), (hx + 14, hy - 14), (hx + 18, hy)], 3)
    save(img, name)


def shaft_diagram():
    """Lift shaft in section with a little depth: front opening, back wall, pit below the floor, headroom on top."""
    img, d = K.canvas(600, 1100)
    K.rect(d, 60, 60, 480, 80, CONCRETE, 3.4)                        # top slab
    K.poly(d, [(100, 140), (500, 140), (560, 90), (160, 90)], (210, 205, 194), 3)
    K.rect(d, 100, 140, 400, 160, (234, 238, 244), 3)                # headroom zone
    K.rect(d, 100, 300, 400, 620, PAL["white"], 3.4)                 # shaft
    K.line(d, [(100, 920), (180, 860), (580, 860)], 3)               # floor edge in depth
    K.line(d, [(500, 920), (580, 860)], 3)
    K.line(d, [(580, 90), (580, 860)], 3)
    K.rect(d, 100, 920, 400, 140, (190, 180, 165), 3.4)              # pit
    K.line(d, [(40, 920), (100, 920)], 5)
    K.line(d, [(500, 920), (560, 920)], 5)
    save(img, "shaft")


def arrows():
    img, d = K.canvas(400, 60)                                       # horizontal dimension arrow
    K.line(d, [(10, 30), (390, 30)], 4, RED)
    for x, s in ((10, 1), (390, -1)):
        K.line(d, [(x + s * 22, 14), (x, 30), (x + s * 22, 46)], 4, RED)
    save(img, "dim_h")
    img, d = K.canvas(60, 300)                                       # vertical dimension arrow
    K.line(d, [(30, 10), (30, 290)], 4, RED)
    for y, s in ((10, 1), (290, -1)):
        K.line(d, [(14, y + s * 22), (30, y), (46, y + s * 22)], 4, RED)
    save(img, "dim_v")
    img, d = K.canvas(160, 140)                                      # depth arrow, into the shaft
    K.line(d, [(14, 126), (146, 14)], 4, RED)
    K.line(d, [(14, 100), (14, 126), (40, 126)], 4, RED)
    K.line(d, [(120, 14), (146, 14), (146, 40)], 4, RED)
    save(img, "dim_d")


def props():
    img, d = K.canvas(440, 440)                                      # lift car full of people
    K.rect(d, 30, 30, 380, 380, PAL["cream"], 4)
    K.line(d, [(220, 30), (220, 410)], 2.4)
    for i, x in enumerate((90, 160, 230, 300, 360)):
        K.stickman(d, (x, 330 - (i % 2) * 6), {"head": (i % 3) - 1}, 0.36, "calm", ())
    save(img, "lift_people")
    img, d = K.canvas(320, 290)                                      # warning sign
    K.poly(d, [(160, 20), (300, 270), (20, 270)], PAL["mustard"], 5)
    K.line(d, [(160, 100), (160, 190)], 12)
    K.dot(d, (160, 228), 9)
    save(img, "warn")
    img, d = K.canvas(820, 360)
    K.poly(d, [(14, 18), (806, 8), (810, 340), (8, 352)], PAL["paper"], 4)
    save(img, "card_wide")
    img, d = K.canvas(420, 240)
    K.poly(d, [(20, 20), (400, 20), (400, 170), (150, 170), (90, 228), (104, 170), (20, 170)], PAL["white"], 4)
    save(img, "bubble")
    img, d = K.canvas(140, 140)
    K.line(d, [(20, 74), (56, 112), (122, 26)], 12, GREEN, 1.4)
    save(img, "tick")
    img, d = K.canvas(140, 140)
    K.line(d, [(26, 26), (114, 114)], 11, RED, 1.2)
    K.line(d, [(114, 26), (26, 114)], 11, RED, 1.2)
    save(img, "cross")
    img, d = K.canvas(180, 160)                                      # "send back" arrow
    K.line(d, [(150, 40), (90, 20), (40, 50), (30, 100), (60, 140)], 6, RED)
    K.line(d, [(30, 116), (60, 140), (88, 120)], 6, RED)
    save(img, "back_arrow")
    for name, fault in (("panel", True), ("panel_fixed", False)):    # electrical panel with the earthing point
        img, d = K.canvas(420, 560)
        K.rect(d, 30, 30, 360, 500, (176, 184, 190), 4)
        K.rect(d, 60, 70, 300, 200, (226, 230, 232), 3)
        for x in (90, 160, 230, 300):
            K.rect(d, x, 110, 40, 120, (60, 64, 70), 2.6)
        K.line(d, [(210, 300), (210, 400)], 5, GREEN if not fault else (60, 60, 60, 255))
        for i, half in enumerate((60, 40, 20)):                       # earth symbol
            K.line(d, [(210 - half, 400 + i * 22), (210 + half, 400 + i * 22)], 5)
        if fault:
            K.line(d, [(196, 330), (222, 344), (198, 358), (224, 372)], 4, RED)   # a break in the wire
        save(img, name)
    img, d = K.canvas(200, 200)                                      # red ring around the fault
    K.circle(d, (100, 100), 84, None, 7, segs=40)
    save(img, "ring")
    for name, fixed in (("phone_fault", False), ("phone_fixed", True)):
        img, d = K.canvas(240, 420)
        K.poly(d, [(20, 10), (220, 10), (220, 410), (20, 410)], (40, 44, 52), 4)
        K.rect(d, 36, 40, 168, 330, (226, 230, 232), 2)
        K.rect(d, 70, 90, 100, 200, (176, 184, 190), 3)
        K.line(d, [(120, 200), (120, 250)], 4, GREEN if fixed else (60, 60, 60, 255))
        for i, half in enumerate((24, 16, 8)):
            K.line(d, [(120 - half, 250 + i * 12), (120 + half, 250 + i * 12)], 3)
        if fixed:
            K.line(d, [(80, 330), (108, 356), (160, 304)], 7, GREEN)
        else:
            K.circle(d, (120, 214), 30, None, 4, segs=24)
        save(img, name)
    img, d = K.canvas(760, 700)                                      # inspection checklist: 4 rows x (yes / no / n.a.)
    K.poly(d, [(14, 20), (746, 10), (750, 690), (10, 694)], PAL["white"], 4)
    for i in range(4):
        y = 170 + i * 120
        K.line(d, [(30, y + 90), (730, y + 88)], 1.6, (150, 170, 200, 255), 0.6)
        for x in (360, 470, 600):
            K.rect(d, x, y + 6, 66, 66, PAL["paper"], 2.8)
    save(img, "checklist")
    img, d = K.canvas(760, 900)
    K.poly(d, [(20, 24), (742, 10), (748, 880), (12, 890)], PAL["paper"], 4)
    for yy in range(170, 860, 120):
        K.line(d, [(50, yy), (710, yy - 6)], 1.6, (150, 170, 200, 255), 0.6)
    save(img, "card_summary")


def main():
    site()
    shaft_diagram()
    arrows()
    props()
    person("nilesh_walk", {"torso": 4, "head": -6, "leg_l": -22, "shin_l": 10, "leg_r": 20, "shin_r": 6, "arm_l": 20, "arm_r": -16},
           "calm", NILESH, {"r": "clip"})
    person("nilesh_think", {"head": 8, "reach_l": (-50, -262), "arm_r": 16}, "puzzled", NILESH, {"r": "clip"})
    person("nilesh_tape", {"head": 10, "reach_r": (120, -150), "arm_l": -14}, "calm", NILESH, {"r": "tape"})
    person("nilesh_clip", {"head": -6, "reach_r": (40, -150), "reach_l": (-20, -140), "elbow_out": -1}, "calm", NILESH, {"r": "clip"})
    person("nilesh_point", {"head": -8, "reach_l": (-120, -250), "arm_r": 14}, "calm", NILESH, {"r": "clip"})
    person("nilesh_show", {"head": -8, "reach_l": (-110, -170), "arm_r": 14}, "calm", NILESH, {"l": "phone"})
    person("nilesh_smile", {"head": -6, "arm_l": -16, "arm_r": 16}, "smile", NILESH, {"r": "clip"})
    person("sagar_annoyed", {"head": 8, "arm_l": -70, "fore_l": -40, "arm_r": 60, "fore_r": 40}, "angry", SAGAR, {"r": "bag"})
    person("sagar_ok", {"head": 8, "arm_l": -14, "arm_r": 14}, "smile", SAGAR, {"r": "bag"})


if __name__ == "__main__":
    main()
