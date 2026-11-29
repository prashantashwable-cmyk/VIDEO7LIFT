#!/usr/bin/env python3
"""Image prompts and still management.

  images.py prompts            -> build/prompts.json (full prompt per still)
  images.py fetch KEY URL      -> download a generated still to assets/frames/KEY.jpg
  images.py status             -> which stills exist / are missing

Stills are generated with a 9:16 image model (Seedream 5.5 at 1152x2048 through
the Vercel AI Gateway). Prompts repeat each character's fixed description so the
cast stays recognisable from shot to shot; no text is ever requested inside an
image (all Marathi text is overlaid in post).
"""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRAMES = ROOT / "assets/frames"


def prompts():
    chars = json.load(open(ROOT / "script/characters.json"))
    imgs = json.load(open(ROOT / "script/images.json"))
    out = {}
    for k, p in imgs.items():
        body = re.sub(r"\{(\w+)\}", lambda m: chars["characters"][m.group(1)]["look"], p)
        out[k] = f"{body} {chars['style']}"
    return out


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "prompts":
        p = prompts()
        (ROOT / "build").mkdir(exist_ok=True)
        json.dump(p, open(ROOT / "build/prompts.json", "w"), indent=1, ensure_ascii=False)
        print(len(p), "prompts -> build/prompts.json")
    elif cmd == "fetch":
        key, url = sys.argv[2], sys.argv[3]
        FRAMES.mkdir(parents=True, exist_ok=True)
        tmp = FRAMES / f".{key}.dl"
        subprocess.run(["curl", "-sfL", "--retry", "3", "-o", str(tmp), url], check=True)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp), "-q:v", "2", str(FRAMES / f"{key}.jpg")], check=True)
        tmp.unlink()
        print("saved", key)
    else:
        keys = json.load(open(ROOT / "script/images.json")).keys()
        have = [k for k in keys if (FRAMES / f"{k}.jpg").exists()]
        miss = [k for k in keys if k not in have]
        print(f"{len(have)}/{len(keys)} stills present")
        if miss:
            print("missing:", " ".join(miss))


if __name__ == "__main__":
    main()
