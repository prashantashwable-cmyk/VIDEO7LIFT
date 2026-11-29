#!/usr/bin/env python3
"""Render the picture: per-shot camera motion over the stills, colour grade,
rain / light-leak / grain / vignette, overlay cards and transitions.

Frames are rendered in parallel chunks and encoded to near-lossless H.264
intermediates (build/video/chunk_N.mp4), then concatenated into
build/video/picture.mp4 (no audio, no subtitles).

Usage: render.py [--from SEC] [--to SEC] [--out PATH] [--workers N]
"""
import argparse, json, math, os, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path
import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import timeline  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
W, H, FPS = 1080, 1920, 30
SW, SH = 1152, 2048
cv2.setNumThreads(1)

GRADES = {  # gain/gamma/lift per channel (RGB), saturation, contrast, warmth tint
    "dawn":      dict(gain=(1.06, 1.00, 0.90), gamma=(0.96, 0.99, 1.05), lift=(0.02, 0.012, 0.0), sat=1.06, con=1.06),
    "day":       dict(gain=(1.03, 1.00, 0.97), gamma=(1.00, 1.00, 1.01), lift=(0.0, 0.004, 0.01), sat=1.03, con=1.05),
    "dusk":      dict(gain=(1.06, 0.97, 0.95), gamma=(0.98, 1.0, 1.02), lift=(0.012, 0.0, 0.025), sat=1.04, con=1.08),
    "night":     dict(gain=(0.88, 0.94, 1.04), gamma=(1.08, 1.04, 1.0), lift=(0.0, 0.01, 0.03), sat=0.92, con=1.10),
    "rain":      dict(gain=(0.84, 0.95, 1.06), gamma=(1.10, 1.04, 0.98), lift=(0.0, 0.015, 0.035), sat=0.78, con=1.12),
    "rain_soft": dict(gain=(0.94, 0.98, 1.04), gamma=(1.04, 1.02, 0.99), lift=(0.0, 0.01, 0.02), sat=0.88, con=1.07),
    "office":    dict(gain=(0.98, 1.0, 1.03), gamma=(1.0, 1.0, 1.0), lift=(0.0, 0.008, 0.016), sat=0.98, con=1.06),
    "fresh":     dict(gain=(1.0, 1.03, 1.0), gamma=(0.99, 0.98, 1.0), lift=(0.006, 0.01, 0.006), sat=1.05, con=1.04),
    "golden":    dict(gain=(1.10, 1.01, 0.86), gamma=(0.94, 0.98, 1.06), lift=(0.025, 0.012, 0.0), sat=1.08, con=1.05),
    "work":      dict(gain=(1.07, 1.0, 0.90), gamma=(0.97, 1.0, 1.04), lift=(0.012, 0.008, 0.0), sat=1.02, con=1.08),
}


def grade(img, name):
    g = GRADES.get(name, GRADES["day"])
    x = np.arange(256, dtype=np.float32) / 255
    luts = []
    for c in range(3):
        y = g["lift"][c] + (1 - g["lift"][c]) * np.power(x, g["gamma"][c]) * g["gain"][c]
        y = 0.5 + (y - 0.5) * g["con"]
        luts.append(np.clip(y * 255, 0, 255).astype(np.uint8))
    rgb = np.stack([cv2.LUT(img[..., c], luts[c]) for c in range(3)], -1)
    f = rgb.astype(np.float32)
    lum = (f @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
    f = lum + (f - lum) * g["sat"]
    # soft highlight roll-off (filmic shoulder)
    f = np.where(f > 210, 210 + (f - 210) * 0.6, f)
    return np.clip(f, 0, 255).astype(np.uint8)


PALETTE = {  # designed-background colours per sequence (top, bottom, light)
    "cold": ((22, 30, 48), (196, 128, 70), (255, 200, 140)), "title": ((6, 8, 14), (40, 34, 30), (255, 210, 150)),
    "act1": ((18, 26, 40), (120, 96, 70), (255, 214, 160)), "ten": ((14, 22, 36), (70, 80, 96), (230, 210, 170)),
    "act2": ((6, 12, 22), (30, 52, 70), (150, 200, 230)), "act3": ((20, 18, 22), (150, 104, 60), (255, 200, 130)),
    "epi": ((24, 30, 40), (210, 160, 96), (255, 226, 170)), "end": ((6, 8, 14), (20, 22, 30), (200, 180, 140)),
}


def designed(key, seq):
    """Cinematic stand-in when no still exists: graded gradient, bokeh and light shafts."""
    rng = np.random.default_rng(abs(hash(key)) % 2 ** 32)
    top, bot, light = [np.array(c, np.float32) for c in PALETTE.get(seq, PALETTE["ten"])]
    t = np.linspace(0, 1, SH, dtype=np.float32)[:, None, None] ** 1.3
    img = (top * (1 - t) + bot * t) * np.ones((1, SW, 1), np.float32)
    bok = np.zeros((SH // 4, SW // 4), np.float32)
    for _ in range(38):
        x, y = rng.uniform(0, SW // 4), rng.uniform(SH // 8, SH // 4)
        cv2.circle(bok, (int(x), int(y)), int(rng.uniform(4, 22)), float(rng.uniform(0.15, 0.6)), -1, cv2.LINE_AA)
    bok = cv2.resize(cv2.GaussianBlur(bok, (0, 0), 2.5), (SW, SH))[..., None]
    img = img + bok * light * 0.55
    rays = np.zeros((SH // 4, SW // 4), np.float32)
    for k in range(5):
        x0 = rng.uniform(0, SW // 4)
        pts = np.array([[x0, 0], [x0 + 18, 0], [x0 + 80 + k * 10, SH // 4], [x0 + 40, SH // 4]], np.int32)
        cv2.fillPoly(rays, [pts], 0.08)
    rays = cv2.resize(cv2.GaussianBlur(rays, (0, 0), 12), (SW, SH))[..., None]
    img = img + rays * light
    return np.clip(img, 0, 255).astype(np.uint8)


def placeholder(key, seq):
    return designed(key, seq)


try:
    PLAN = json.load(open(ROOT / "script/stills_plan.json"))["fallback"]
except FileNotFoundError:
    PLAN = {}


def resolve_still(key, crop):
    """Return (path, crop) for a still, following the fallback plan if it is missing."""
    seen = set()
    while key and key not in seen:
        seen.add(key)
        p = ROOT / "assets/frames" / f"{key}.jpg"
        if p.exists():
            return p, crop
        nxt = PLAN.get(key)
        if not nxt:
            return None, crop
        key, fcrop = nxt
        crop = crop or fcrop
    return None, crop


try:
    ANCHOR = json.load(open(ROOT / "script/stills_plan.json")).get("anchor", {})
except FileNotFoundError:
    ANCHOR = {}


def load_still(key, crop, seq, mv="static"):
    """Load a still as RGB at width SW. Normally cropped to 9:16 around the
    still's vertical anchor; tilt shots keep extra height for real camera travel."""
    p, crop = resolve_still(key, crop)
    if p is None:
        return designed(key, seq)
    real = p.stem
    img = cv2.cvtColor(cv2.imread(str(p)), cv2.COLOR_BGR2RGB)
    h, w = img.shape[:2]
    if w / h > SW / SH:                       # too wide: centre-crop width
        nw = int(h * SW / SH); x0 = (w - nw) // 2; img = img[:, x0:x0 + nw]
    elif w / h < SW / SH:                     # too tall: crop height around the anchor
        nh = int(w * SH / SW)
        if mv.startswith("tilt") and not crop:
            nh = min(h, int(nh * 1.45))       # keep extra height for the tilt
        cyf = ANCHOR.get(real, 0.42)
        y0 = int(min(max(0, cyf * h - nh / 2), h - nh))
        img = img[y0:y0 + nh]
    if crop:
        h, w = img.shape[:2]
        cx, cy, cw = crop
        ww = int(cw * w); hh = int(ww * SH / SW)
        hh = min(hh, h); ww = int(hh * SW / SH)
        x0 = min(max(0, int(cx * w)), w - ww); y0 = min(max(0, int(cy * h)), h - hh)
        img = img[y0:y0 + hh, x0:x0 + ww]
        img = cv2.resize(img, (SW, SH), interpolation=cv2.INTER_LANCZOS4)
        blur = cv2.GaussianBlur(img, (0, 0), 1.2)
        img = cv2.addWeighted(img, 1.3, blur, -0.3, 0)  # mild unsharp after upscale
    elif img.shape[1] != SW:
        nh = round(img.shape[0] * SW / img.shape[1])
        img = cv2.resize(img, (SW, nh), interpolation=cv2.INTER_AREA if img.shape[1] > SW else cv2.INTER_LANCZOS4)
    return img


MOTIONS = {  # (zoom0, zoom1, fx0, fx1, fy0, fy1, handheld)
    "push_in": (1.00, 1.11, 0, 0, 0, -0.18, 0), "push_slow": (1.03, 1.08, 0, 0, 0, 0, 0),
    "pull_out": (1.14, 1.00, 0, 0, -0.2, 0, 0), "tilt_up": (1.14, 1.14, 0, 0, 0.92, -0.92, 0),
    "tilt_up_long": (1.30, 1.04, 0, 0, 1.0, -0.6, 0), "tilt_down": (1.16, 1.16, 0, 0, -0.95, 0.95, 0),
    "drift_left": (1.12, 1.12, 0.85, -0.85, 0, 0, 0), "drift_right": (1.12, 1.12, -0.85, 0.85, 0, 0, 0),
    "static": (1.03, 1.055, 0, 0, 0, 0, 0), "shake_push": (1.04, 1.12, 0, 0, 0, -0.1, 1),
}


def ease(p):
    p = min(max(p, 0.0), 1.0)
    return 0.55 * p + 0.45 * (0.5 - 0.5 * math.cos(math.pi * p))


def warp(src, mv, p, t):
    z0, z1, fx0, fx1, fy0, fy1, hh = MOTIONS.get(mv, MOTIONS["static"])
    sh_, sw_ = src.shape[:2]
    if mv.startswith("tilt") and sh_ > sw_ * SH / SW * 1.08:   # tall source: travel, not zoom
        z0, z1 = 1.02, 1.04 if mv != "tilt_up_long" else 1.0
    e = ease(p)
    z = z0 + (z1 - z0) * e
    s = (W / sw_) * z
    mdx, mdy = max(0.0, (sw_ - W / s) / 2), max(0.0, (sh_ - H / s) / 2)
    cx = sw_ / 2 + (fx0 + (fx1 - fx0) * e) * mdx
    cy = sh_ / 2 + (fy0 + (fy1 - fy0) * e) * mdy
    ang, ox, oy = 0.0, 0.0, 0.0
    if hh:
        ox = 5.0 * (math.sin(2 * math.pi * .37 * t + 1.3) + .6 * math.sin(2 * math.pi * .91 * t + .4) + .25 * math.sin(2 * math.pi * 2.3 * t))
        oy = 5.0 * (math.sin(2 * math.pi * .29 * t + 2.1) + .6 * math.sin(2 * math.pi * .83 * t + 1.7) + .25 * math.sin(2 * math.pi * 1.9 * t))
        ang = 0.12 * math.sin(2 * math.pi * .21 * t)
    a = math.radians(ang)
    ca, sa = math.cos(a) * s, math.sin(a) * s
    M = np.array([[ca, -sa, W / 2 + ox - (ca * cx - sa * cy)],
                  [sa, ca, H / 2 + oy - (sa * cx + ca * cy)]], np.float32)
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


@lru_cache(maxsize=1)
def fx_assets():
    rng = np.random.default_rng(3)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.47) / (H * 0.60)) ** 2)
    vig = np.clip(1.0 - 0.42 * np.clip(r - 0.55, 0, None) ** 1.4, 0.45, 1.0)[..., None].astype(np.float32)
    grains = []
    for _ in range(8):
        g = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
        g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR) * 5.0
        grains.append(g[..., None])
    rain = []
    base = np.zeros((H, W), np.float32)
    drops = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(40, 110), rng.uniform(0.25, 0.8)) for _ in range(650)]
    for k in range(12):
        fr = base.copy()
        for (x, y, L, a) in drops:
            yk = (y + k * L * 0.9) % (H + 200) - 100
            x2 = x - L * 0.18
            cv2.line(fr, (int(x), int(yk)), (int(x2), int(yk + L)), a, 1, cv2.LINE_AA)
        rain.append(cv2.GaussianBlur(fr, (0, 0), 0.8)[..., None] * 70)
    return vig, grains, rain


@lru_cache(maxsize=10)
def shot_assets(sid):
    s = SHOTS[sid]
    if s.get("img"):
        src = grade(load_still(s["img"], s.get("crop"), s["seq"], s.get("mv", "static")), s.get("grade", "day"))
        if s.get("bg") == "blur":
            src = (cv2.GaussianBlur(src, (0, 0), 26).astype(np.float32) * 0.55).astype(np.uint8)
    else:
        src = np.zeros((SH, SW, 3), np.uint8)
        t = np.linspace(0, 1, SH, dtype=np.float32)[:, None, None]
        src[:] = (np.array([8, 14, 24], np.float32) * (1 - t) + np.array([20, 24, 34], np.float32) * t).astype(np.uint8)
    layers = []
    meta = ROOT / "build/overlays" / sid / "layers.json"
    if meta.exists():
        for m in json.load(open(meta)):
            im = cv2.imread(m["png"], cv2.IMREAD_UNCHANGED)
            im = cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA)
            ys, xs = np.nonzero(im[..., 3] > 2)
            if len(ys) == 0:
                continue
            y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            a = im[y0:y1, x0:x1, 3:4].astype(np.float32) / 255
            rgbp = im[y0:y1, x0:x1, :3].astype(np.float32) * a
            layers.append({"a": a, "rgb": rgbp, "box": (y0, y1, x0, x1), "in": m["in"], "out": m["out"]})
    return src, layers


def render_shot(sid, t):
    s = SHOTS[sid]
    src, layers = shot_assets(sid)
    vs, ve = s["vis_start"], s["vis_end"]
    p = (t - vs) / max(1e-3, ve - vs)
    f = warp(src, s.get("mv", "static"), p, t).astype(np.float32)
    vig, grains, rain = fx_assets()
    if s.get("rain"):
        f += rain[int(t * FPS) % len(rain)] * np.array([0.85, 0.92, 1.0], np.float32)
    if s.get("leak"):
        lt = t - s["start"]
        cx = W * (0.75 + 0.2 * math.sin(lt * 0.5)); cy = H * (0.25 + 0.1 * math.cos(lt * 0.37))
        small = np.zeros((H // 8, W // 8), np.float32)
        cv2.circle(small, (int(cx / 8), int(cy / 8)), int(W / 8 * 0.55), 1.0, -1)
        small = cv2.GaussianBlur(small, (0, 0), 18)
        k = 0.5 + 0.5 * math.sin(lt * 0.8)
        leak = cv2.resize(small, (W, H))[..., None] * np.array([255, 150, 60], np.float32) * (0.18 + 0.12 * k)
        f = 255 - (255 - f) * (1 - leak / 255)  # screen blend
    lt = t - s["start"]
    for L in layers:
        if lt < L["in"]:
            continue
        a_in = min(1.0, (lt - L["in"]) / 0.55)
        a_out = 1.0
        if L["out"] is not None and lt > L["out"]:
            a_out = max(0.0, 1 - (lt - L["out"]) / 0.45)
        tail = s["end"] - t
        if s["next_tr"] != "cut" and tail < 0.35:
            a_out = min(a_out, max(0.0, tail / 0.35))
        k = (0.5 - 0.5 * math.cos(math.pi * a_in)) * a_out
        if k <= 0:
            continue
        y0, y1, x0, x1 = L["box"]
        dy = int(round((1 - (0.5 - 0.5 * math.cos(math.pi * a_in))) * 22))
        y0d, y1d = y0 + dy, min(H, y1 + dy)
        hgt = y1d - y0d
        reg = f[y0d:y1d, x0:x1]
        reg *= (1 - L["a"][:hgt] * k)
        reg += L["rgb"][:hgt] * k
    return f


def frame_at(t):
    # active shots (with transition overlap)
    cur = None
    for i, s in enumerate(ORDER):
        if s["start"] <= t < s["end"] or (i == len(ORDER) - 1 and t >= s["start"]):
            cur = i; break
    s = ORDER[cur]
    out = render_shot(s["id"], t)
    fade = 1.0
    # incoming transition at the start of this shot
    if s["tr"] == "dissolve" and cur > 0 and t < s["start"] + timeline.DISSOLVE / 2:
        w = 0.5 + (t - s["start"]) / timeline.DISSOLVE
        out = out * w + render_shot(ORDER[cur - 1]["id"], t) * (1 - w)
    nxt = ORDER[cur + 1] if cur + 1 < len(ORDER) else None
    if nxt and nxt["tr"] == "dissolve" and t > s["end"] - timeline.DISSOLVE / 2:
        w = 0.5 - (s["end"] - t) / timeline.DISSOLVE
        out = out * (1 - w) + render_shot(nxt["id"], t) * w
    if s["tr"] in ("dip", "fade") and t < s["start"] + timeline.DIP / 2:
        fade = min(fade, (t - s["start"]) / (timeline.DIP / 2))
    if nxt and nxt["tr"] in ("dip",) and t > s["end"] - timeline.DIP / 2:
        fade = min(fade, (s["end"] - t) / (timeline.DIP / 2))
    if cur == len(ORDER) - 1 and t > s["end"] - 1.5:
        fade = min(fade, max(0.0, (s["end"] - t) / 1.5))
    vig, grains, rain = fx_assets()
    out = out * vig
    out += grains[int(t * FPS) % len(grains)]
    if fade < 1:
        out *= max(0.0, fade)
    return np.clip(out, 0, 255).astype(np.uint8)


def worker(args):
    f0, f1, path = args
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-g", "60",
           "-threads", "2", str(path)]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        pr.stdin.write(frame_at(fi / FPS).tobytes())
    pr.stdin.close(); pr.wait()
    return path


def setup():
    global SHOTS, ORDER
    tl = timeline.build()
    ORDER = tl["shots"]
    for i, s in enumerate(ORDER):
        nxt = ORDER[i + 1] if i + 1 < len(ORDER) else None
        s["next_tr"] = nxt["tr"] if nxt else "cut"
        s["vis_start"] = s["start"] - (timeline.DISSOLVE / 2 if s["tr"] == "dissolve" else 0)
        s["vis_end"] = s["end"] + (timeline.DISSOLVE / 2 if s["next_tr"] == "dissolve" else 0)
    SHOTS = {s["id"]: s for s in ORDER}
    return tl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="t0", type=float, default=0)
    ap.add_argument("--to", dest="t1", type=float, default=None)
    ap.add_argument("--out", default=str(ROOT / "build/video/picture.mp4"))
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    tl = setup()
    t1 = a.t1 if a.t1 is not None else tl["total"]
    f0, f1 = int(round(a.t0 * FPS)), int(round(t1 * FPS))
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    n = a.workers
    step = math.ceil((f1 - f0) / n)
    jobs = [(f0 + k * step, min(f1, f0 + (k + 1) * step), out.parent / f"{out.stem}_chunk{k}.mp4") for k in range(n)]
    jobs = [j for j in jobs if j[1] > j[0]]
    with Pool(len(jobs)) as pool:
        parts = pool.map(worker, jobs)
    lst = out.parent / f"{out.stem}_list.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)], check=True)
    for p in parts:
        p.unlink()
    lst.unlink()
    print("picture:", out, f"{(f1 - f0) / FPS:.1f}s")


SHOTS, ORDER = {}, []
if __name__ == "__main__":
    main()
else:
    setup()
