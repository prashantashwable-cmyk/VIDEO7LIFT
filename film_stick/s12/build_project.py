# -*- coding: utf-8 -*-
"""Write the stickman-video-director B2 manifest for scene 12 (Sagar, technician), 9:16, in Marathi.

usage: python3 film_stick/s12/build_project.py
Reads voice/manifest.json (marathi-voice) and art/*.png (make_art.py); writes project/ with narration,
fonts, ambience, music and project.json. Helpers and the site sound bed come from scene 09.
"""
import importlib.util
import json
import math
import os
import shutil
import sys
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
PROJ = os.path.join(HERE, "project")

_spec = importlib.util.spec_from_file_location("s09_build", os.path.join(HERE, "..", "s09", "build_project.py"))
S9 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S9)
captions, img, text, sway = S9.captions, S9.img, S9.text, S9.sway
heading, appear, bob, region, fade = S9.heading, S9.appear, S9.bob, S9.region, S9.fade
SAFE, REVIEW = S9.SAFE, S9.S8_REVIEW
TEAL, RUST, SLATE, GREY, GREEN = S9.TEAL, S9.RUST, S9.SLATE, S9.GREY, S9.GREEN


def build(man, cues):
    L = {ln["id"]: ln for ln in man["lines"]}
    with wave.open(os.path.join(HERE, "voice", "voiceover.wav"), "rb") as w:
        total = math.floor((w.getnframes() / w.getframerate() + 0.3) * 1000) / 1000
    c_at = lambda txt, after=0.0: next(c["start"] for c in cues if txt in c["text"] and c["start"] >= after - 0.01)
    s = lambda lid, pad=0.25: round(L[lid]["start"] - pad, 3)
    b = [0, s("s12_02"), s("s12_03"), s("s12_04"), s("s12_05", 0.3), s("s12_06", 0.3), s("s12_07", 0.3), s("s12_08", 0.35), total]
    shots = []

    # 1 · the morning whistle; Sagar arrives
    d = b[1] - b[0]
    shots.append({"start": b[0], "end": b[1], "layers": [
        img("site", "site_room", 0, 420, 1280),
        *heading("h-whistle", "सकाळची शिट्टी", 104, "सह्याद्री निवास"),
        img("whistle", "whistle", 150, 560, 230, [{"t": 0.1, "x": 150, "y": 580, "alpha": 0}, {"t": 0.4, "x": 150, "y": 560, "alpha": 1},
                                                 {"t": 0.7, "x": 156, "y": 556}, {"t": 1.0, "x": 150, "y": 560}, {"t": 1.3, "x": 156, "y": 556},
                                                 {"t": 1.6, "x": 150, "y": 560, "alpha": 1}, {"t": d, "x": 150, "y": 560, "alpha": 1}],
            "prop", "The site whistle blows: the working day begins"),
        img("sagar-walk", "sagar_walk", 760, 960, 400, [{"t": 0, "x": 760, "y": 960}, {"t": d * 0.7, "x": 600, "y": 960}, {"t": d, "x": 592, "y": 960}],
            "actor", "Sagar walks onto the site with his tool bag"),
    ], "portrait": {"intent": "The site at morning; the whistle sounds at the top left and Sagar walks in from the right.",
                    "background_ids": ["site"],
                    "regions": [region("whistle", "information", ["whistle"], 140, 540, 260, 230, "The whistle that starts the day"),
                                region("arrive", "actor", ["sagar-walk"], 580, 940, 540, 725, "Sagar's walk onto the site")]}})

    # 2 · today's task on the phone; attendance on arrival
    d = b[2] - b[1]
    t2 = lambda w: round(c_at(w, b[1]) - b[1], 3)
    PX, PY, PS = 120, 440, 1.1
    att = t2("साइटवर")
    shots.append({"start": b[1], "end": b[2], "layers": [
        *heading("h-task", "आजचं काम", 110),
        img("phone", "phone_task", PX, PY, round(400 * PS), appear(0.2, PX, PY, d), "information", "Today's work on Sagar's phone"),
        text("ph-title", "आजचं काम", PX + 50, PY + 50, 44, "#ffffff", keys=appear(0.4, PX + 50, PY + 50, d, 0)),
        text("step-prev", "कालची पायरी — पूर्ण", PX + 60, PY + 200, 40, GREY, keys=appear(0.8, PX + 60, PY + 200, d), w=340),
        text("step-now", "आजची पायरी", PX + 70, PY + 350, 50, TEAL, keys=appear(t2("पुढचं"), PX + 70, PY + 350, d), w=330),
        img("pin", "pin", 680, 500, 120, appear(att, 680, 500, d), "information", "He is at the site"),
        text("att-t", "उपस्थिती", 820, 540, 52, keys=appear(att + 0.3, 820, 540, d)),
        img("att-tick", "tick", 1010, 520, 80, appear(t2("नोंदवतो"), 1010, 520, d, 0), "information", "Attendance recorded"),
        img("sagar-phone", "sagar_phone", 700, 900, 380, bob(d, 700, 900, 3, 0.8), "actor", "Sagar checks today's step on his phone"),
    ], "portrait": {"intent": "The task screen on the left shows yesterday done and today's step; attendance is marked at the top right; Sagar below it.",
                    "background_ids": [],
                    "regions": [region("screen", "information", ["phone", "ph-title", "step-prev", "step-now"], 100, 420, 500, 1000, "Yesterday's step and today's step"),
                                region("attend", "information", ["pin", "att-t", "att-tick"], 660, 480, 460, 220, "Attendance on arrival at the site"),
                                region("reader", "actor", ["sagar-phone"], 680, 890, 440, 775, "Sagar reading his phone")]}})

    # 3 · safety check before work, and a photo
    d = b[3] - b[2]
    t3 = lambda w: round(c_at(w, b[2]) - b[2], 3)
    gear = [("g_helmet", "हेल्मेट", "हेल्मेट", 110, 470), ("g_harness", "पट्टा", "पट्टा", 430, 470),
            ("g_barricade", "अडथळे", "अडथळे", 110, 800), ("g_scaffold", "मचान", "मचान", 430, 800)]
    lay = [*heading("h-safe", "आधी सुरक्षा", 110)]
    for i, (art, label, word, x, y) in enumerate(gear):
        at = t3(word) if i == 0 else round(t3("हेल्मेट") + 0.9 * i, 3)
        lay += [img(f"g{i}", art, x, y, 200, appear(at, x, y, d), "information", f"{label} checked"),
                text(f"g{i}-t", label, x + 20, y + 220, 46, keys=appear(at, x + 20, y + 220, d)),
                img(f"g{i}-ok", "tick", x + 190, y + 190, 70, appear(at + 0.5, x + 190, y + 190, d, 0), "information", f"{label}: OK")]
    photo = t3("फोटो")
    lay += [img("camera", "camera", 790, 520, 230, appear(photo - 0.2, 790, 520, d), "information", "A photo for the day's safety record"),
            img("sagar-photo", "sagar_photo", 720, 980, 360, sway(d, 720, 980, 4, 1.0, "x"), "actor", "Sagar checks each item and takes the photo")]
    shots.append({"start": b[2], "end": b[3], "layers": lay,
                  "portrait": {"intent": "Four safety items ticked one by one on the left; the camera and Sagar on the right.",
                               "background_ids": [],
                               "regions": [region("gear", "information", [l["id"] for l in lay if l["id"].startswith("g")], 100, 450, 600, 650,
                                                  "Helmet, harness, barricades and scaffold, each ticked"),
                                           region("photo", "information", ["camera"], 770, 500, 350, 260, "The safety photo"),
                                           region("sagar", "actor", ["sagar-photo"], 700, 970, 420, 695, "Sagar taking the photo")]}})

    # 4 · the door check must be shown to a second technician; Sagar finds it a chore
    d = b[4] - b[3]
    t4 = lambda w: round(c_at(w, b[3]) - b[3], 3)
    chore = t4("सागरला")
    shots.append({"start": b[3], "end": b[4], "layers": [
        *heading("h-second", "दुसरी नजर", 110),
        img("door", "phone_door", 500, 460, 230, appear(0.3, 500, 460, d), "information", "His photo of the lift door's safety check"),
        img("think", "thought", 90, 470, 380, appear(chore, 90, 470, d), "information", "Sagar thinks it is extra work"),
        text("think-t", "जास्तीचं काम…", 125, 540, 46, GREY, keys=appear(chore, 125, 540, d)),
        img("sagar-show", "sagar_show", 100, 900, 400, sway(d, 100, 900, 3, 1.1), "actor", "Sagar shows the photo, a little reluctantly"),
        img("tech2-look", "tech2_look", 700, 900, 400, bob(d, 700, 900, 3, 0.9), "actor", "A second technician looks at it"),
    ], "portrait": {"intent": "Sagar on the left holds out the door photo to a second technician on the right; his thought bubble says it is extra work.",
                    "background_ids": [],
                    "regions": [region("photo", "information", ["door", "think", "think-t"], 80, 450, 700, 440, "The door photo and Sagar's thought"),
                                region("pair", "actor", ["sagar-show", "tech2-look"], 100, 890, 1020, 775, "Sagar showing the photo to the second technician")]}})

    # 5 · the second look finds a small mistake
    d = b[5] - b[4]
    t5 = lambda w: round(c_at(w, b[4]) - b[4], 3)
    err = t5("छोटी")
    shots.append({"start": b[4], "end": b[5], "layers": [
        *heading("h-error", "छोटी चूक", 110),
        img("door2", "phone_door", 380, 440, 300, sway(d, 380, 440, 2, 1.4), "prop", "The door photo, enlarged"),
        img("ring", "ring", 560, 610, 140, appear(err, 560, 610, d, 0), "information", "The small mistake by the door lock"),
        text("fix-t", "आत्ताच दुरुस्त", 380, 1000, 60, TEAL, keys=appear(t5("आत्ताच"), 380, 1000, d)),
        img("tech2-point", "tech2_point", 730, 960, 360, sway(d, 730, 960, 5, 0.9, "x"), "actor", "The second technician points out the mistake"),
        img("sagar-look", "sagar_smile", 110, 1000, 340, bob(d, 110, 1000, 3, 0.9), "actor", "Sagar sees it too"),
    ], "portrait": {"intent": "The enlarged door photo with the mistake circled; the second technician points at it; Sagar on the left.",
                    "background_ids": [],
                    "regions": [region("photo", "information", ["door2", "ring", "fix-t"], 370, 420, 380, 680, "The circled mistake and 'fix it now'"),
                                region("people", "actor", ["tech2-point", "sagar-look"], 100, 950, 1020, 715, "The two technicians at the photo")]}})

    # 6 · Sagar understands: a second look is not distrust
    d = b[6] - b[5]
    t6 = lambda w: round(c_at(w, b[5]) - b[5], 3)
    shots.append({"start": b[5], "end": b[6], "layers": [
        *heading("h-learn", "सागरला समजतं", 100),
        img("card", "card_wide", 180, 460, 880, appear(0.2, 180, 460, d), "information", "What a second look really is"),
        text("l1", "दुसऱ्याची नजर", 230, 500, 56, keys=appear(t6("दुसऱ्याची"), 230, 500, d)),
        text("l2", "अविश्वास नाही", 600, 500, 52, GREY, keys=appear(t6("अविश्वास"), 600, 500, d)),
        text("l3", "सुरक्षिततेची दुसरी संधी", 230, 640, 64, TEAL, keys=appear(t6("ती"), 230, 640, d), w=780),
        img("sagar-smile", "sagar_smile", 110, 900, 400, sway(d, 110, 900, 4, 1.1, "x"), "actor", "Sagar smiles: he gets it"),
        img("tech2-smile", "tech2_smile", 700, 900, 400, bob(d, 700, 900, 3, 0.9), "actor", "The second technician smiles back"),
    ], "portrait": {"intent": "Both technicians smiling below a card that fills with Sagar's realisation.",
                    "background_ids": [],
                    "regions": [region("words", "information", ["card", "l1", "l2", "l3"], 170, 440, 950, 420, "A second look is a second chance at safety, not distrust"),
                                region("pair", "actor", ["sagar-smile", "tech2-smile"], 100, 890, 1020, 775, "Sagar and the second technician, both smiling")]}})

    # 7 · stopping work for a reason: rain, a short delivery; no blame
    d = b[7] - b[6]
    t7 = lambda w: round(c_at(w, b[6]) - b[6], 3)
    rain, short, req, blame = t7("पाऊस"), t7("किंवा"), t7("तर"), t7("त्याचा")
    shots.append({"start": b[6], "end": b[7], "layers": [
        *heading("h-stop", "कारणासह थांबा", 104),
        img("rain", "rain", 100, 470, 300, appear(rain, 100, 470, d), "information", "Rain"),
        img("short", "crate_short", 430, 500, 280, appear(short, 430, 500, d), "information", "A delivery short of a part"),
        img("stamp", "stamp_ring", 790, 470, 230, appear(req + 0.8, 790, 470, d), "information", "The stop request is approved"),
        text("stamp-t", "मंजूर", 845, 555, 54, GREEN, keys=appear(req + 0.8, 845, 555, d)),
        text("req-t", "थांबण्याची विनंती — कारणासह", 110, 820, 52, keys=appear(req, 110, 820, d), w=900),
        text("blame-t", "दोष त्याच्यावर नाही", 110, 950, 60, TEAL, keys=appear(blame, 110, 950, d), w=900),
        img("sagar-stop", "sagar_stop", 700, 1020, 360, sway(d, 700, 1020, 4, 1.0, "x"), "actor", "Sagar raises his hand to stop work, with the reason recorded"),
    ], "portrait": {"intent": "Rain and a short crate at the top, the approved stop request beside them; the two lines below; Sagar at the lower right.",
                    "background_ids": [],
                    "regions": [region("reasons", "information", ["rain", "short", "stamp", "stamp-t", "req-t", "blame-t"], 90, 450, 1030, 590,
                                       "Why work stops, that it is approved, and that he is not blamed"),
                                region("sagar", "actor", ["sagar-stop"], 680, 1010, 440, 655, "Sagar asking to stop work")]}})

    # 8 · what Sagar has understood
    d = b[8] - b[7]
    t8 = lambda w: round(c_at(w, b[7]) - b[7], 3)
    shots.append({"start": b[7], "end": b[8], "layers": [
        *heading("h-truth", "सागरला उमगलेलं", 96),
        img("summary", "card_summary", 90, 470, 640, appear(0.2, 90, 470, d), "information", "What he asks for, line by line"),
        text("tr-1", "स्पष्ट पायऱ्या", 140, 610, 60, TEAL, keys=appear(t8("स्पष्ट"), 140, 610, d), w=560),
        text("tr-2", "सुरक्षितता", 140, 770, 60, RUST, keys=appear(t8("सुरक्षितता"), 140, 770, d), w=560),
        text("tr-3", "मेहनतीचा हिशेब", 140, 930, 60, SLATE, keys=appear(t8("आणि"), 140, 930, d), w=560),
        img("sagar-end", "sagar_smile", 750, 920, 370, sway(d, 750, 920, 4, 1.2), "actor", "Sagar, steady and sure"),
    ], "portrait": {"intent": "The summary card on the left, written line by line; Sagar on the right.",
                    "background_ids": [],
                    "regions": [region("truth", "information", ["summary", "tr-1", "tr-2", "tr-3"], 90, 460, 660, 790, "Clear steps, safety and an account of his work"),
                                region("smile", "actor", ["sagar-end"], 740, 910, 380, 755, "Sagar stands calmly beside his summary")]}})

    sfx = [{"time": 0.3, "kind": "chime", "gain": 0.05},
           {"time": round(b[1] + t2("नोंदवतो"), 2), "kind": "tap", "gain": 0.05},
           {"time": round(b[2] + photo, 2), "kind": "tap", "gain": 0.06},
           {"time": round(b[4] + err, 2), "kind": "paper", "gain": 0.05},
           {"time": round(b[6] + req + 0.8, 2), "kind": "chime", "gain": 0.04}]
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
    S9.PROJ = PROJ                      # reuse scene 09's site ambience and morning score, written here
    S9.beds(total)
    project = {
        "version": 1, "style": "B2", "width": 720, "height": 1280, "fps": 30,
        "font": "fonts/Kalam-Bold.ttf",
        "voice": {"path": "narration.wav", "lead": 0, "tail": 0.3},
        "captions": cues, "shots": shots, "sfx": sfx,
        "ambience": [{"path": "amb_site.wav", "start": 0, "end": total, "gain": 0.045, "fadeIn": 0.5, "fadeOut": 0.8}],
        "music": {"path": "music.wav", "gain": 0.08},
        "portrait": {"safe_area": SAFE},
        "reference_review": REVIEW,
    }
    json.dump(project, open(os.path.join(PROJ, "project.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"project.json: {len(shots)} shots, {len(cues)} captions, {total} s")


if __name__ == "__main__":
    main()
