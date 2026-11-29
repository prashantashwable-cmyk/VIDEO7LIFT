#!/usr/bin/env python3
"""Contact sheets of one rendered frame per shot (mid-shot) for review.
Usage: storyboard.py OUTDIR [--at 0.5]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
import render  # noqa: E402

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
at = float(sys.argv[sys.argv.index("--at") + 1]) if "--at" in sys.argv else 0.6
f = ImageFont.truetype(str(render.ROOT / "assets/fonts/Mukta-Medium.ttf"), 20)
tiles = []
for s in render.ORDER:
    t = s["start"] + s["dur"] * at
    im = Image.fromarray(render.frame_at(t)).resize((216, 384))
    ImageDraw.Draw(im).text((6, 4), f"{s['id']} {s.get('img') or ''}"[:30], font=f, fill=(255, 255, 0))
    tiles.append(im)
per = 30
for k in range(0, len(tiles), per):
    sheet = Image.new("RGB", (216 * 10, 384 * 3))
    for i, t in enumerate(tiles[k:k + per]):
        sheet.paste(t, ((i % 10) * 216, (i // 10) * 384))
    sheet.save(out / f"storyboard_{k // per + 1}.jpg", quality=85)
print(len(tiles), "frames")
