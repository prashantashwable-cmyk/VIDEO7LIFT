# -*- coding: utf-8 -*-
"""Labelled cast sheet (lineup + face close-ups + Marathi names/roles) for review.

    python aiec/characters/cast_sheet.py   -> aiec/characters/review/AIEC_CAST_v1.jpg
Needs build_characters.py --lineup --faces first.
"""
import html, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "production"))
from characters import CHARACTERS  # noqa: E402
from specs import SPECS  # noqa: E402

B = os.path.join(ROOT, "build", "characters")
OUT = os.path.join(HERE, "review")


def main():
    cards = []
    for c in CHARACTERS:
        if c["id"] not in SPECS:
            continue
        cards.append(f'''<div class="card"><img src="faces/{c["id"]}.png">
  <div class="nm">{html.escape(c["name"])}</div><div class="rl">{html.escape(c["role"])}</div>
  <div class="id">{c["id"]} · {html.escape(str(c["age"]))} · {c.get("height_m", "")} m</div></div>''')
    page = f'''<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="../../proof/ui/ui.css">
<style>
body{{background:#0d1117;color:#e9eef6;font-family:Mukta,sans-serif;width:2400px;padding:40px 48px}}
h1{{font-size:46px;font-weight:700;letter-spacing:.5px}} h1 span{{color:#19d3c5}}
.sub{{color:#8fa2bd;font-size:22px;margin:6px 0 24px}}
.lineup{{width:100%;border-radius:10px;display:block;background:#111}}
.grid{{display:grid;grid-template-columns:repeat(6,1fr);gap:18px;margin-top:26px}}
.card{{background:#151b24;border-radius:10px;overflow:hidden;padding-bottom:12px}}
.card img{{width:100%;display:block}}
.nm{{font-size:30px;font-weight:700;padding:8px 14px 0}} .rl{{font-size:20px;color:#ffb02e;padding:0 14px}}
.id{{font-size:16px;color:#8fa2bd;padding:2px 14px 0}}
.foot{{color:#8fa2bd;font-size:18px;margin-top:22px}}
</style></head><body>
<h1>AIEC Elevator OS · <span>पात्र-संच v1</span></h1>
<div class="sub">12 rigged characters · MakeHuman CC0 assets · facial shape keys for Marathi lip-sync · 53-bone rig</div>
<img class="lineup" src="lineup.png">
<div class="grid">{"".join(cards)}</div>
<div class="foot">Stand-in wardrobe from the CC0 system pack — saree, kurta, helmets, headset and hi-vis vests are
listed as props still to build (specs.py → PROPS_TODO).</div>
</body></html>'''
    os.makedirs(OUT, exist_ok=True)
    hp = os.path.join(B, "cast_sheet.html")
    open(hp, "w", encoding="utf-8").write(page)
    png = os.path.join(B, "cast_sheet.png")
    subprocess.run(["node", os.path.join(ROOT, "tools", "html2png.js"), hp, png, "2400", "1200"], check=True)
    jpg = os.path.join(OUT, "AIEC_CAST_v1.jpg")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", png, "-q:v", "3", jpg], check=True)
    print("wrote", jpg)


if __name__ == "__main__":
    main()
