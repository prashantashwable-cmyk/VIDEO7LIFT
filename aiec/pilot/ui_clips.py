# -*- coding: utf-8 -*-
"""Frames for a sequence's 2D shots (no 3D render): UI screen sequences, hard-cut
montages, the pilot's rewind transition and finale background.

    python3 aiec/pilot/ui_clips.py                  -> aiec/build/pilot/frames/<SHOT>/f_####.jpg (1080x1920)
    AIEC_SEQ=ch00 python3 aiec/pilot/ui_clips.py    -> aiec/build/ch00/frames/...
Needs node aiec/pilot/ui/capture.js first. Pillow + numpy (system Python).

UI shots: each state from pilot_script "states" [(state, t)], 0.3 s crossfades, a slow
push-in over the whole shot.  A01 rewind: the "before" shots run backwards fast with an
RGB-split, then the title card.  A16: the opening city aerial slowed down (the film ends
where it began); post blurs and darkens it under the end card.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import seq  # noqa: E402
B = seq.B
W, H, FPS, XF = 1080, 1920, 24, 0.3


def load(path):
    im = Image.open(path).convert("RGB")
    return im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS)


def push(im, z, ay=0.5):
    """Zoom by factor z >= 1 anchored at height fraction ay (0.5 = centre, small = keep the top)."""
    if z <= 1.0001:
        return im
    w, h = W / z, H / z
    y0 = (H - h) * ay
    return im.resize((W, H), Image.BICUBIC, box=((W - w) / 2, y0, (W + w) / 2, y0 + h))


def write(out, k, im):
    im.save(os.path.join(out, f"f_{k + 1:04d}.jpg"), quality=93)


def ui_shot(s, out):
    n = s["frames"]
    states = s["states"]
    imgs = {st: np.asarray(load(os.path.join(B, "ui", st + ".png")), np.float32) for st, _ in states}
    for k in range(n):
        t = k / FPS
        cur = max(i for i, (_, t0) in enumerate(states) if t0 <= t + 1e-6)
        a = imgs[states[cur][0]]
        if cur > 0 and t - states[cur][1] < XF:  # crossfade from the previous state
            f = (t - states[cur][1]) / XF
            f = f * f * (3 - 2 * f)
            a = imgs[states[cur - 1][0]] * (1 - f) + a * f
        u = k / max(1, n - 1)
        z = 1.0 + 0.04 * (u * u * (3 - 2 * u))
        write(out, k, push(Image.fromarray(a.clip(0, 255).astype(np.uint8)), z, ay=0.1))  # keep the app header


def frames_of(d):
    d = os.path.join(ROOT, d)
    return [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.startswith("f_") and f.endswith(".jpg")]


def rewind(s, tl, out):
    n = s["frames"]
    card_t = dict(s["states"])["card_rewind"]
    src = []
    for sh in tl["shots"]:  # the "before" section, in story order
        if sh["id"].startswith("B"):
            fs = frames_of(sh["frames_dir"])[: sh["frames"]]
            src += fs
    n_rew = int(round((card_t - 0.1) * FPS))
    idx = np.linspace(len(src) - 1, 0, n_rew).astype(int)
    card = np.asarray(load(os.path.join(B, "ui", "card_rewind.png")), np.float32)
    for k in range(n):
        t = k / FPS
        if k < n_rew:
            im = np.asarray(load(src[idx[k]]), np.float32)
            im = np.stack([np.roll(im[..., 0], 9, 1), im[..., 1], np.roll(im[..., 2], -9, 1)], -1)  # RGB split
            im[::4] *= 0.82  # scanlines
            band = int((k * 97) % H)
            im[band:band + 40] = im[band:band + 40] * 0.6 + 90  # tracking band
            im *= 0.85
        else:  # card dissolves in from the last rewind frame (never a black gap)
            f = min(1.0, (t - card_t + 0.1) / 0.5)
            im = last * (1 - f) + card * f
        if k == n_rew - 1:
            last = im.copy()
        write(out, k, Image.fromarray(im.clip(0, 255).astype(np.uint8)))


def finale(s, out):
    n = s["frames"]
    src = frames_of(s["bg_frames"])
    for k in range(n):
        write(out, k, load(src[min(len(src) - 1, int(k * len(src) / n))]))


def montage(s, out):
    """Hard cuts. segments: [src, start_frame, seconds] — src is a frames folder (repo-relative)
    or "ui:<state>" (a captured screen, held with a slow push)."""
    k = 0
    for src, first, secs in s["segments"]:
        n = int(round(secs * FPS))
        if src.startswith("ui:"):
            im = load(os.path.join(B, "ui", src[3:] + ".png"))
            for i in range(n):
                u = i / max(1, n - 1)
                write(out, k, push(im, 1.0 + 0.035 * u, ay=0.2))
                k += 1
        else:
            fs = frames_of(src)
            for i in range(n):
                write(out, k, load(fs[min(len(fs) - 1, first - 1 + i)]))
                k += 1
    assert k == s["frames"], (s["id"], k, s["frames"])


def grid(s, out):
    """Parallel cuts: four sources in a 2x2 split screen. tiles: [[src, start_frame], ...] (frames
    folders or "ui:<state>"), each panel 540x960 with a thin gutter."""
    n = s["frames"]
    tiles = []
    for src, first in s["tiles"]:
        if src.startswith("ui:"):
            im = load(os.path.join(B, "ui", src[3:] + ".png"))
            tiles.append(lambda i, im=im: im)
        else:
            fs = frames_of(src)
            tiles.append(lambda i, fs=fs, first=first: load(fs[min(len(fs) - 1, first - 1 + i)]))
    for k in range(n):
        canvas = Image.new("RGB", (W, H), (8, 12, 22))
        for j, tile in enumerate(tiles):
            im = tile(k).resize((W // 2 - 6, H // 2 - 6), Image.LANCZOS)
            canvas.paste(im, ((j % 2) * (W // 2) + 3, (j // 2) * (H // 2) + 3))
        write(out, k, canvas)


def main():
    tl = json.load(open(os.path.join(B, "timeline.json"), encoding="utf-8"))
    only = sys.argv[1:]
    for s in tl["shots"]:
        if s["kind"] not in ("ui", "montage", "grid") or (only and s["id"] not in only):
            continue
        out = os.path.join(B, "frames", s["id"])
        os.makedirs(out, exist_ok=True)
        for f in os.listdir(out):
            os.remove(os.path.join(out, f))
        if s["kind"] == "montage":
            montage(s, out)
        elif s["kind"] == "grid":
            grid(s, out)
        elif s.get("ui") == "rewind":
            rewind(s, tl, out)
        elif s.get("ui") == "finale":
            finale(s, out)
        else:
            ui_shot(s, out)
        print(s["id"], len(os.listdir(out)), "/", s["frames"])


if __name__ == "__main__":
    main()
