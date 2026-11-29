#!/usr/bin/env python3
"""Generate film stills with the free Pollinations image service (no key).

Free and keyless, but it cannot take reference photos, so each prompt repeats
the character's fixed description from script/characters.json. Every result is
reviewed by eye before it replaces a stand-in. The free tier is often busy, so
requests retry with back-off.

Usage: gen_pollinations.py OUTDIR [--keys k1,k2] [--seed 7] [--force]
"""
import argparse, re, json, sys, time, urllib.parse
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parents[1]
URL = "https://image.pollinations.ai/prompt/"
MISSING = ["sagar_portrait", "arun_portrait", "shekhar_phone_rain", "vinayak_night_worried", "swati_calm_call",
           "rohit_night_call", "arun_rain_window", "kavita_site_office", "second_tech_check", "vinayak_disappointed",
           "nilesh_firm", "sagar_fixing", "final_handover_office", "building_morning_life", "sagar_service",
           "arun_portrait_warm", "lift_doors_close"]
STYLE = ("Cinematic still from an Indian Marathi feature film, vertical portrait frame, 35mm anamorphic lens, "
         "shallow depth of field, photorealistic, natural Indian skin tones, soft volumetric light, teal and amber "
         "colour grade, subtle film grain. No text, no letters, no logo, no watermark.")


def prompt(key):
    chars = json.load(open(ROOT / "script/characters.json"))["characters"]
    raw = json.load(open(ROOT / "script/images.json"))[key]
    body = re.sub(r"\{(\w+)\}", lambda m: chars[m.group(1)]["look"], raw)
    return f"{body} {STYLE}"


def fetch(p, seed, tries=10):
    for k in range(tries):
        try:
            r = requests.get(URL + urllib.parse.quote(p), timeout=300,
                             params={"width": 864, "height": 1536, "model": "flux", "seed": seed,
                                     "nologo": "true", "enhance": "false"})
            if r.status_code == 200 and r.headers.get("content-type", "").startswith("image"):
                return r.content
            wait = 12 + 8 * k
            print(f"  busy ({r.status_code}); retry in {wait}s", flush=True)
        except requests.RequestException as e:
            wait = 12 + 8 * k
            print(f"  error {e.__class__.__name__}; retry in {wait}s", flush=True)
        time.sleep(wait)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--keys", default=",".join(MISSING))
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    for i, key in enumerate(a.keys.split(",")):
        dst = out / f"{key}.jpg"
        if dst.exists() and not a.force:
            print("skip", key); continue
        img = fetch(prompt(key), a.seed + i)
        if img:
            dst.write_bytes(img); print("ok", key, len(img) // 1024, "KB", flush=True)
        else:
            print("FAILED", key, flush=True)
        time.sleep(6)  # be gentle with the free tier


if __name__ == "__main__":
    main()
