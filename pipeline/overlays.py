#!/usr/bin/env python3
"""Render every on-screen card (title, act, chapter, location, note, app UI,
safety, closing lines, end card, episode card) as transparent 1080x1920 PNG
layers with proper Devanagari shaping (Pillow + libraqm).

Each shot's layers are written to build/overlays/<shot>/NN.png together with
layers.json describing when each layer fades in/out (seconds from shot start).
"""
import json, math, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, features

sys.path.insert(0, str(Path(__file__).parent))
import timeline  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "assets/fonts"
OUT = ROOT / "build/overlays"
W, H = 1080, 1920
assert features.check("raqm"), "Pillow needs libraqm for Devanagari shaping"

GOLD = (232, 182, 90)
GOLD_L = (247, 220, 160)
WHITE = (247, 242, 232)
INK = (10, 18, 30)
STATUS = {"ok": (63, 190, 160), "wait": (240, 164, 60), "bad": (226, 87, 79), "todo": (130, 140, 160),
          "info": (111, 168, 255), "pause": (240, 164, 60)}


def font(name, size):
    files = {"serif": "TiroDevanagariMarathi-Regular.ttf", "serif_i": "TiroDevanagariMarathi-Italic.ttf",
             "light": "Mukta-Light.ttf", "reg": "Mukta-Regular.ttf", "med": "Mukta-Medium.ttf",
             "semi": "Mukta-SemiBold.ttf", "bold": "Mukta-Bold.ttf", "xbold": "Mukta-ExtraBold.ttf"}
    return ImageFont.truetype(str(FONTS / files[name]), size, layout_engine=ImageFont.Layout.RAQM)


def layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def tsize(d, text, f, **kw):
    b = d.textbbox((0, 0), text, font=f, **kw)
    return b[2] - b[0], b[3] - b[1], b


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tsize(d, t, f)[0] <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def text_center(im, y, text, f, fill, shadow=True, glow=None, spacing=0):
    d = ImageDraw.Draw(im)
    w, h, b = tsize(d, text, f)
    x = (W - w) // 2 - b[0]
    if glow:
        g = layer(); ImageDraw.Draw(g).text((x, y), text, font=f, fill=glow)
        g = g.filter(ImageFilter.GaussianBlur(18)); im.alpha_composite(g)
    if shadow:
        s = layer(); ImageDraw.Draw(s).text((x + 3, y + 4), text, font=f, fill=(0, 0, 0, 170))
        s = s.filter(ImageFilter.GaussianBlur(6)); im.alpha_composite(s)
    ImageDraw.Draw(im).text((x, y), text, font=f, fill=fill)
    return h


def gold_text(im, xy, text, f, glow=True):
    """Text filled with a vertical gold gradient."""
    d = ImageDraw.Draw(im)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).text(xy, text, font=f, fill=255)
    bbox = mask.getbbox()
    if not bbox:
        return
    grad = Image.new("RGBA", (W, H))
    gd = ImageDraw.Draw(grad)
    y0, y1 = bbox[1], bbox[3]
    for y in range(y0, y1 + 1):
        k = (y - y0) / max(1, y1 - y0)
        c = tuple(int(GOLD_L[i] * (1 - k) + GOLD[i] * k * 0.92) for i in range(3))
        gd.line([(bbox[0], y), (bbox[2], y)], fill=c + (255,))
    if glow:
        g = Image.new("RGBA", (W, H), GOLD + (0,)); g.putalpha(mask.filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * 0.55)))
        im.alpha_composite(g)
    s = Image.new("RGBA", (W, H), (0, 0, 0, 0)); s.putalpha(mask.filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.6)))
    im.alpha_composite(s, (3, 5))
    grad.putalpha(mask)
    im.alpha_composite(grad)


def scrim(im, y0, y1, a0=0, a1=170, top_dark=False):
    """Vertical dark gradient band for legibility."""
    s = layer(); d = ImageDraw.Draw(s)
    for y in range(y0, y1):
        k = (y - y0) / max(1, y1 - y0)
        a = int(a0 + (a1 - a0) * (1 - k if top_dark else k))
        d.line([(0, y), (W, y)], fill=(0, 0, 0, a))
    im.alpha_composite(s)


def rounded(im, box, r, fill, outline=None, width=2, shadow=True):
    if shadow:
        s = layer(); ImageDraw.Draw(s).rounded_rectangle((box[0], box[1] + 18, box[2], box[3] + 18), r, fill=(0, 0, 0, 150))
        im.alpha_composite(s.filter(ImageFilter.GaussianBlur(28)))
    ImageDraw.Draw(im).rounded_rectangle(box, r, fill=fill, outline=outline, width=width)


def icon(d, cx, cy, kind, r=26):
    c = STATUS[kind]
    if kind == "todo":
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=c + (255,), width=4); return
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c + (255,))
    w = 6
    if kind == "ok":
        d.line([(cx - 12, cy + 1), (cx - 3, cy + 10), (cx + 13, cy - 9)], fill=INK + (255,), width=w, joint="curve")
    elif kind == "bad":
        d.line([(cx - 10, cy - 10), (cx + 10, cy + 10)], fill=INK + (255,), width=w)
        d.line([(cx - 10, cy + 10), (cx + 10, cy - 10)], fill=INK + (255,), width=w)
    elif kind == "wait":
        d.arc((cx - 13, cy - 13, cx + 13, cy + 13), 200, 520, fill=INK + (255,), width=5)
        d.line([(cx, cy - 7), (cx, cy + 1), (cx + 6, cy + 5)], fill=INK + (255,), width=4)
    elif kind == "pause":
        d.rectangle((cx - 9, cy - 11, cx - 3, cy + 11), fill=INK + (255,)); d.rectangle((cx + 3, cy - 11, cx + 9, cy + 11), fill=INK + (255,))
    elif kind == "info":
        d.ellipse((cx - 3, cy - 14, cx + 3, cy - 8), fill=INK + (255,)); d.rectangle((cx - 3, cy - 4, cx + 3, cy + 13), fill=INK + (255,))


# ---------------------------------------------------------------- card types
def card_title(c, s):
    a = layer(); scrim(a, 0, H, 60, 60)
    d = ImageDraw.Draw(a)
    k = font("med", 30)
    text_center(a, 640, c["kicker"], k, GOLD + (235,), shadow=True)
    t = font("serif", 136)
    w, h, b = tsize(d, c["title"], t)
    gold_text(a, ((W - w) // 2 - b[0], 760), c["title"], t)
    d.line([(W // 2 - 140, 1000), (W // 2 + 140, 1000)], fill=GOLD + (200,), width=2)
    tag = layer()
    lines = wrap(d, c["tag"], font("light", 48), 860)
    y = 1040
    for ln in lines:
        y += text_center(tag, y, ln, font("light", 48), WHITE + (240,)) + 22
    return [(a, 0.5, None), (tag, 2.0, None)]


def card_question(c, s):
    a = layer(); scrim(a, 0, H, 90, 90)
    d = ImageDraw.Draw(a)
    f = font("serif", 66)
    lines = wrap(d, c["text"], f, 860)
    total = len(lines) * 104
    y = (H - total) // 2 - 120
    q = font("serif", 200)
    gold_text(a, (110, y - 190), "“", q, glow=False)
    for ln in lines:
        text_center(a, y, ln, f, WHITE + (250,)); y += 104
    return [(a, 0.4, None)]


def card_act(c, s):
    a = layer(); scrim(a, 0, H, 70, 70)
    d = ImageDraw.Draw(a)
    y0 = 760 if not c.get("corner") else 300
    text_center(a, y0, c["num"], font("med", 42), GOLD + (255,))
    d.line([(W // 2 - 90, y0 + 78), (W // 2 + 90, y0 + 78)], fill=GOLD + (220,), width=2)
    f = font("serif", 84)
    y = y0 + 110
    for ln in wrap(d, c["text"], f, 900):
        text_center(a, y, ln, f, WHITE + (255,), glow=(0, 0, 0, 180)); y += 120
    return [(a, 0.3, None)]


def card_chapter(c, s):
    """Lower-third chapter card (faces in these stills sit high in the frame)."""
    a = layer(); scrim(a, 760, 1300, 0, 200)
    sc = layer(); ImageDraw.Draw(sc).rectangle((0, 1300, W, H), fill=(0, 0, 0, 200)); a.alpha_composite(sc)
    d = ImageDraw.Draw(a)
    x = 92
    gold_text(a, (x - 4, 868), c["num"], font("serif", 118), glow=True)
    d.line([(x, 1030), (x + 110, 1030)], fill=GOLD + (255,), width=4)
    nm = font("bold", 74)
    s1 = layer(); ImageDraw.Draw(s1).text((x + 3, 1048), c["name"], font=nm, fill=(0, 0, 0, 160))
    a.alpha_composite(s1.filter(ImageFilter.GaussianBlur(6)))
    d.text((x, 1044), c["name"], font=nm, fill=WHITE + (255,))
    d.text((x, 1146), c["role"], font=font("med", 42), fill=GOLD_L + (255,))
    return [(a, 0.35, 4.4)]


def card_location(c, s):
    a = layer(); scrim(a, 0, 420, 0, 120, top_dark=True)
    d = ImageDraw.Draw(a)
    d.rectangle((88, 236, 94, 290), fill=GOLD + (255,))
    s1 = layer(); ImageDraw.Draw(s1).text((114, 232), c["text"], font=font("med", 40), fill=(0, 0, 0, 170))
    a.alpha_composite(s1.filter(ImageFilter.GaussianBlur(5)))
    d.text((112, 230), c["text"], font=font("med", 40), fill=WHITE + (255,))
    return [(a, 0.5, 4.0)]


def card_note(c, s):
    a = layer()
    note = Image.new("RGBA", (700, 300), (0, 0, 0, 0))
    nd = ImageDraw.Draw(note)
    nd.rounded_rectangle((10, 10, 690, 290), 18, fill=(244, 236, 214, 250))
    for y in (206, 262):
        nd.line([(40, y), (660, y)], fill=(150, 170, 200, 90), width=2)
    nd.line([(78, 24), (78, 276)], fill=(214, 120, 120, 110), width=2)
    nd.text((104, 72), c["text"], font=font("serif_i", 76), fill=(28, 44, 92, 255))
    note = note.rotate(-4, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", note.size, (0, 0, 0, 0)); sh.putalpha(note.getchannel("A").point(lambda v: int(v * 0.6)))
    x, y = (W - note.width) // 2, 640
    a.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)), (x + 10, y + 30))
    a.alpha_composite(note, (x, y))
    return [(a, 0.6, None)]


def card_ui(c, s):
    layers = []
    rows = c["rows"]
    top = 420
    hh = 220
    rh = int(min(110, (1235 - 40 - top - hh) / len(rows)))  # keep clear of the subtitle zone
    bot = top + hh + rh * len(rows) + 40
    base = layer()
    rounded(base, (70, top, W - 70, bot), 44, fill=(12, 21, 36, 228), outline=(255, 255, 255, 40), width=2)
    d = ImageDraw.Draw(base)
    # app badge
    d.rounded_rectangle((120, top + 52, 236, top + 102), 14, fill=GOLD + (255,))
    bf = font("bold", 30)
    bw, bh, bb = tsize(d, "AIEC", bf)
    d.text((178 - bw // 2 - bb[0], top + 77 - bh // 2 - bb[1]), "AIEC", font=bf, fill=INK + (255,))
    d.text((256, top + 44), c["title"], font=font("semi", 52), fill=WHITE + (255,))
    d.text((122, top + 128), c.get("sub", ""), font=font("reg", 36), fill=(170, 180, 198, 255))
    d.line([(120, top + hh - 18), (W - 120, top + hh - 18)], fill=(255, 255, 255, 36), width=2)
    layers.append((base, 0.3, None))
    for i, (txt, st) in enumerate(rows):
        r = layer(); rd = ImageDraw.Draw(r)
        y = top + hh + i * rh
        icon(rd, 152, y + rh // 2 - 8, st)
        f = font("med", 42)
        while tsize(rd, txt, f)[0] > W - 340 and f.size > 30:
            f = font("med", f.size - 2)
        rd.text((204, y + rh // 2 - 38), txt, font=f, fill=WHITE + (255,) if st != "todo" else (160, 168, 186, 255))
        layers.append((r, 0.9 + 0.42 * i, None))
    return layers


def card_safety(c, s):
    a = layer(); scrim(a, 0, H, 80, 80)
    top, bot = 520, 1240
    rounded(a, (70, top, W - 70, bot), 40, fill=(30, 14, 10, 236), outline=(240, 164, 60, 255), width=4)
    d = ImageDraw.Draw(a)
    cx, cy = W // 2, top + 110
    d.polygon([(cx, cy - 62), (cx - 70, cy + 54), (cx + 70, cy + 54)], fill=(240, 164, 60, 255))
    d.rectangle((cx - 6, cy - 22, cx + 6, cy + 22), fill=INK + (255,)); d.ellipse((cx - 7, cy + 30, cx + 7, cy + 44), fill=INK + (255,))
    text_center(a, top + 190, c["title"], font("bold", 56), (255, 214, 150, 255))
    f = font("semi", 46); y = top + 300
    for ln in wrap(d, c["text"], f, 820):
        text_center(a, y, ln, f, WHITE + (255,), shadow=False); y += 74
    f2 = font("reg", 36); y += 24
    for ln in wrap(d, c["foot"], f2, 820):
        text_center(a, y, ln, f2, (220, 200, 180, 255), shadow=False); y += 56
    return [(a, 0.4, None)]


def card_closing(c, s):
    out = []
    sc = layer(); scrim(sc, 380, 760, 0, 150); scrim(sc, 760, 1260, 150, 0)
    out.append((sc, 0.1, None))
    starts = [ln["start"] - s["start"] for ln in s["lines"]]
    f = font("serif", 68)
    y = 640
    for i, txt in enumerate(c["lines"]):
        a = layer()
        d = ImageDraw.Draw(a)
        for ln in wrap(d, txt, f, 900):
            text_center(a, y, ln, f, WHITE + (255,), glow=(0, 0, 0, 200)); y += 108
        y += 40
        out.append((a, max(0.2, starts[i] if i < len(starts) else 0.5 + i), None))
    return out


def card_word(c, s):
    a = layer(); scrim(a, 820, 1500, 0, 210); scrim(a, 1500, H, 210, 230)
    f = font("serif", 200)
    d = ImageDraw.Draw(a)
    w, h, b = tsize(d, c["text"], f)
    gold_text(a, ((W - w) // 2 - b[0], 1080), c["text"], f)
    return [(a, 0.25, None)]


def card_end(c, s):
    a = layer()
    d = ImageDraw.Draw(a)
    text_center(a, 600, c["brand"], font("semi", 46), WHITE + (255,), shadow=False)
    d.line([(W // 2 - 160, 690), (W // 2 + 160, 690)], fill=GOLD + (220,), width=2)
    pf = font("bold", 72)
    w, h, b = tsize(d, c["product"], pf)
    gold_text(a, ((W - w) // 2 - b[0], 730), c["product"], pf, glow=True)
    text_center(a, 880, c["title"], font("serif", 64), WHITE + (235,), shadow=False)
    n = layer(); nd = ImageDraw.Draw(n)
    y = 1290
    for ln in wrap(nd, c["note"], font("reg", 32), 860):
        text_center(n, y, ln, font("reg", 32), (180, 186, 200, 255), shadow=False); y += 50
    return [(a, 0.6, None), (n, 2.2, None)]


def card_part(part, total_parts):
    a = layer(); scrim(a, 0, H, 120, 120)
    d = ImageDraw.Draw(a)
    digits = str.maketrans("0123456789", "०१२३४५६७८९")
    text_center(a, 700, "एका लिफ्टची गोष्ट", font("serif", 72), WHITE + (240,))
    d.line([(W // 2 - 120, 810), (W // 2 + 120, 810)], fill=GOLD + (220,), width=2)
    lbl = f"भाग {str(part['n']).translate(digits)} / {str(total_parts).translate(digits)}"
    f = font("bold", 96)
    w, h, b = tsize(d, lbl, f)
    gold_text(a, ((W - w) // 2 - b[0], 850), lbl, f)
    text_center(a, 1010, part["name"], font("med", 54), WHITE + (255,))
    return a


RENDER = {"title": card_title, "question": card_question, "act": card_act, "chapter": card_chapter,
          "location": card_location, "note": card_note, "ui": card_ui, "safety": card_safety,
          "closing": card_closing, "word": card_word, "end": card_end}


def main():
    tl = timeline.build()
    OUT.mkdir(parents=True, exist_ok=True)
    n = 0
    for s in tl["shots"]:
        c = s.get("card")
        if not c:
            continue
        d = OUT / s["id"]; d.mkdir(parents=True, exist_ok=True)
        meta = []
        for i, (im, tin, tout) in enumerate(RENDER[c["type"]](c, s)):
            p = d / f"{i:02d}.png"
            im.save(p, optimize=False, compress_level=1)
            meta.append({"png": str(p), "in": tin, "out": tout})
            n += 1
        json.dump(meta, open(d / "layers.json", "w"), indent=1)
    pd = OUT / "parts"; pd.mkdir(exist_ok=True)
    for p in tl["parts"]:
        card_part(p, len(tl["parts"])).save(pd / f"part_{p['n']}.png")
    print("overlay layers:", n, "+", len(tl["parts"]), "part cards")


if __name__ == "__main__":
    main()
