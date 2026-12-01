# -*- coding: utf-8 -*-
"""Write the stickman-video-director B2 manifest for scene 06 (Nikhil's day), 9:16, in Marathi.

usage: python3 film_stick/s06/build_project.py
Reads voice/manifest.json (marathi-voice) and art/*.png (make_art.py); writes project/ with narration,
fonts, ambience, music and project.json. Then run the skill's validate/preview from its directory.
"""
import json
import math
import os
import shutil
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
PROJ = os.path.join(HERE, "project")
sys.path.insert(0, os.path.join(ROOT, "film3d", "tools"))
import shot_audio as SA  # noqa: E402

SR = 48000
W, H = 1280, 1280 * 1280 / 720                         # design plane, ~2275.6 tall
SAFE = {"left": 0.06, "right": 0.12, "top": 0.08, "bottom": 0.18}


# ----------------------------------------------------------------- captions aligned to the voice

def split_phrases(text, limit=22):
    parts, cur = [], ""
    for ch in text:
        cur += ch
        if ch in ",.?!।":
            parts.append(cur.strip())
            cur = ""
    if cur.strip():
        parts.append(cur.strip())
    out = []
    for p in parts:
        while len(p) > limit and " " in p:
            words = p.split(" ")
            best = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(p) / 2))
            out.append(" ".join(words[:best]))
            p = " ".join(words[best:])
        out.append(p)
    return out


def envelope(path, hop=0.01):
    with wave.open(path, "rb") as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        sr = w.getframerate()
    n = int(len(x) / (sr * hop))
    return np.array([np.sqrt(np.mean(x[int(i * sr * hop):int((i + 1) * sr * hop)] ** 2) + 1e-12) for i in range(n)]), hop


def captions(man, voice_dir):
    cues = []
    for ln in man["lines"]:
        phrases = split_phrases(ln["text"])
        env, hop = envelope(os.path.join(voice_dir, ln["file"]))
        dur = ln["end"] - ln["start"]
        weights = [max(1, len(p.replace(" ", ""))) for p in phrases]
        bounds, acc = [0.0], 0
        for wgt in weights[:-1]:
            acc += wgt
            guess = dur * acc / sum(weights)
            lo, hi = int(max(0, guess - 0.3) / hop), int(min(dur, guess + 0.3) / hop)
            if hi > lo + 2:
                k = lo + int(np.argmin(env[lo:hi]))        # snap the split to the quietest moment nearby
                guess = k * hop
            bounds.append(guess)
        bounds.append(dur)
        for p, a, b in zip(phrases, bounds, bounds[1:]):
            cues.append({"start": round(ln["start"] + a, 3), "end": round(ln["start"] + b, 3), "text": p})
    return cues


# ----------------------------------------------------------------- sound beds

def write_wav(path, stereo):
    pcm = (np.clip(stereo, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def beds(total, home_from):
    n = int(total * SR)
    street = SA.traffic(n) * 0.5
    st = np.stack([street, street], axis=1) + SA.birds(n) * 0.6
    write_wav(os.path.join(PROJ, "amb_street.wav"), st / (np.max(np.abs(st)) + 1e-9) * 0.8)
    room = SA.room_tone(n) * 0.5 + SA.traffic(n) * 0.15
    write_wav(os.path.join(PROJ, "amb_home.wav"), np.stack([room, room], axis=1) * 0.7)
    # an original score: soft tanpura under a slow plucked line on Bhupali notes (S R G P D)
    drone = SA.tanpura(n, sa=146.8)
    t = np.arange(n) / SR
    mel = np.zeros(n, np.float32)
    notes = [0, 2, 4, 7, 9, 12, 9, 7, 4, 7, 9, 4, 2, 0]
    k, pos = 0, 0.8
    while pos < total - 1:
        f = 293.7 * 2 ** (notes[k % len(notes)] / 12)
        i0 = int(pos * SR)
        m = min(int(1.6 * SR), n - i0)
        tt = np.arange(m) / SR
        mel[i0:i0 + m] += (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 3.2)
        pos += 1.2 if k % 4 != 3 else 2.0
        k += 1
    mel /= np.max(np.abs(mel)) + 1e-9
    music = drone * 0.55 + mel * 0.45
    music *= np.minimum(1, t / 2.0) * np.minimum(1, (total - t) / 2.5)
    write_wav(os.path.join(PROJ, "music.wav"), np.stack([music, music * 0.96], axis=1) * 0.8)


# ----------------------------------------------------------------- layers

def img(id_, path, x, y, w, keys=None, role=None, reason=None, **extra):
    layer = {"type": "image", "id": id_, "path": f"art/{path}.png", "x": x, "y": y, "w": w}
    if keys:
        layer["keys"] = keys
    if role:
        layer["motion"] = {"role": role, "reason": reason}
    layer.update(extra)
    return layer


def text(id_, s, x, y, size, color="#2b2620", bold=True, keys=None, w=None, role=None, reason=None):
    layer = {"type": "text", "id": id_, "text": s, "x": x, "y": y, "size": size, "bold": bold, "color": color}
    if w:
        layer["w"] = w
    if keys:
        layer["keys"] = keys
    # text is never declared as principal-picture motion (the skill counts only drawn actors/props)
    return layer


def sway(dur, x, y, amp=6, every=1.1, key="y"):
    ks, t, s = [], 0.0, 1
    while t < dur:
        k = {"t": round(t, 3), "x": x, "y": y}
        k[key] = (y if key == "y" else x) + s * amp
        ks.append(k)
        t += every
        s = -s
    ks.append({"t": round(dur, 3), "x": x, "y": y})
    return ks


def pop(t, x, y, dy=40, hold=None):
    ks = [{"t": max(0, round(t, 3)), "x": x, "y": y + dy, "alpha": 0.35},
          {"t": round(t + 0.35, 3), "x": x, "y": y, "alpha": 1}]
    if hold:
        ks.append({"t": round(hold, 3), "x": x, "y": y - 8, "alpha": 1})
    return ks


def region(id_, role, ids, x, y, w, h, intent):
    return {"id": id_, "role": role, "layer_ids": ids, "region": {"x": x, "y": y, "w": w, "h": h}, "intent": intent}


def build(man, cues):
    L = {ln["id"]: ln for ln in man["lines"]}
    total = round(man["total"] + 0.3, 3)
    c_at = lambda txt, after=0.0: next(c["start"] for c in cues if txt in c["text"] and c["start"] >= after - 0.01)
    b = [0, round(L["s06_02"]["start"] - 0.25, 3), round(L["s06_03"]["start"] - 0.25, 3), round(L["s06_04"]["start"] - 0.25, 3),
         round(L["s06_05"]["start"] - 0.25, 3), round(L["s06_06"]["start"] - 0.35, 3), total]
    shots = []

    # 1 · dawn: the scooter arrives as the sun comes up
    d = b[1] - b[0]
    shots.append({"start": b[0], "end": b[1], "layers": [
        img("sun", "sun", 820, 900, 230, [{"t": 0, "x": 820, "y": 900, "alpha": 0.7}, {"t": d, "x": 820, "y": 660, "alpha": 1}],
            "prop", "The sun rises behind the street: Nikhil's day starts before sunrise"),
        img("street-dawn", "street_dawn", 0, 760, 1280),
        img("rider", "scooter_rider", 90, 1037, 520, [{"t": 0, "x": 90, "y": 1037, "alpha": 0.4}, {"t": 0.5, "x": 160, "y": 1037, "alpha": 1},
                                                      {"t": 2.2, "x": 430, "y": 1037}, {"t": d, "x": 470, "y": 1031}],
            "actor", "Nikhil rides in on his scooter to start the day's rounds"),
        text("h-dawn", "पहाट", 110, 230, 120, keys=[{"t": 0, "x": 110, "y": 250, "alpha": 0}, {"t": 0.5, "x": 110, "y": 230, "alpha": 1}]),
        text("h-dawn-sub", "सूर्योदयाआधी", 115, 380, 64, "#7a4b2a", False, [{"t": 0.6, "x": 115, "y": 380, "alpha": 0}, {"t": 1.1, "x": 115, "y": 380, "alpha": 1}]),
    ], "portrait": {"intent": "Heading on top; the street fills the lower half and the scooter's whole path stays above the caption band.",
                    "background_ids": ["street-dawn"],
                    "regions": [region("dawn-ride", "actor", ["rider", "sun"], 80, 640, 1046, 1029,
                                       "The rising sun and the scooter's full entrance and stop")]}})

    # 2 · before: everything scattered
    d = b[2] - b[1]
    t2 = lambda s: round(c_at(s, b[1]) - b[1], 3)
    shots.append({"start": b[1], "end": b[2], "layers": [
        text("h-before", "पूर्वी", 110, 230, 120, keys=[{"t": 0, "x": 110, "y": 250, "alpha": 0}, {"t": 0.4, "x": 110, "y": 230, "alpha": 1}]),
        img("nikhil-puzzled", "nikhil_puzzled", 440, 960, 400, sway(d, 440, 960, 10, 1.0, "x"),
            "actor", "Nikhil shifts on his feet, scratching his head, unsure where each detail went"),
        img("photo", "prop_phone_photo", 140, 760, 200, pop(t2("फोटो"), 140, 760, hold=d), "prop", "The site photo sits in his phone"),
        img("notebook", "prop_notebook", 830, 800, 280, pop(t2("पत्ता"), 830, 800, hold=d), "prop", "The address goes into a notebook"),
        img("msg", "prop_msg", 820, 1260, 270, pop(t2("नाव"), 820, 1260, hold=d), "prop", "The contact name is in a message"),
        img("thought", "prop_thought", 660, 870, 300, pop(t2("बोलणं"), 660, 870, hold=d), "information",
            "The conversation only exists in his head"),
    ], "portrait": {"intent": "Nikhil stands centred; the four scattered places pop up around him in the order they are named.",
                    "background_ids": [],
                    "regions": [region("scatter", "information", ["photo", "notebook", "msg", "thought", "nikhil-puzzled"], 100, 700, 1026, 969,
                                       "The four separate places for one site's details, all visible together at the end")]}})

    # 3 · now: stop safely, one record
    d = b[3] - b[2]
    t3 = lambda s: round(c_at(s, b[2]) - b[2], 3)
    ph = t3("फोटो")
    one = t3("एकाच")
    shots.append({"start": b[2], "end": b[3], "layers": [
        text("h-now", "आता", 110, 230, 120, keys=[{"t": 0, "x": 110, "y": 250, "alpha": 0}, {"t": 0.4, "x": 110, "y": 230, "alpha": 1}]),
        img("scooter-parked", "scooter_parked", 90, 1300, 480),
        text("tag-safe", "आधी थांबायचं", 120, 1200, 60, "#3f807e", True,
             [{"t": 0.4, "x": 120, "y": 1220, "alpha": 0}, {"t": 0.9, "x": 120, "y": 1200, "alpha": 1}, {"t": ph, "x": 120, "y": 1200, "alpha": 1},
              {"t": ph + 0.4, "x": 120, "y": 1200, "alpha": 0.25}], role="information", reason="Safety first: he stops before using the phone"),
        img("nikhil-phone", "nikhil_phone", 640, 990, 380,
            [{"t": 0, "x": 700, "y": 990, "alpha": 1}, {"t": ph, "x": 660, "y": 990, "alpha": 1}, {"t": ph + 0.5, "x": 740, "y": 1000, "alpha": 0.35},
             {"t": d, "x": 746, "y": 1000, "alpha": 0.35}], "actor", "Nikhil, parked, takes out his phone; then steps back for the record"),
        img("phone-app", "phone_app", 380, 560, 420,
            [{"t": 0, "x": 380, "y": 700, "alpha": 0}, {"t": ph - 0.05, "x": 380, "y": 700, "alpha": 0}, {"t": ph + 0.5, "x": 380, "y": 560, "alpha": 1},
             {"t": d, "x": 380, "y": 548, "alpha": 1}], "information", "The AIEC record fills the screen: photo, location, contact"),
        img("icon-cam", "icon_camera", 120, 700, 150,
            [{"t": 0, "x": 120, "y": 700, "alpha": 0}, {"t": ph, "x": 120, "y": 700, "alpha": 0}, {"t": ph + 0.3, "x": 120, "y": 700, "alpha": 1},
             {"t": one, "x": 120, "y": 700, "alpha": 1}, {"t": one + 0.6, "x": 500, "y": 900, "alpha": 0}],
            "prop", "The photo goes into the record"),
        img("icon-pin", "icon_pin", 120, 960, 150,
            [{"t": 0, "x": 120, "y": 960, "alpha": 0}, {"t": ph + 0.4, "x": 120, "y": 960, "alpha": 0}, {"t": ph + 0.7, "x": 120, "y": 960, "alpha": 1},
             {"t": one, "x": 120, "y": 960, "alpha": 1}, {"t": one + 0.6, "x": 500, "y": 980, "alpha": 0}],
            "prop", "The location goes into the record"),
        img("icon-contact", "icon_contact", 120, 1220, 150,
            [{"t": 0, "x": 120, "y": 1220, "alpha": 0}, {"t": ph + 0.8, "x": 120, "y": 1220, "alpha": 0}, {"t": ph + 1.1, "x": 120, "y": 1220, "alpha": 1},
             {"t": one, "x": 120, "y": 1220, "alpha": 1}, {"t": one + 0.6, "x": 500, "y": 1060, "alpha": 0}],
            "prop", "The contact goes into the record"),
    ], "portrait": {"intent": "Parked scooter and Nikhil first; then the record rises centre-stage while the three details fly into it.",
                    "background_ids": ["scooter-parked"],
                    "regions": [region("record", "information", ["phone-app", "icon-cam", "icon-pin", "icon-contact", "nikhil-phone", "tag-safe"],
                                       100, 540, 1026, 1129, "The record and the three details joining it, above the caption band")]}})

    # 4 · same site twice? the duplicate check
    d = b[4] - b[3]
    t4 = lambda s: round(c_at(s, b[3]) - b[3], 3)
    warn = t4("तर")
    shots.append({"start": b[3], "end": b[4], "layers": [
        text("h-dup", "एकच जागा?", 110, 230, 110, keys=[{"t": 0, "x": 110, "y": 250, "alpha": 0}, {"t": 0.4, "x": 110, "y": 230, "alpha": 1}]),
        img("building", "building", 430, 700, 420),
        img("pin-grey", "pin_grey", 470, 560, 110, sway(d, 470, 560, 5, 1.2), "prop", "Someone already logged this building"),
        img("pin-red", "pin_red", 660, 560, 110, [{"t": 0, "x": 660, "y": 200, "alpha": 0}, {"t": 0.5, "x": 660, "y": 200, "alpha": 0},
                                                 {"t": 1.0, "x": 660, "y": 560, "alpha": 1}, {"t": 1.25, "x": 660, "y": 540, "alpha": 1},
                                                 {"t": 1.45, "x": 660, "y": 560, "alpha": 1}, {"t": d, "x": 660, "y": 560, "alpha": 1}],
            "prop", "Nikhil's new pin drops onto the same building"),
        img("card", "card_wide", 160, 1260, 860, [{"t": 0, "x": 160, "y": 1500, "alpha": 0}, {"t": warn - 0.1, "x": 160, "y": 1500, "alpha": 0},
                                                  {"t": warn + 0.35, "x": 160, "y": 1260, "alpha": 1}, {"t": d, "x": 160, "y": 1254, "alpha": 1}],
            "information", "The app flags that the site may already be logged"),
        text("card-warn", "आधीची नोंद आहे?", 220, 1310, 76, "#b5523b", True,
             [{"t": warn - 0.1, "x": 220, "y": 1550, "alpha": 0}, {"t": warn + 0.35, "x": 220, "y": 1310, "alpha": 1}, {"t": d, "x": 220, "y": 1304, "alpha": 1}],
             role="information", reason="The warning on the card"),
        text("card-ok", "तपासलं — नवी माहिती जोडता येते", 220, 1440, 50, "#5f7a3a", True,
             [{"t": warn + 0.6, "x": 220, "y": 1450, "alpha": 0}, {"t": warn + 1.0, "x": 220, "y": 1440, "alpha": 1}, {"t": d, "x": 220, "y": 1434, "alpha": 1}],
             w=760, role="information", reason="Checked: a duplicate is caught, and genuinely new details can still be added"),
    ], "portrait": {"intent": "One building, two pins; the warning card rises into the lower third, clear of the caption band.",
                    "background_ids": ["building"],
                    "regions": [region("dup", "information", ["pin-grey", "pin-red", "card", "card-warn", "card-ok"], 140, 190, 986, 1479,
                                       "Both pins and the warning card readable together")]}})

    # 5 · end of the day: the tally
    d = b[5] - b[4]
    t5 = lambda s: round(c_at(s, b[4]) - b[4], 3)
    shots.append({"start": b[4], "end": b[5], "layers": [
        img("sky-eve", "sky_evening", 0, 860, 1280),
        img("sun-low", "sun_low", 900, 900, 220, [{"t": 0, "x": 900, "y": 880}, {"t": d, "x": 900, "y": 1000}], "prop", "The sun sets: the day is done"),
        img("street-eve", "street_evening", 0, 950, 1280),
        img("walker", "nikhil_walk", 880, 1283, 220, [{"t": 0, "x": 880, "y": 1283}, {"t": d, "x": 140, "y": 1283}], "actor", "Nikhil walks home"),
        text("h-eve", "दिवसाच्या शेवटी", 110, 230, 100, keys=[{"t": 0, "x": 110, "y": 250, "alpha": 0}, {"t": 0.4, "x": 110, "y": 230, "alpha": 1}]),
        img("tally", "card_summary", 300, 400, 640, [{"t": 0, "x": 300, "y": 300, "alpha": 0}, {"t": 0.6, "x": 300, "y": 400, "alpha": 1}, {"t": d, "x": 300, "y": 404, "alpha": 1}],
            "information", "His day, written down"),
        text("tally-1", "पाहिलेल्या जागा — ८", 360, 520, 62, keys=pop(t5("पाहिल्या"), 360, 520, 20, d), role="information", reason="Sites seen today"),
        text("tally-2", "स्वीकारल्या — ३", 360, 640, 62, keys=pop(t5("स्वीकारल्या"), 360, 640, 20, d), role="information", reason="Sites accepted"),
        text("tally-3", "कमाईचा अंदाज — तयार", 360, 760, 62, "#3f807e", keys=pop(t5("कमाईचा"), 360, 760, 20, d), role="information",
             reason="His earnings estimate is there too"),
    ], "portrait": {"intent": "The tally card floats in the evening sky above the street; Nikhil walks home along the footpath below it.",
                    "background_ids": ["sky-eve", "street-eve"],
                    "regions": [region("tally", "information", ["tally", "tally-1", "tally-2", "tally-3"], 280, 290, 720, 900,
                                       "Each line appears as it is spoken"),
                                region("walk", "actor", ["walker", "sun-low"], 100, 870, 1026, 799, "Nikhil's walk home and the setting sun")]}})

    # 6 · home: "how much did you roam?" — "a lot." — "and what came of it?"
    d = b[6] - b[5]
    t6 = lambda lid: round(L[lid]["start"] - b[5], 3)
    proud = t6("s06_09")
    shots.append({"start": b[5], "end": b[6], "layers": [
        img("home", "home_room", 0, 420, 1280),
        text("h-home", "घरी", 110, 230, 120, keys=[{"t": 0, "x": 110, "y": 250, "alpha": 0}, {"t": 0.4, "x": 110, "y": 230, "alpha": 1}]),
        img("aai", "aai_tea", 150, 970, 400, [{"t": 0, "x": 150, "y": 970}, {"t": t6("s06_06"), "x": 170, "y": 964},
                                              {"t": t6("s06_07"), "x": 176, "y": 970}, {"t": t6("s06_08"), "x": 196, "y": 962}, {"t": d, "x": 200, "y": 970}],
            "actor", "Aai steps toward her son with his tea as she asks"),
        img("nikhil-tired", "nikhil_tired", 720, 970, 400, [{"t": 0, "x": 720, "y": 970, "alpha": 0.4}, {"t": 0.4, "x": 712, "y": 970, "alpha": 1}, {"t": 1.2, "x": 700, "y": 970, "alpha": 1},
                                                             {"t": proud - 0.05, "x": 700, "y": 976, "alpha": 1}, {"t": proud + 0.3, "x": 700, "y": 976, "alpha": 0}],
            "actor", "Nikhil comes home tired: 'a lot'"),
        img("nikhil-proud", "nikhil_smile", 700, 970, 400, [{"t": 0, "x": 700, "y": 970, "alpha": 0}, {"t": proud - 0.05, "x": 700, "y": 970, "alpha": 0},
                                                            {"t": proud + 0.3, "x": 700, "y": 966, "alpha": 1}, {"t": d, "x": 700, "y": 962, "alpha": 1}],
            "actor", "He lifts his phone: today's work is accounted for"),
        img("chip", "card_wide", 640, 700, 420, [{"t": 0, "x": 640, "y": 740, "alpha": 0}, {"t": proud + 0.4, "x": 640, "y": 740, "alpha": 0},
                                                 {"t": proud + 0.8, "x": 640, "y": 700, "alpha": 1}, {"t": d, "x": 640, "y": 694, "alpha": 1}],
            "information", "Today's tally, in his hand"),
        text("chip-t", "आजचा हिशेब तयार", 680, 735, 54, "#3f807e", True, [{"t": proud + 0.4, "x": 680, "y": 775, "alpha": 0},
                                                                     {"t": proud + 0.8, "x": 680, "y": 735, "alpha": 1}, {"t": d, "x": 680, "y": 729, "alpha": 1}],
             role="information", reason="The tally label"),
    ], "portrait": {"intent": "Aai on the left, Nikhil entering on the right, both full-length on the floor line; the tally chip rises over Nikhil.",
                    "background_ids": ["home"],
                    "regions": [region("home-talk", "actor", ["aai", "nikhil-tired", "nikhil-proud", "chip", "chip-t"], 120, 660, 1006, 1009,
                                       "Mother and son, and the tally he shows her")]}})
    sfx = [{"time": round(c_at("फोटो", b[1]), 2), "kind": "paper", "gain": 0.05},
           {"time": round(c_at("पत्ता", b[1]), 2), "kind": "paper", "gain": 0.05},
           {"time": round(c_at("नाव", b[1]), 2), "kind": "paper", "gain": 0.05},
           {"time": round(c_at("फोटो", b[2]) + 0.05, 2), "kind": "tap", "gain": 0.06},
           {"time": round(c_at("एकाच", b[2]) + 0.6, 2), "kind": "tap", "gain": 0.06},
           {"time": round(b[3] + 1.0, 2), "kind": "tap", "gain": 0.05},
           {"time": round(c_at("तर", b[3]) + 0.3, 2), "kind": "chime", "gain": 0.05},
           {"time": round(b[5] + proud + 0.8, 2), "kind": "chime", "gain": 0.045}]
    for sh in shots:                       # the scene heading gets its own native region at the top
        heads = [l["id"] for l in sh["layers"] if l["id"].startswith("h-")]
        if heads:
            sh["portrait"]["regions"].insert(0, region("heading", "information", heads, 100, 200, 1020, 300,
                                                       "The handwritten scene heading, read first, inside the top safe margin"))
    for sh in shots:                       # layers that arrive later exist from their first key, not before
        for l in sh["layers"]:
            ks = l.get("keys")
            if ks:
                first_visible = next((k["t"] for k in ks if k.get("alpha", 1) > 0.2), ks[0]["t"])
                if first_visible > 0.05:
                    l["from"] = round(first_visible, 3)
                    l["keys"] = [k for k in ks if k["t"] >= first_visible - 1e-6] or ks
    for sh in shots:                       # keep every key inside its shot after rounding
        span = math.floor((sh["end"] - sh["start"]) * 1000) / 1000
        for l in sh["layers"]:
            prev = -1.0
            for k in l.get("keys", []):
                k["t"] = min(max(0.0, round(k["t"], 3)), span)
                if k["t"] <= prev:
                    k["t"] = min(span, round(prev + 0.001, 3))
                prev = k["t"]
    return total, shots, sfx, b


def main():
    man = json.load(open(os.path.join(HERE, "voice", "manifest.json"), encoding="utf-8"))
    cues = captions(man, os.path.join(HERE, "voice"))
    total, shots, sfx, b = build(man, cues)
    os.makedirs(os.path.join(PROJ, "fonts"), exist_ok=True)
    shutil.copyfile(os.path.join(HERE, "voice", "voiceover.wav"), os.path.join(PROJ, "narration.wav"))
    for f in ("Kalam-Bold.ttf", "Mukta-Medium.ttf", "OFL.txt"):
        shutil.copyfile(os.path.join("/opt/ext/fonts", f), os.path.join(PROJ, "fonts", f))
    if os.path.islink(os.path.join(PROJ, "art")) or os.path.exists(os.path.join(PROJ, "art")):
        shutil.rmtree(os.path.join(PROJ, "art"), ignore_errors=True)
    shutil.copytree(os.path.join(HERE, "art"), os.path.join(PROJ, "art"))
    beds(total, b[5])
    project = {
        "version": 1, "style": "B2", "width": 720, "height": 1280, "fps": 30,
        "font": "fonts/Kalam-Bold.ttf",                      # handwritten Devanagari headings; captions keep the bundled Noto Sans
        "voice": {"path": "narration.wav", "lead": 0, "tail": 0.3},
        "captions": cues, "shots": shots, "sfx": sfx,
        "ambience": [{"path": "amb_street.wav", "start": 0, "end": b[5], "gain": 0.05, "fadeOut": 0.6},
                     {"path": "amb_home.wav", "start": b[5], "end": total, "gain": 0.04, "fadeIn": 0.5}],
        "music": {"path": "music.wav", "gain": 0.09},
        "portrait": {"safe_area": SAFE},
        "reference_review": {"author_id": "claude-code", "capability": {
            "mode": "sample_target", "environment": "Claude Code cloud container, CPU only, no image-generation tool",
            "limitations": ["Artwork drawn with a Python ink kit (b2ink.py), not an image model",
                            "Marathi narration from free edge-tts voices (marathi-voice skill); captions aligned per line, split at measured pauses",
                            "Music and ambience synthesised locally (original, no licence needed)"]}},
    }
    json.dump(project, open(os.path.join(PROJ, "project.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"project.json: {len(shots)} shots, {len(cues)} captions, {total} s")
    for c in cues:
        print(f"  {c['start']:6.2f}-{c['end']:6.2f}  {c['text']}")


if __name__ == "__main__":
    main()
