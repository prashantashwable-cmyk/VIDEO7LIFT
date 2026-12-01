# -*- coding: utf-8 -*-
"""A tiny hand-drawn ink kit for the stickman-video-director B2 style (warm paper, irregular fine ink,
muted colour). Draws at 2x design units onto transparent PNG layers.

Everything is code: figures are posed with joint angles so the same Nikhil can ride, stand, hold a phone
or slump on coming home, and props are drawn as simple coloured shapes with a wobbly ink outline.
"""
import math
import random

from PIL import Image, ImageDraw

INK = (43, 38, 32, 255)
PAL = {
    "brick": (181, 82, 59), "slate": (79, 109, 138), "mustard": (216, 165, 64), "olive": (125, 143, 78),
    "warmgrey": (140, 130, 115), "cream": (239, 227, 200), "sky": (172, 196, 214), "dusk": (214, 150, 120),
    "night": (70, 76, 110), "teal": (63, 128, 126), "maroon": (128, 40, 44), "paper": (247, 240, 224),
    "white": (252, 250, 244), "leaf": (98, 128, 72), "sun": (236, 150, 60), "rose": (196, 104, 110),
}
S = 2          # pixels per design unit
rng = random.Random(6)


def canvas(w, h):
    img = Image.new("RGBA", (int(w * S), int(h * S)), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def _jit(p, a):
    return (p[0] + rng.uniform(-a, a), p[1] + rng.uniform(-a, a))


def line(d, pts, width=4.0, color=INK, wobble=1.2, closed=False):
    """A slightly irregular ink stroke through design-unit points."""
    pts = [(x * S, y * S) for x, y in pts]
    if closed:
        pts = pts + [pts[0]]
    dense = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 14))
        for i in range(n):
            t = i / n
            dense.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    dense.append(pts[-1])
    dense = [_jit(p, wobble) for p in dense]
    for (a, b) in zip(dense, dense[1:]):
        w = width * S * rng.uniform(0.85, 1.12)
        d.line([a, b], fill=color, width=max(1, int(round(w))))
        r = w / 2
        d.ellipse([b[0] - r, b[1] - r, b[0] + r, b[1] + r], fill=color)


def poly(d, pts, fill, width=3.5, outline=True):
    d.polygon([(x * S, y * S) for x, y in pts], fill=fill + (255,) if len(fill) == 3 else fill)
    if outline:
        line(d, pts, width, closed=True)


def circle(d, c, r, fill=None, width=3.5, segs=36):
    pts = [(c[0] + r * math.cos(2 * math.pi * i / segs), c[1] + r * math.sin(2 * math.pi * i / segs)) for i in range(segs)]
    if fill:
        d.polygon([(x * S, y * S) for x, y in pts], fill=fill + (255,) if len(fill) == 3 else fill)
    line(d, pts, width, closed=True, wobble=0.8)


def rect(d, x, y, w, h, fill, width=3.5):
    poly(d, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], fill, width)


def dot(d, c, r=4, color=INK):
    d.ellipse([(c[0] - r) * S, (c[1] - r) * S, (c[0] + r) * S, (c[1] + r) * S], fill=color)


def scribble(d, x, y, w, rows=3, gap=22, width=2.6, color=INK):
    for i in range(rows):
        ww = w * rng.uniform(0.55, 1.0)
        pts = [(x + k * ww / 8, y + i * gap + rng.uniform(-3, 3)) for k in range(9)]
        line(d, pts, width, color, wobble=1.6)


# ----------------------------------------------------------------- the stickman

def _pt(o, ang, ln):
    a = math.radians(ang)
    return (o[0] + ln * math.sin(a), o[1] + ln * math.cos(a))


def _ik(root, target, l1, l2, bend=1, knee=False):
    """Two-bone reach: returns (joint, end). The end stops short if the target is out of reach."""
    dx, dy = target[0] - root[0], target[1] - root[1]
    dist = max(1e-6, math.hypot(dx, dy))
    reach = min(dist, (l1 + l2) * 0.999)
    a = (l1 * l1 + reach * reach - l2 * l2) / (2 * l1 * reach)
    a = math.acos(max(-1.0, min(1.0, a)))
    base = math.atan2(dy, dx)
    ang = base + a * bend * (-1 if knee else 1)
    joint = (root[0] + l1 * math.cos(ang), root[1] + l1 * math.sin(ang))
    end = (root[0] + dx / dist * reach, root[1] + dy / dist * reach)
    return joint, end


def stickman(d, hip, pose=None, scale=1.0, mood="calm", extras=()):
    """Draw a round-headed stickman with joint angles in degrees (0 = straight down, positive = toward +x).
    pose keys: torso (lean), head (tilt), arm_l/arm_r (upper), fore_l/fore_r (elbow, relative),
    leg_l/leg_r (thigh), shin_l/shin_r (relative). Returns named points (hands, head centre) for props."""
    p = {"torso": 0, "head": 0, "arm_l": -18, "arm_r": 18, "fore_l": 0, "fore_r": 0,
         "leg_l": -10, "leg_r": 10, "shin_l": 0, "shin_r": 0}
    p.update(pose or {})
    k = scale
    neck = _pt(hip, 180 + p["torso"], 190 * k)
    head_c = _pt(neck, 180 + p["torso"] + p["head"], 52 * k)
    pts = {"hip": hip, "neck": neck, "head": head_c}
    lw = 4.6 * k
    line(d, [hip, neck], lw)
    kurta = next((e for e in extras if e.startswith("kurta")), None)
    if kurta:                               # a tunic over the torso, drawn under the limbs
        col = PAL.get(kurta[6:], PAL["mustard"]) if "_" in kurta else PAL["mustard"]
        sh = _pt(neck, 180 + p["torso"], -10 * k)
        a, b_ = math.radians(p["torso"]), 1
        ux, uy = math.cos(a), -math.sin(a)          # across the body
        dn = _pt(hip, p["torso"], 70 * k)           # hem below the hip
        poly(d, [(sh[0] - 24 * k * ux, sh[1] - 24 * k * uy), (sh[0] + 24 * k * ux, sh[1] + 24 * k * uy),
                 (dn[0] + 44 * k * ux, dn[1] + 44 * k * uy), (dn[0] - 44 * k * ux, dn[1] - 44 * k * uy)], col, 3.2 * k)
    if any(e.startswith("vest") for e in extras):   # hi-vis safety vest with two reflective bands
        sh = _pt(neck, 180 + p["torso"], -12 * k)
        a = math.radians(p["torso"])
        ux, uy = math.cos(a), -math.sin(a)
        dn = _pt(hip, p["torso"], 6 * k)
        pts4 = [(sh[0] - 30 * k * ux, sh[1] - 30 * k * uy), (sh[0] + 30 * k * ux, sh[1] + 30 * k * uy),
                (dn[0] + 36 * k * ux, dn[1] + 36 * k * uy), (dn[0] - 36 * k * ux, dn[1] - 36 * k * uy)]
        poly(d, pts4, (232, 120, 40), 3.2 * k)
        for f in (0.45, 0.72):
            l0 = (pts4[0][0] + (pts4[3][0] - pts4[0][0]) * f, pts4[0][1] + (pts4[3][1] - pts4[0][1]) * f)
            r0 = (pts4[1][0] + (pts4[2][0] - pts4[1][0]) * f, pts4[1][1] + (pts4[2][1] - pts4[1][1]) * f)
            line(d, [l0, r0], 6 * k, (236, 232, 210, 255), 0.4)
    if "tie" in extras:
        t0 = _pt(neck, 180 + p["torso"], -14 * k)
        poly(d, [(t0[0] - 7 * k, t0[1]), (t0[0] + 7 * k, t0[1]), (t0[0] + 10 * k, t0[1] + 70 * k),
                 (t0[0], t0[1] + 86 * k), (t0[0] - 10 * k, t0[1] + 70 * k)], PAL["maroon"], 2.6 * k)
    for side in ("l", "r"):
        sh = _pt(neck, 180 + p["torso"], -18 * k)
        if p.get(f"reach_{side}"):            # hand goes to a target: solve the elbow
            el, ha = _ik(sh, p[f"reach_{side}"], 88 * k, 84 * k, bend=(1 if side == "r" else -1) * p.get("elbow_out", 1))
        else:
            el = _pt(sh, p[f"arm_{side}"] + p["torso"], 88 * k)
            ha = _pt(el, p[f"arm_{side}"] + p[f"fore_{side}"] + p["torso"], 84 * k)
        line(d, [sh, el, ha], lw)
        pts[f"hand_{side}"] = ha
        pts[f"elbow_{side}"] = el
        if p.get(f"step_{side}"):             # foot goes to a target: solve the knee
            kn, ft = _ik(hip, p[f"step_{side}"], 105 * k, 105 * k, bend=-1 if side == "r" else 1, knee=True)
        else:
            kn = _pt(hip, p[f"leg_{side}"], 105 * k)
            ft = _pt(kn, p[f"leg_{side}"] + p[f"shin_{side}"], 105 * k)
        line(d, [hip, kn, ft], lw)
        toe = (ft[0] + (14 if side == "r" else -14) * k * (1 if p[f"leg_{side}"] >= 0 else 1), ft[1])
        line(d, [ft, toe], lw)
        pts[f"foot_{side}"] = ft
    if "bun" in extras:                     # hair bun for Aai
        circle(d, (head_c[0] + 34 * k, head_c[1] - 30 * k), 16 * k, PAL["warmgrey"], 3.4 * k)
    circle(d, head_c, 44 * k, PAL["white"], 4.2 * k)
    if "bun" in extras:
        line(d, [(head_c[0] - 40 * k, head_c[1] - 12 * k), (head_c[0] - 10 * k, head_c[1] - 38 * k),
                 (head_c[0] + 30 * k, head_c[1] - 34 * k), (head_c[0] + 42 * k, head_c[1] - 8 * k)], 5 * k,
             (110, 100, 90, 255))
    face = 1 if p["head"] >= 0 else -1
    ex = head_c[0] + 6 * k * face
    if "braid" in extras:                   # dark hair cap and a braid hanging behind
        cx, cy = head_c
        cap = [(cx + 44 * k * math.cos(math.radians(a)), cy - 44 * k * math.sin(math.radians(a))) for a in range(-10, 191, 15)]
        cap += [(cx - 30 * k, cy - 22 * k), (cx, cy - 30 * k), (cx + 30 * k, cy - 22 * k)]
        poly(d, cap, (52, 44, 40), 3 * k)
        bx = cx - face * 40 * k
        for i in range(5):
            circle(d, (bx - face * 4 * k * i, cy + 8 * k + i * 22 * k), 11 * k, (52, 44, 40), 2.4 * k, segs=16)
    if "cap" in extras:
        cx, cy = head_c
        poly(d, [(cx - 44 * k, cy - 14 * k), (cx - 38 * k, cy - 36 * k), (cx, cy - 48 * k), (cx + 38 * k, cy - 36 * k),
                 (cx + 44 * k, cy - 14 * k)], PAL["slate"], 3 * k)
        line(d, [(cx + face * 20 * k, cy - 16 * k), (cx + face * 74 * k, cy - 10 * k)], 6 * k, (60, 70, 90, 255))
    helmet = next((e for e in extras if e.startswith("helmet")), None)
    if helmet:                              # hard hat: dome and brim
        col = {"helmet_orange": (232, 120, 40), "helmet_white": (246, 242, 230)}.get(helmet, PAL["mustard"])
        cx, cy = head_c
        dome = [(cx + 46 * k * math.cos(math.radians(a)), cy - 14 * k - 40 * k * math.sin(math.radians(a))) for a in range(0, 181, 15)]
        poly(d, dome, col, 3.4 * k)
        line(d, [(cx - 58 * k, cy - 14 * k), (cx + 58 * k, cy - 14 * k)], 6 * k)
        line(d, [(cx, cy - 54 * k), (cx, cy - 24 * k)], 3 * k)
    if "glasses" in extras:
        for dx in (-13, 13):
            circle(d, (ex + dx * k, head_c[1] - 6 * k), 10 * k, None, 2.4 * k, segs=18)
        line(d, [(ex - 3 * k, head_c[1] - 7 * k), (ex + 3 * k, head_c[1] - 7 * k)], 2.2 * k)
    if "beard" in extras:                   # a short dark beard along the jaw
        cx, cy = head_c
        jaw = [(cx + 42 * k * math.cos(math.radians(a)), cy + 42 * k * math.sin(math.radians(a))) for a in range(10, 171, 16)]
        poly(d, jaw + [(cx - 26 * k, cy + 22 * k), (cx + 26 * k, cy + 22 * k)][::-1], (60, 50, 44), 2.6 * k)
    if "moustache" in extras:
        line(d, [(ex - 13 * k, head_c[1] + 10 * k), (ex, head_c[1] + 6 * k), (ex + 13 * k, head_c[1] + 10 * k)], 4.4 * k)
    dot(d, (ex - 13 * k, head_c[1] - 6 * k), 3.6 * k)
    dot(d, (ex + 13 * k, head_c[1] - 6 * k), 3.6 * k)
    my = head_c[1] + 16 * k
    if mood == "smile":
        line(d, [(ex - 14 * k, my - 3 * k), (ex - 5 * k, my + 4 * k), (ex + 5 * k, my + 4 * k), (ex + 14 * k, my - 3 * k)], 3 * k)
    elif mood == "tired":
        line(d, [(ex - 12 * k, my + 3 * k), (ex, my), (ex + 12 * k, my + 3 * k)], 3 * k)
    elif mood == "angry":
        line(d, [(ex - 12 * k, my + 4 * k), (ex, my - 1 * k), (ex + 12 * k, my + 4 * k)], 3 * k)
        line(d, [(ex - 22 * k, head_c[1] - 24 * k), (ex - 6 * k, head_c[1] - 16 * k)], 3 * k)
        line(d, [(ex + 22 * k, head_c[1] - 24 * k), (ex + 6 * k, head_c[1] - 16 * k)], 3 * k)
    elif mood == "puzzled":
        line(d, [(ex - 12 * k, my + 2 * k), (ex + 12 * k, my - 3 * k)], 3 * k)
        line(d, [(ex - 20 * k, head_c[1] - 24 * k), (ex - 6 * k, head_c[1] - 21 * k)], 2.6 * k)
    else:
        line(d, [(ex - 11 * k, my), (ex + 11 * k, my)], 3 * k)
    if "saree" in extras:                   # a pallu drape across the body
        poly(d, [(neck[0] - 10 * k, neck[1] + 8 * k), (neck[0] + 30 * k, neck[1] + 4 * k), (hip[0] + 34 * k, hip[1] + 120 * k),
                 (hip[0] - 34 * k, hip[1] + 120 * k), (hip[0] - 22 * k, hip[1] - 10 * k)], PAL["rose"], 3.2 * k)
    if "bag" in extras:                     # field worker's sling bag
        line(d, [(neck[0] - 16 * k, neck[1] + 6 * k), (hip[0] + 30 * k, hip[1] - 16 * k)], 3.4 * k, (90, 70, 50, 255))
        rect(d, hip[0] + 18 * k, hip[1] - 30 * k, 52 * k, 44 * k, PAL["olive"], 3.2 * k)
    return pts


def phone(d, cx, cy, w=46, h=86, angle=0, screen=(150, 190, 214)):
    """A small drawn phone (screen colour only; big screens paste a UI image instead)."""
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    corners = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    rot = [(cx + x * c - y * s, cy + x * s + y * c) for x, y in corners]
    poly(d, rot, (40, 44, 52), 3.2)
    inner = [(cx + x * 0.8 * c - y * 0.84 * s, cy + x * 0.8 * s + y * 0.84 * c) for x, y in corners]
    poly(d, inner, screen, 1.6, outline=False)
