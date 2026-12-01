# -*- coding: utf-8 -*-
"""Write the stickman-video-director B2 manifest for scene 14 (Arun Deshmukh, headquarters), 9:16, in Marathi.

usage: python3 film_stick/s14/build_project.py
Reads voice/manifest.json (marathi-voice) and art/*.png (make_art.py); writes project/ with narration,
fonts, ambience, music and project.json. Helpers come from scene 09.
"""
import importlib.util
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

_spec = importlib.util.spec_from_file_location("s09_build", os.path.join(HERE, "..", "s09", "build_project.py"))
S9 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S9)
captions, write_wav, img, text, sway = S9.captions, S9.write_wav, S9.img, S9.text, S9.sway
heading, appear, bob, region, fade = S9.heading, S9.appear, S9.bob, S9.region, S9.fade
SR, SAFE, REVIEW = S9.SR, S9.SAFE, S9.S8_REVIEW
TEAL, RUST, SLATE, GREY, GREEN = S9.TEAL, S9.RUST, S9.SLATE, S9.GREY, S9.GREEN


def beds(total):
    n = int(total * SR)
    city = SA.room_tone(n) * 0.35 + SA.traffic(n) * 0.18
    write_wav(os.path.join(PROJ, "amb_evening.wav"), np.stack([city, city * 0.97], axis=1) / (np.max(np.abs(city)) + 1e-9) * 0.7)
    # an original evening score: tanpura under a slow plucked line on Yaman Kalyan-like notes, lower and slower
    drone = SA.tanpura(n, sa=138.6)
    t = np.arange(n) / SR
    mel = np.zeros(n, np.float32)
    notes = [4, 6, 7, 9, 11, 12, 11, 9, 7, 6, 4, 2, 0, 2, 4, 7]
    k, pos = 0, 1.2
    while pos < total - 1.5:
        f = 277.2 * 2 ** (notes[k % len(notes)] / 12)
        i0 = int(pos * SR)
        m = min(int(2.2 * SR), n - i0)
        tt = np.arange(m) / SR
        mel[i0:i0 + m] += (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 2.2)
        pos += 1.6 if k % 4 != 3 else 2.4
        k += 1
    mel /= np.max(np.abs(mel)) + 1e-9
    music = drone * 0.62 + mel * 0.38
    music *= np.minimum(1, t / 2.5) * np.minimum(1, (total - t) / 3.0)
    write_wav(os.path.join(PROJ, "music.wav"), np.stack([music, music * 0.96], axis=1) * 0.8)


def build(man, cues):
    L = {ln["id"]: ln for ln in man["lines"]}
    with wave.open(os.path.join(HERE, "voice", "voiceover.wav"), "rb") as w:
        total = math.floor((w.getnframes() / w.getframerate() + 0.3) * 1000) / 1000
    c_at = lambda txt, after=0.0: next(c["start"] for c in cues if txt in c["text"] and c["start"] >= after - 0.01)
    s = lambda lid, pad=0.25: round(L[lid]["start"] - pad, 3)
    b = [0, s("s14_02"), s("s14_03"), s("s14_04"), s("s14_05"), s("s14_06", 0.35), total]
    shots = []

    # 1 · evening at headquarters, the city lights
    d = b[1] - b[0]
    shots.append({"start": b[0], "end": b[1], "layers": [
        img("hq", "hq_night", 0, 420, 1280),
        img("lights", "lights", 140, 420, 1000, [{"t": 0.3, "x": 140, "y": 420, "alpha": 0}, {"t": 1.6, "x": 140, "y": 420, "alpha": 1},
                                                  {"t": 2.4, "x": 140, "y": 420, "alpha": 0.6}, {"t": 3.2, "x": 140, "y": 420, "alpha": 1},
                                                  {"t": d, "x": 140, "y": 420, "alpha": 1}], "prop", "More city windows light up as evening falls"),
        *heading("h-hq", "मुख्यालय", 110, "संध्याकाळ"),
        img("arun-window", "arun_window", 420, 960, 400, sway(d, 420, 960, 4, 1.2, "x"), "actor", "Arun stands at the window, looking at the city"),
    ], "portrait": {"intent": "The headquarters window full of city lights; Arun stands in front of it.",
                    "background_ids": ["hq"],
                    "regions": [region("city", "information", ["lights"], 140, 420, 980, 780, "The city's lights coming on through the window"),
                                region("arun", "actor", ["arun-window"], 400, 950, 440, 715, "Arun at the window")]}})

    # 2 · every question used to land on his phone
    d = b[2] - b[1]
    t2 = lambda w: round(c_at(w, b[1]) - b[1], 3)
    q0 = t2("पण")
    qs = [("कोण कुठे गेला?", 90, 470), ("ग्राहकाचा फोन", 780, 470), ("कोणाला पैसे?", 90, 800), ("सवलत किती?", 780, 800)]
    lay = [*heading("h-flood", "प्रत्येक प्रश्न त्याच्याकडे", 84),
           img("phone", "phone_flood", 460, 470, 280, appear(0.3, 460, 470, d), "information", "Arun's phone, flooded with questions")]
    for i, (q, x, y) in enumerate(qs):
        at = round(q0 + 0.5 + i * 0.6, 3)
        lay += [img(f"q{i}", "qbubble", x, y, 320, appear(at, x, y, d), "information", f"A question for Arun: {q}"),
                text(f"q{i}-t", q, x + 30, y + 32, 40, keys=appear(at, x + 30, y + 32, d), w=270)]
    lay.append(img("arun-flood", "arun_flooded", 440, 1080, 340, sway(d, 440, 1080, 6, 0.8, "x"), "actor", "Arun, hands on his head, swamped"))
    shots.append({"start": b[1], "end": b[2], "layers": lay,
                  "portrait": {"intent": "His phone in the middle with four questions popping up around it; Arun, overwhelmed, below.",
                               "background_ids": [],
                               "regions": [region("questions", "information", [l["id"] for l in lay if l["id"].startswith(("phone", "q"))], 80, 450, 1040, 600,
                                                  "Who went where, a customer call, who to pay, what discount"),
                                           region("arun", "actor", ["arun-flood"], 420, 1070, 380, 595, "Arun overwhelmed")]}})

    # 3 · now he sees the whole picture
    d = b[3] - b[2]
    t3 = lambda w: round(c_at(w, b[2]) - b[2], 3)
    shots.append({"start": b[2], "end": b[3], "layers": [
        *heading("h-picture", "एकूण चित्र", 110),
        img("dash", "dashboard", 100, 470, 1000, appear(0.2, 100, 470, d), "information", "The whole business on one screen"),
        text("d1", "सुरू कामं", 185, 570, 40, TEAL, keys=appear(t3("किती"), 185, 570, d)),
        text("d2", "पैसे आले", 490, 570, 40, "#8a6a1e", keys=appear(t3("पैसे"), 490, 570, d)),
        text("d3", "अडलेलं काम", 780, 570, 40, RUST, keys=appear(t3("आणि"), 780, 570, d)),
        img("arun-point", "arun_point", 640, 1100, 330, sway(d, 640, 1100, 4, 1.0, "x"), "actor", "Arun points at where work is stuck"),
    ], "portrait": {"intent": "A wide overview screen with three panels, each labelled as it is named; Arun points at it from below.",
                    "background_ids": [],
                    "regions": [region("screen", "information", ["dash", "d1", "d2", "d3"], 100, 460, 1020, 640, "Running jobs, money received, and where work is stuck"),
                                region("arun", "actor", ["arun-point"], 620, 1090, 420, 575, "Arun pointing at the screen")]}})

    # 4 · Rohit runs the day; Arun sets the rules
    d = b[4] - b[3]
    t4 = lambda w: round(c_at(w, b[3]) - b[3], 3)
    shots.append({"start": b[3], "end": b[4], "layers": [
        *heading("h-rules", "नियम आणि जबाबदारी", 90),
        text("rohit-t", "रोजची कामं — रोहित", 100, 520, 50, TEAL, keys=appear(0.3, 100, 520, d), w=480),
        img("rohit", "rohit_list", 120, 700, 360, sway(d, 120, 700, 4, 1.0, "x"), "actor", "Rohit handles the daily work"),
        img("rules", "card_summary", 600, 470, 520, appear(t4("अरुण") - 0.2, 600, 470, d), "information", "The rules Arun sets"),
        text("rules-t", "अरुणचे नियम", 650, 530, 50, keys=appear(t4("अरुण"), 650, 530, d)),
        text("r1", "सवलतीची मर्यादा", 650, 680, 46, RUST, keys=appear(t4("सवलतीची"), 650, 680, d), w=430),
        text("r2", "दुसरी मंजुरी", 650, 800, 46, SLATE, keys=appear(t4("दुसरी"), 650, 800, d), w=430),
        img("arun-rules", "arun_rules", 760, 1100, 320, sway(d, 760, 1100, 3, 1.1, "x"), "actor", "Arun, setting the limits"),
    ], "portrait": {"intent": "Rohit with the daily list on the left; Arun's rule card on the right with its two rules; Arun below the card.",
                    "background_ids": [],
                    "regions": [region("rohit", "actor", ["rohit-t", "rohit"], 90, 500, 500, 1165, "Rohit owns the daily work"),
                                region("rules", "information", ["rules", "rules-t", "r1", "r2"], 590, 450, 530, 640, "Discount limit and second approval"),
                                region("arun", "actor", ["arun-rules"], 740, 1090, 380, 575, "Arun beside his rules")]}})

    # 5 · the photo from Vinayak's building: an old lady goes up with ease
    d = b[5] - b[4]
    t5 = lambda w: round(c_at(w, b[4]) - b[4], 3)
    go = t5("भाजीची")
    shots.append({"start": b[4], "end": b[5], "layers": [
        *heading("h-photo", "एक छायाचित्र", 110),
        img("photo", "photo_lobby", 100, 460, 640, appear(0.2, 100, 460, d), "information", "A photo of the lobby of Vinayak's building"),
        img("aaji", "aaji_bag", 150, 760, 240, [{"t": go - 0.3, "x": 150, "y": 760, "alpha": 0}, {"t": go, "x": 160, "y": 760, "alpha": 1},
                                                {"t": go + 2.6, "x": 360, "y": 750, "alpha": 1}, {"t": go + 3.4, "x": 380, "y": 750, "alpha": 0.15},
                                                {"t": d, "x": 380, "y": 750, "alpha": 0.15}], "actor", "The old lady with her vegetable bag walks into the lift"),
        img("up", "arrow_up", 520, 520, 90, appear(go + 3.0, 520, 520, d, 0), "information", "The lift takes her up"),
        img("arun-smile", "arun_smile", 790, 1000, 320, sway(d, 790, 1000, 4, 1.2, "x"), "actor", "Arun smiles at the photo"),
    ], "portrait": {"intent": "The framed lobby photo; the old lady walks into the lift and it goes up; Arun smiles beside it.",
                    "background_ids": [],
                    "regions": [region("photo", "information", ["photo", "aaji", "up"], 90, 450, 670, 830, "The lobby photo with the old lady going up in the lift"),
                                region("arun", "actor", ["arun-smile"], 770, 990, 350, 675, "Arun smiling")]}})

    # 6 · what Arun has understood
    d = b[6] - b[5]
    t6 = lambda w: round(c_at(w, b[5]) - b[5], 3)
    shots.append({"start": b[5], "end": b[6], "layers": [
        *heading("h-truth", "अरुणला उमगलेलं", 96),
        img("summary", "card_summary", 90, 470, 640, appear(0.2, 90, 470, d), "information", "The owner's real job"),
        text("tr-1", "प्रत्येक फोनचा मालक — नाही", 140, 610, 46, GREY, keys=appear(t6("मला"), 140, 610, d), w=560),
        text("tr-2", "प्रत्येक कामाला", 140, 780, 58, TEAL, keys=appear(t6("प्रत्येक कामाला"), 140, 780, d), w=560),
        text("tr-3", "योग्य मालक", 140, 900, 66, TEAL, keys=appear(t6("प्रत्येक कामाला") + 0.8, 140, 900, d), w=560),
        img("arun-end", "arun_smile", 750, 920, 370, sway(d, 750, 920, 4, 1.2), "actor", "Arun, at ease"),
    ], "portrait": {"intent": "The summary card on the left, written line by line; Arun on the right.",
                    "background_ids": [],
                    "regions": [region("truth", "information", ["summary", "tr-1", "tr-2", "tr-3"], 90, 460, 660, 790, "Not the owner of every call, but every job with the right owner"),
                                region("smile", "actor", ["arun-end"], 740, 910, 380, 755, "Arun stands calmly beside his summary")]}})

    sfx = [{"time": round(b[1] + q0 + 0.5 + i * 0.6, 2), "kind": "tap", "gain": 0.045} for i in range(4)]
    sfx += [{"time": round(b[4] + go + 3.0, 2), "kind": "chime", "gain": 0.045},
            {"time": round(b[5] + t6("प्रत्येक कामाला"), 2), "kind": "chime", "gain": 0.035}]
    for sh in shots:
        heads = [l["id"] for l in sh["layers"] if l["id"].startswith("h-")]
        if heads:
            sh["portrait"]["regions"].insert(0, region("heading", "information", heads, 100, 200, 1020, 260,
                                                       "The handwritten scene heading, read first, inside the top safe margin"))
    for sh in shots:
        for l in sh["layers"]:
            ks = l.get("keys")
            if ks:
                first_visible = next((k["t"] for k in ks if k.get("alpha", 1) > 0.2), ks[0]["t"])
                if first_visible > 0.05:
                    l["from"] = round(first_visible, 3)
                    l["keys"] = [k for k in ks if k["t"] >= first_visible - 1e-6] or ks
    for sh in shots:
        span = math.floor((sh["end"] - sh["start"]) * 1000) / 1000
        for l in sh["layers"]:
            prev = -1.0
            for k in l.get("keys", []):
                k["t"] = min(max(0.0, round(k["t"], 3)), span)
                if k["t"] <= prev:
                    k["t"] = min(span, round(prev + 0.001, 3))
                prev = k["t"]
    return total, shots, sfx


def main():
    man = json.load(open(os.path.join(HERE, "voice", "manifest.json"), encoding="utf-8"))
    cues = captions(man, os.path.join(HERE, "voice"))
    total, shots, sfx = build(man, cues)
    os.makedirs(os.path.join(PROJ, "fonts"), exist_ok=True)
    shutil.copyfile(os.path.join(HERE, "voice", "voiceover.wav"), os.path.join(PROJ, "narration.wav"))
    for f in ("Kalam-Bold.ttf", "Mukta-Medium.ttf", "OFL.txt"):
        shutil.copyfile(os.path.join("/opt/ext/fonts", f), os.path.join(PROJ, "fonts", f))
    if os.path.exists(os.path.join(PROJ, "art")):
        shutil.rmtree(os.path.join(PROJ, "art"), ignore_errors=True)
    shutil.copytree(os.path.join(HERE, "art"), os.path.join(PROJ, "art"))
    beds(total)
    project = {
        "version": 1, "style": "B2", "width": 720, "height": 1280, "fps": 30,
        "font": "fonts/Kalam-Bold.ttf",
        "voice": {"path": "narration.wav", "lead": 0, "tail": 0.3},
        "captions": cues, "shots": shots, "sfx": sfx,
        "ambience": [{"path": "amb_evening.wav", "start": 0, "end": total, "gain": 0.04, "fadeIn": 0.5, "fadeOut": 0.8}],
        "music": {"path": "music.wav", "gain": 0.085},
        "portrait": {"safe_area": SAFE},
        "reference_review": REVIEW,
    }
    json.dump(project, open(os.path.join(PROJ, "project.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"project.json: {len(shots)} shots, {len(cues)} captions, {total} s")


if __name__ == "__main__":
    main()
