# -*- coding: utf-8 -*-
"""Painted background plates for dialogue close-ups (seen through f/2 depth of field,
so only light shapes and colour matter).  Lobby plates come from the 3D set instead
(pilot/lobby.py --plates).

    python3 aiec/pilot/plates.py        -> aiec/build/pilot/plates/{helpdesk,service,md_office}.png
Needs Pillow + numpy (system Python).
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "build", "pilot", "plates")
W, H = 1080, 1920
rng = np.random.default_rng(7)


def grad(top, bottom):
    t = np.linspace(0, 1, H)[:, None, None]
    img = (np.array(top)[None, None] * (1 - t) + np.array(bottom)[None, None] * t) * np.ones((H, W, 3))
    return Image.fromarray(np.clip(img * 255, 0, 255).astype(np.uint8))


def glow(base, shapes, blur):
    """Additively blend blurred light shapes onto base."""
    layer = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(layer)
    for kind, box, col in shapes:
        c = tuple(int(255 * v) for v in col)
        (d.rectangle if kind == "rect" else d.ellipse)(box, fill=c)
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    a = np.asarray(base, np.float32) + np.asarray(layer, np.float32)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def city_window(x0, y0, x1, y1, n, warm=0.6):
    shapes = [("rect", (x0, y0, x1, y1), (0.03, 0.05, 0.09))]
    for _ in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0 + (y1 - y0) * 0.3, y1)
        r = rng.uniform(4, 11)
        c = (1.0, 0.72, 0.4) if rng.random() < warm else (0.75, 0.85, 1.0)
        k = rng.uniform(0.25, 0.9)
        shapes.append(("ellipse", (x - r, y - r, x + r, y + r), tuple(v * k for v in c)))
    return shapes


def monitor(x, y, w, h, col, k=1.0):
    out = [("rect", (x, y, x + w, y + h), tuple(v * 0.55 * k for v in col))]
    for i in range(5):  # UI rows
        yy = y + h * (0.15 + 0.15 * i)
        out.append(("rect", (x + w * 0.08, yy, x + w * rng.uniform(0.4, 0.9), yy + h * 0.05), tuple(v * k for v in col)))
    return out


def helpdesk():
    img = grad((0.025, 0.03, 0.05), (0.05, 0.055, 0.07))
    sh = city_window(60, 180, 1020, 760, 160)
    sh += [("rect", (60 + i * 240, 180, 72 + i * 240, 760), (0, 0, 0)) for i in range(5)]  # mullions
    for x, y, c in ((90, 980, (0.25, 0.75, 1.0)), (420, 1010, (0.2, 0.85, 0.8)), (720, 970, (0.4, 0.6, 1.0))):
        sh += monitor(x, y, 270, 170, c)
    sh += [("ellipse", (880, 1180, 960, 1260), (1.0, 0.6, 0.25)), ("ellipse", (150, 1240, 200, 1290), (1.0, 0.5, 0.2))]
    sh += [("rect", (0, 1330, W, 1400), (0.06, 0.06, 0.07))]  # desk edge catching monitor light
    return glow(img, sh, 10)


def service():
    img = grad((0.02, 0.03, 0.045), (0.04, 0.05, 0.065))
    sh = [("rect", (120, 260, 960, 760), (0.04, 0.12, 0.2))]  # wall display: city map
    for _ in range(40):
        x, y = rng.uniform(150, 930), rng.uniform(290, 730)
        c = (0.1, 0.95, 0.8) if rng.random() < 0.8 else (1.0, 0.25, 0.2)
        sh.append(("ellipse", (x - 7, y - 7, x + 7, y + 7), c))
    for i in range(6):
        sh.append(("rect", (150, 300 + 70 * i, 150 + rng.uniform(200, 760), 304 + 70 * i), (0.08, 0.3, 0.4)))
    for x, y, c in ((60, 1000, (0.3, 0.7, 1.0)), (380, 980, (0.2, 0.9, 0.75)), (700, 1010, (1.0, 0.45, 0.3))):
        sh += monitor(x, y, 290, 180, c, 0.9)
    sh += [("ellipse", (500, 120, 580, 200), (0.9, 0.95, 1.0))]  # ceiling light
    return glow(img, sh, 11)


def md_office():
    img = grad((0.42, 0.40, 0.37), (0.24, 0.21, 0.18))
    sh = [("rect", (0, 120, 560, 1250), (0.85, 0.9, 0.95))]  # bright morning window
    sh += [("rect", (180 * i, 120, 180 * i + 14, 1250), (-0.6, -0.6, -0.6)) for i in range(1, 4)]
    sh += [("rect", (0, 640, 560, 652), (-0.6, -0.6, -0.6))]
    sh += [("rect", (650, 300, 1040, 1150), (0.12, 0.08, 0.05))]  # bookshelf
    for r in range(5):
        for k in range(6):
            sh.append(("rect", (665 + k * 62, 330 + r * 160, 705 + k * 62, 450 + r * 160),
                       tuple(rng.uniform(0.08, 0.3) * np.array((1.0, 0.8, 0.6)))))
    sh += [("ellipse", (560 + dx, 1050 + dy, 700 + dx, 1190 + dy), (0.05, 0.16, 0.05))
           for dx, dy in ((0, 0), (40, -90), (-30, -60), (70, -20))]  # plant
    sh += [("rect", (600, 1250, 900, 1430), (0.25, 0.55, 0.75))]  # dashboard monitor
    base = glow(img, sh, 14)
    return base


def site_office():  # project site cabin: drawings on the wall, window, tube light
    img = grad((0.46, 0.45, 0.42), (0.26, 0.24, 0.21))
    sh = [("rect", (620, 160, 1080, 900), (0.8, 0.85, 0.9))]  # window (daylight)
    sh += [("rect", (60, 380, 520, 900), (0.55, 0.62, 0.72))]  # pinned drawing (blueprint blue)
    sh += [("rect", (90 + 60 * k, 420, 96 + 60 * k, 860), (0.75, 0.8, 0.9)) for k in range(7)]
    sh += [("rect", (40, 120, 560, 150), (1.0, 1.0, 0.95))]  # tube light
    sh += [("ellipse", (180, 1150, 330, 1300), (0.9, 0.75, 0.1))]  # hard hat on the desk
    sh += [("rect", (0, 1350, W, 1420), (0.18, 0.15, 0.12))]
    return glow(img, sh, 13)


def builder_office():  # warm wood, building model, window
    img = grad((0.36, 0.28, 0.20), (0.18, 0.13, 0.09))
    sh = [("rect", (0, 200, 470, 1100), (0.85, 0.82, 0.75))]  # window
    sh += [("rect", (560, 640, 860, 1240), (0.55, 0.5, 0.42))]  # tower model
    sh += [("rect", (585 + 50 * c, 680 + 70 * r, 615 + 50 * c, 720 + 70 * r), (0.95, 0.85, 0.55))
           for r in range(7) for c in range(5)]
    sh += [("ellipse", (880, 1060, 980, 1160), (1.0, 0.7, 0.35))]  # desk lamp
    return glow(img, sh, 13)


def warehouse():  # racks, cartons, high-bay lights
    img = grad((0.20, 0.22, 0.25), (0.10, 0.10, 0.11))
    sh = []
    for x in (40, 380, 720):
        sh.append(("rect", (x, 300, x + 300, 1500), (0.06, 0.07, 0.09)))  # rack frame
        for r in range(5):
            for c in range(3):
                col = (0.45, 0.33, 0.2) if (r + c) % 2 else (0.5, 0.4, 0.25)
                sh.append(("rect", (x + 10 + c * 95, 330 + r * 230, x + 90 + c * 95, 500 + r * 230), col))
    sh += [("ellipse", (140 + 330 * k, 90, 260 + 330 * k, 150), (1.0, 1.0, 0.95)) for k in range(3)]  # high bays
    return glow(img, sh, 12)


def accounts_office():  # file shelves, window, desk monitor
    img = grad((0.40, 0.40, 0.42), (0.22, 0.22, 0.24))
    sh = [("rect", (640, 180, 1080, 950), (0.8, 0.85, 0.92))]  # window
    for r in range(4):
        for k in range(9):
            col = [(0.6, 0.15, 0.12), (0.15, 0.25, 0.55), (0.75, 0.6, 0.15)][(r + k) % 3]
            sh.append(("rect", (40 + k * 60, 300 + r * 230, 90 + k * 60, 500 + r * 230), col))  # binders
    sh += [("rect", (300, 1180, 620, 1380), (0.3, 0.6, 0.85))]  # monitor
    return glow(img, sh, 13)


def machine_room():  # lift machine room: green traction machine, governor, controller panel LEDs
    img = grad((0.24, 0.26, 0.27), (0.12, 0.12, 0.12))
    sh = [("rect", (80, 820, 560, 1300), (0.12, 0.3, 0.18))]  # machine body
    sh += [("ellipse", (180, 640, 460, 920), (0.25, 0.27, 0.3))]  # sheave
    sh += [("ellipse", (640, 760, 820, 940), (0.65, 0.55, 0.12))]  # governor (yellow)
    sh += [("rect", (860, 420, 1060, 1300), (0.2, 0.22, 0.25))]  # controller cabinet
    sh += [("ellipse", (900 + 40 * (k % 3), 520 + 50 * (k // 3), 920 + 40 * (k % 3), 540 + 50 * (k // 3)),
            (0.2, 1.0, 0.4) if k % 4 else (1.0, 0.3, 0.2)) for k in range(12)]
    sh += [("rect", (60, 120, 1020, 160), (1.0, 1.0, 0.95))]  # tube light
    return glow(img, sh, 12)


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, fn in (("helpdesk", helpdesk), ("service", service), ("md_office", md_office),
                     ("site_office", site_office), ("builder_office", builder_office),
                     ("warehouse", warehouse), ("accounts_office", accounts_office), ("machine_room", machine_room)):
        fn().save(os.path.join(OUT, name + ".png"))
        print("plate", name)


if __name__ == "__main__":
    main()
