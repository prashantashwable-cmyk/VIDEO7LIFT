#!/usr/bin/env python3
"""Generate film stills with the OpenAI Images API.

Uses each character's existing stills as reference images (/v1/images/edits) so
faces and costumes stay consistent with the rest of the film; shots without a
character reference use /v1/images/generations.

No key is stored here: the request carries a placeholder bearer token and the
environment's network proxy injects the real key for api.openai.com.

Providers: --provider openai (api.openai.com) or --provider vercel (Vercel AI
Gateway, ai-gateway.vercel.sh, models "openai/gpt-image-*"; references sent as
{"image_url": data-URL}). Either way the key is injected by the proxy.

Usage: gen_openai.py OUTDIR [--provider openai|vercel] [--keys k1,k2] [--quality medium|high] [--max-calls 25] [--force]
"""
import argparse, base64, json, re, sys
from pathlib import Path
import requests

sys.path.insert(0, str(Path(__file__).parent))
import images  # noqa: E402  (prompt expansion)

ROOT = Path(__file__).resolve().parents[1]
FR = ROOT / "assets/frames"
API = "https://api.openai.com/v1"
PROVIDER = "openai"
HDR = {"Authorization": "Bearer sk-placeholder-injected-by-proxy"}

MISSING = ["sagar_portrait", "arun_portrait", "shekhar_phone_rain", "vinayak_night_worried", "swati_calm_call",
           "rohit_night_call", "arun_rain_window", "kavita_site_office", "second_tech_check", "vinayak_disappointed",
           "nilesh_firm", "sagar_fixing", "final_handover_office", "building_morning_life", "sagar_service",
           "arun_portrait_warm", "lift_doors_close"]

# best existing still(s) showing each character's face and costume
CHAR_REF = {"sagar": ["sagar_arrive"], "arun": ["arun_desk", "arun_window"], "shekhar": ["shekhar_portrait"],
            "vinayak": ["vinayak_resolve"], "swati": ["swati_portrait"], "rohit": ["rohit_portrait"],
            "kavita": ["kavita_closeup_checking"], "nilesh": ["nilesh_portrait"], "aai": ["mother_smile"],
            "old_man": ["oldman_lift"], "grandson": ["oldman_lift"], "nikhil": ["nikhil_street"],
            "vijay": ["vijay_portrait"]}
# places/objects that should match earlier shots
SCENE_REF = {"building_morning_life": ["building_dawn"], "lift_doors_close": ["lift_doors_open"]}
NAMES = {"old_man": "the old man", "grandson": "his grandson", "aai": "Aai", "vinayak": "Vinayak", "nikhil": "Nikhil",
         "swati": "Swati", "kavita": "Kavita", "nilesh": "Nilesh", "shekhar": "Shekhar", "vijay": "Vijay",
         "sagar": "Sagar", "rohit": "Rohit", "arun": "Arun"}


def pick_model():
    r = requests.get(f"{API}/models", headers=HDR, timeout=60)
    r.raise_for_status()
    pre = "openai/gpt-image" if PROVIDER == "vercel" else "gpt-image"
    ids = [m["id"] for m in r.json()["data"] if m["id"].startswith(pre)]
    def rank(i):
        v = re.search(r"gpt-image-(\d+(?:\.\d+)?)", i)
        return (0 if "mini" in i else 1, float(v.group(1)) if v else 0, -len(i))
    if not ids:
        raise SystemExit("no gpt-image model available to this key")
    return sorted(ids, key=rank)[-1]


def refs_for(key):
    raw = json.load(open(ROOT / "script/images.json"))[key]
    chars = list(dict.fromkeys(re.findall(r"\{(\w+)\}", raw)))
    refs = []
    for c in chars:
        refs += CHAR_REF.get(c, [])
    refs += SCENE_REF.get(key, [])
    refs = [r for r in dict.fromkeys(refs) if (FR / f"{r}.jpg").exists()]
    return chars, refs[:4]


def build_prompt(key, chars, refs):
    base = images.prompts()[key]
    if not refs:
        return base + " Exactly one single image; not a collage, grid or storyboard."
    who = ", ".join(NAMES[c] for c in chars) or "the setting"
    return (f"Use the reference photo(s) only to keep the identity of {who} consistent — same face, age, hair, "
            f"moustache or beard, glasses and costume — and to match the film's look. Create a completely NEW "
            f"photograph, do not copy the reference composition. Scene: {base} "
            f"Exactly one single image; not a collage, grid or storyboard.")


def call(model, prompt, refs, quality):
    data = {"model": model, "prompt": prompt, "size": "1024x1536", "quality": quality, "n": "1"}
    if PROVIDER == "vercel":
        body = {k: v for k, v in data.items() if k != "n"} | {"n": 1}
        if refs:
            body["images"] = [{"image_url": "data:image/jpeg;base64," +
                               base64.b64encode((FR / f"{r}.jpg").read_bytes()).decode()} for r in refs]
        ep = "images/edits" if refs else "images/generations"
        r = requests.post(f"{API}/{ep}", headers={**HDR, "Content-Type": "application/json"},
                          data=json.dumps(body), timeout=600)
        if r.status_code != 200:
            raise RuntimeError(f"HTTP {r.status_code}: {r.text[:400]}")
        js = r.json()
        d0 = js["data"][0]
        img = base64.b64decode(d0["b64_json"]) if d0.get("b64_json") else requests.get(d0["url"], timeout=120).content
        return img, js.get("usage")
    if refs:
        files = [("image[]", (f"{r}.jpg", open(FR / f"{r}.jpg", "rb"), "image/jpeg")) for r in refs]
        if model.startswith("gpt-image-1"):
            data["input_fidelity"] = "high"
        r = requests.post(f"{API}/images/edits", headers=HDR, data=data, files=files, timeout=600)
    else:
        r = requests.post(f"{API}/images/generations", headers={**HDR, "Content-Type": "application/json"},
                          data=json.dumps(data | {"n": 1}), timeout=600)
    if r.status_code != 200:
        raise RuntimeError(f"HTTP {r.status_code}: {r.text[:400]}")
    js = r.json()
    return base64.b64decode(js["data"][0]["b64_json"]), js.get("usage")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--keys", default=",".join(MISSING))
    ap.add_argument("--quality", default="medium")
    ap.add_argument("--max-calls", type=int, default=25)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--provider", choices=["openai", "vercel"], default="openai")
    a = ap.parse_args()
    global API, PROVIDER
    PROVIDER = a.provider
    if PROVIDER == "vercel":
        API = "https://ai-gateway.vercel.sh/v1"
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    log_p = out / "calls.json"
    log = json.load(open(log_p)) if log_p.exists() else {"calls": 0, "items": []}
    model = pick_model()
    print("model:", model)
    for key in a.keys.split(","):
        dst = out / f"{key}.png"
        if dst.exists() and not a.force:
            print("skip (exists)", key); continue
        if log["calls"] >= a.max_calls:
            print("call budget reached; stopping"); break
        chars, refs = refs_for(key)
        prompt = build_prompt(key, chars, refs)
        try:
            img, usage = call(model, prompt, refs, a.quality)
        except RuntimeError as e:
            print("FAILED", key, e)
            log["items"].append({"key": key, "error": str(e)})
            json.dump(log, open(log_p, "w"), indent=1)
            if any(w in str(e).lower() for w in ("401", "billing", "quota", "credit", "insufficient")):
                raise SystemExit("stopping: authentication/billing problem")
            continue
        dst.write_bytes(img)
        log["calls"] += 1  # only successful (billable) generations count toward the cap
        log["items"].append({"key": key, "refs": refs, "model": model, "quality": a.quality, "usage": usage})
        json.dump(log, open(log_p, "w"), indent=1)
        print("ok", key, "refs:", refs)
    print("billable calls used:", log["calls"])


if __name__ == "__main__":
    main()
