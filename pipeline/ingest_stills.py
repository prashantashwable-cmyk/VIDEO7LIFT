#!/usr/bin/env python3
"""Turn user-supplied images (singles + storyboard collages) into film stills.

Splits collages (collage.py), trims gutter remnants / corner marks / baked-in
caption bands, AI-upscales small images 4x (upscale.py, Real-ESRGAN general v3)
and writes assets/frames/<key>.jpg at 1152 px wide.

script/stills_source.json lists batches (v1, v2, ...): for each, which file or
collage panel becomes which still key.

Usage: ingest_stills.py MODEL.pth --batch v1=DIR [--batch v2=DIR ...]
"""
import json, sys
from pathlib import Path
import numpy as np
import torch
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
import collage, upscale  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/frames"
SW = 1152
MIN_W = 900  # singles narrower than this get the 4x AI upscale


def caption_top(im):
    """y where a dark caption band starts (searching the lower half), else height."""
    a = np.asarray(im.convert("RGB")).astype(np.int16)
    h = a.shape[0]
    for y in range(int(h * 0.55), h):
        row = a[y]
        dark = (row.max(axis=1) < 90).mean()
        if dark > 0.55 and row[:, 2].mean() >= row[:, 0].mean():
            return y - 4
    return h


def finish(im):
    w, h = im.size
    im = im.resize((SW, round(h * SW / w)), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=35, threshold=2))


def enhance(net, p):
    """4x Real-ESRGAN, blended with a plain resize to keep a natural look."""
    up = upscale.upscale(net, p)
    return Image.blend(p.resize(up.size, Image.LANCZOS), up, 0.85)


def ingest(net, cfg, src):
    for fn, key in cfg.get("singles", {}).items():
        im = Image.open(src / fn).convert("RGB")
        if im.width < MIN_W:
            im = enhance(net, im)
        finish(im).save(OUT / f"{key}.jpg", quality=92)
        print("single", key, Image.open(src / fn).size)
    for stem, keys in cfg.get("panels", {}).items():
        f = next(src.glob(f"{stem}_*collage*.png"))
        panels = collage.split(f)
        assert len(panels) == len(keys), (stem, len(panels))
        for p, key in zip(panels, keys):
            if not key:
                continue
            w, h = p.size
            top = 24 if stem == "04-13" else 3          # corner marks on the first collage
            bot = min(caption_top(p), round(h * 0.79)) if stem in cfg.get("captioned", []) else h - 3
            p = p.crop((4, top, w - 3, bot))
            finish(enhance(net, p)).save(OUT / f"{key}.jpg", quality=92)
            print("panel", stem, key, p.size)


def main():
    model = sys.argv[1]
    batches = [a.split("=", 1) for i, a in enumerate(sys.argv) if i > 0 and sys.argv[i - 1] == "--batch"]
    cfg = json.load(open(ROOT / "script/stills_source.json"))["batches"]
    OUT.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(4)
    net = upscale.load(model)
    for name, d in batches:
        ingest(net, cfg[name], Path(d))


if __name__ == "__main__":
    main()
