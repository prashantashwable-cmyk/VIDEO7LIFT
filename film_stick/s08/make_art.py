# -*- coding: utf-8 -*-
"""Layered B2 artwork for scene 08 (Kavita, accounts). Writes transparent PNGs to ./art/.
usage: python3 film_stick/s08/make_art.py
Text on cards, bubbles and stamps is drawn by the renderer (Kalam), not baked in here.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import b2ink as K  # noqa: E402
from b2ink import PAL  # noqa: E402

OUT = os.path.join(HERE, "art")
os.makedirs(OUT, exist_ok=True)
KAVITA = ("braid", "glasses", "kurta_mustard")
GREEN = (95, 128, 62)


def save(img, name):
    img.save(os.path.join(OUT, name + ".png"))
    print("art", name, img.size)


def office():
    img, d = K.canvas(1280, 1500)
    K.rect(d, 0, 0, 1280, 1500, (232, 222, 198), 0.1)              # wall
    K.rect(d, 0, 1180, 1280, 320, (150, 128, 100))                 # floor
    K.rect(d, 820, 300, 340, 380, PAL["sky"])                      # window, afternoon
    K.line(d, [(990, 300), (990, 680)], 4)
    K.line(d, [(820, 490), (1160, 490)], 4)
    for i in range(4):                                              # sunlight falling in
        K.poly(d, [(840 + i * 70, 690), (880 + i * 70, 690), (700 + i * 70, 1180), (650 + i * 70, 1180)],
               (246, 228, 170), 0.1, outline=False)
    K.circle(d, (300, 330), 70, PAL["white"], 4)                    # wall clock at two
    K.line(d, [(300, 330), (300, 280)], 4)
    K.line(d, [(300, 330), (336, 312)], 4)
    K.rect(d, 90, 520, 260, 200, PAL["cream"], 3.4)                 # notice board with slips
    for x, y in ((110, 545), (200, 560), (120, 630), (230, 640)):
        K.rect(d, x, y, 80, 54, PAL["white"], 2.4)
    save(img, "office_room")


def chair(d, x, seat):
    K.rect(d, x, seat, 170, 22, PAL["slate"], 3.2)
    K.rect(d, x - 6, seat - 190, 22, 200, PAL["slate"], 3.2)
    K.line(d, [(x + 20, seat + 22), (x + 10, seat + 140)], 5)
    K.line(d, [(x + 150, seat + 22), (x + 160, seat + 140)], 5)


def desk(d, x, top, w=460, screen=True):
    K.rect(d, x, top, w, 26, PAL["brick"], 3.4)
    K.line(d, [(x + 80, top + 26), (x + 80, top + 170)], 6)
    K.line(d, [(x + w - 24, top + 26), (x + w - 24, top + 170)], 6)
    if screen:                                                      # monitor showing the bank statement
        K.rect(d, x + 170, top - 190, 240, 160, (40, 44, 52), 3.6)
        K.rect(d, x + 184, top - 176, 212, 132, PAL["white"], 2.4)
        for i in range(5):
            yy = top - 160 + i * 24
            col = (247, 226, 140) if i == 2 else PAL["white"]
            K.rect(d, x + 192, yy, 196, 16, col, 1.4)
        K.line(d, [(x + 290, top - 30), (x + 290, top)], 8)
        K.rect(d, x + 50, top - 14, 130, 12, (60, 60, 64), 2)      # keyboard
    K.rect(d, x + w - 120, top - 70, 90, 70, PAL["paper"], 2.8)    # file stack
    K.rect(d, x + w - 126, top - 40, 100, 40, PAL["cream"], 2.8)


def kavita_desk(name, mood, head=10):
    img, d = K.canvas(900, 780)
    chair(d, 270, 470)
    K.stickman(d, (360, 462), {"torso": -14, "head": head, "reach_r": (508, 422), "reach_l": (494, 428), "elbow_out": -1,
                               "leg_r": 84, "shin_r": -84, "leg_l": 78, "shin_l": -76}, 1.0, mood, KAVITA)
    desk(d, 420, 440)
    save(img, name)


def person(name, pose, mood, extras, phone_hand=None, w=420, h=720):
    img, d = K.canvas(w, h)
    hip = (w / 2, h - 230)
    pose = {k: ((hip[0] + v[0], hip[1] + v[1]) if isinstance(v, tuple) else v) for k, v in pose.items()}
    pts = K.stickman(d, hip, pose, 1.0, mood, extras)
    if phone_hand:
        hx, hy = pts[f"hand_{phone_hand}"]
        K.phone(d, hx + (8 if phone_hand == "r" else -8), hy - 30, 46, 84, -8 if phone_hand == "r" else 8)
    save(img, name)


def props():
    img, d = K.canvas(420, 240)                                     # speech bubble (text by the renderer)
    K.poly(d, [(20, 20), (400, 20), (400, 170), (150, 170), (90, 228), (104, 170), (20, 170)], PAL["white"], 4)
    save(img, "bubble")
    img, d = K.canvas(240, 420)                                     # phone with a payment screenshot
    K.poly(d, [(20, 10), (220, 10), (220, 410), (20, 410)], (40, 44, 52), 4)
    K.rect(d, 36, 40, 168, 330, PAL["white"], 2)
    K.rect(d, 36, 40, 168, 70, (150, 200, 150), 2)
    K.circle(d, (120, 190), 40, (150, 200, 150), 3)
    K.line(d, [(98, 190), (114, 208), (146, 172)], 6, GREEN)
    K.scribble(d, 60, 260, 120, 3, 30, 3, (120, 120, 120, 255))
    save(img, "phone_screenshot")
    img, d = K.canvas(380, 200)                                     # a paper slip with a transaction number
    K.poly(d, [(14, 30), (366, 14), (370, 180), (10, 190)], PAL["paper"], 3.6)
    save(img, "slip")
    img, d = K.canvas(520, 520)                                     # the bank
    K.poly(d, [(40, 170), (260, 40), (480, 170)], PAL["cream"], 4)
    K.rect(d, 60, 170, 400, 30, PAL["warmgrey"], 3.4)
    for x in (90, 180, 270, 360):
        K.rect(d, x, 200, 50, 220, PAL["white"], 3.4)
    K.rect(d, 40, 420, 440, 40, PAL["warmgrey"], 3.4)
    K.circle(d, (260, 115), 26, PAL["mustard"], 3)
    save(img, "bank")
    img, d = K.canvas(820, 360)
    K.poly(d, [(14, 18), (806, 8), (810, 340), (8, 352)], PAL["paper"], 4)
    save(img, "card_wide")
    img, d = K.canvas(560, 300)                                     # chat message card
    K.poly(d, [(20, 20), (540, 20), (540, 230), (120, 230), (60, 285), (76, 230), (20, 230)], (214, 236, 214), 4)
    K.circle(d, (80, 80), 34, PAL["white"], 3)
    save(img, "msg_card")
    img, d = K.canvas(600, 760)                                     # bank statement sheet; row 3 is the match
    K.poly(d, [(20, 20), (580, 12), (586, 740), (14, 748)], PAL["white"], 4)
    K.rect(d, 50, 60, 500, 70, PAL["slate"], 3)
    for i in range(6):
        yy = 180 + i * 90
        if i == 2:
            K.rect(d, 40, yy - 12, 520, 70, (247, 226, 140), 2, )
        K.line(d, [(70, yy + 20), (320, yy + 18)], 3, (90, 90, 90, 255), 0.6)
        K.line(d, [(400, yy + 20), (520, yy + 20)], 3, (90, 90, 90, 255), 0.6)
    save(img, "statement")
    img, d = K.canvas(140, 140)                                     # a drawn tick
    K.line(d, [(20, 74), (56, 112), (122, 26)], 12, GREEN, 1.4)
    save(img, "tick")
    img, d = K.canvas(140, 140)                                     # a drawn cross
    K.line(d, [(26, 26), (114, 114)], 11, (181, 82, 59, 255), 1.2)
    K.line(d, [(114, 26), (26, 114)], 11, (181, 82, 59, 255), 1.2)
    save(img, "cross")
    img, d = K.canvas(320, 320)                                     # a round stamp (text by the renderer)
    K.circle(d, (160, 160), 140, None, 7, segs=48)
    K.circle(d, (160, 160), 118, None, 3, segs=48)
    save(img, "stamp_ring")
    for name, open_ in (("lock_closed", False), ("lock_open", True)):
        img, d = K.canvas(200, 240)
        if open_:
            K.line(d, [(60, 110), (60, 50), (100, 24), (140, 50), (140, 70)], 10)
        else:
            K.line(d, [(60, 110), (60, 60), (100, 30), (140, 60), (140, 110)], 10)
        K.rect(d, 36, 108, 128, 110, PAL["mustard"] if open_ else PAL["brick"], 4)
        K.circle(d, (100, 150), 14, (40, 36, 30), 3)
        save(img, name)
    img, d = K.canvas(300, 200)                                     # a stage card
    K.poly(d, [(14, 20), (286, 12), (290, 186), (10, 190)], PAL["cream"], 3.6)
    save(img, "step_card")
    img, d = K.canvas(140, 80)
    K.line(d, [(10, 40), (120, 40)], 6)
    K.line(d, [(96, 16), (124, 40), (96, 64)], 6)
    save(img, "arrow")
    img, d = K.canvas(760, 900)
    K.poly(d, [(20, 24), (742, 10), (748, 880), (12, 890)], PAL["paper"], 4)
    for yy in range(170, 860, 120):
        K.line(d, [(50, yy), (710, yy - 6)], 1.6, (150, 170, 200, 255), 0.6)
    save(img, "card_summary")
    img, d = K.canvas(1280, 1500)                                   # the customer's room, evening light
    K.rect(d, 0, 0, 1280, 1500, (226, 214, 222), 0.1)
    K.rect(d, 0, 1180, 1280, 320, (140, 120, 104))
    K.rect(d, 140, 380, 300, 260, PAL["dusk"])
    K.line(d, [(290, 380), (290, 640)], 4)
    save(img, "customer_room")


def main():
    office()
    kavita_desk("kavita_desk", "calm")
    kavita_desk("kavita_desk_puzzled", "puzzled", head=6)
    person("kavita_point", {"head": 8, "reach_r": (120, -250), "arm_l": -14}, "calm", KAVITA)
    person("kavita_phone", {"head": -8, "reach_l": (-62, -200), "arm_r": 16}, "calm", KAVITA, phone_hand="l")
    person("kavita_smile", {"head": -6, "arm_l": -22, "fore_l": -40, "arm_r": 18}, "smile", KAVITA)
    person("kavita_point_left", {"head": -8, "reach_l": (-130, -250), "arm_r": 14}, "puzzled", KAVITA)
    person("approver", {"head": -8, "reach_l": (-110, -150), "arm_r": 14}, "calm", ("tie",))
    person("customer_angry", {"head": 10, "reach_r": (62, -200), "arm_l": -60, "fore_l": -70}, "angry", ("cap", "moustache"), phone_hand="r")
    person("customer_calm", {"head": 10, "reach_r": (62, -200), "arm_l": -12}, "smile", ("cap", "moustache"), phone_hand="r")
    props()
    img, d = K.canvas(140, 140)                                     # a coin
    K.circle(d, (70, 70), 56, PAL["mustard"], 4)
    K.circle(d, (70, 70), 40, None, 2.4)
    save(img, "coin")
    img, d = K.canvas(40, 900)                                      # a dashed divider
    for y in range(20, 880, 70):
        K.line(d, [(20, y), (20, y + 40)], 4)
    save(img, "divider")


if __name__ == "__main__":
    main()
