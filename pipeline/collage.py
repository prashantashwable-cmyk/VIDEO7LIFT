#!/usr/bin/env python3
"""Split a storyboard collage into its panels by finding the light gutters
between them (rows first, then columns inside each row).

Usage: collage.py COLLAGE.png OUTDIR   -> OUTDIR/<stem>_<NN>.png (row-major)
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image


def runs(mask, min_len):
    """[start, end) runs of False in a boolean gutter mask, at least min_len long."""
    out, start = [], None
    for i, g in enumerate(list(mask) + [True]):
        if not g and start is None:
            start = i
        elif g and start is not None:
            if i - start >= min_len:
                out.append((start, i))
            start = None
    return out


def gutters(a, axis, thr=228):
    # a line is gutter if almost every pixel on it is bright and near-neutral
    bright = (a.min(axis=2) > thr)
    frac = bright.mean(axis=axis)
    return frac > 0.92


def split(path):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(np.int16)
    H, W = a.shape[:2]
    panels = []
    for (y0, y1) in runs(gutters(a, 1), H // 6):
        band = a[y0:y1]
        for (x0, x1) in runs(gutters(band, 0), W // 12):
            panels.append(im.crop((x0, y0, x1, y1)))
    return panels


if __name__ == "__main__":
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    for i, p in enumerate(split(src), 1):
        p.save(out / f"{src.stem.split('_')[0]}_{i:02d}.png")
        print(f"{src.stem.split('_')[0]}_{i:02d}", p.size)
