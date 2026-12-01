# -*- coding: utf-8 -*-
"""Write the stickman-video-director B2 manifest for scene 13 (Rohit, administrator), 9:16, in Marathi.

usage: python3 film_stick/s13/build_project.py
Reads voice/manifest.json (marathi-voice) and art/*.png (make_art.py); writes project/ with narration,
fonts, ambience, music and project.json. Helpers come from scene 09; the office ambience and score from scene 08.
"""
import importlib.util
import json
import math
import os
import shutil
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(HERE, "project")


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, "..", rel))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


S9 = _load("s09_build", "s09/build_project.py")
S8 = S9.S8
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
    b = [0, s("s13_03"), s("s13_05"), s("s13_06"), s("s13_07", 0.35), total]
    shots = []

    # 1 · four phones at once
    d = b[1] - b[0]
    t1 = lambda w: round(c_at(w, b[0]) - b[0], 3)
    callers = [("ग्राहक", "ग्राहक", 100), ("पुरवठादार", "पुरवठादार", 360), ("तंत्रज्ञ", "तंत्रज्ञ", 640), ("हिशेब", "हिशेब", 890)]
    lay = [img("office", "office_room", 0, 420, 1280),
           *heading("h-phones", "एकाच वेळी चार फोन", 92, "दुपार")]
    for i, (label, word, x) in enumerate(callers):
        ring = round(0.4 + i * 0.5, 3)
        y = 480 if i in (1, 2) else 530
        lay += [img(f"ph{i}", "phone_ring", x, y, 170, [{"t": ring, "x": x, "y": y + 20, "alpha": 0}, {"t": ring + 0.3, "x": x, "y": y, "alpha": 1},
                                                       {"t": ring + 0.6, "x": x + 6, "y": y}, {"t": ring + 0.9, "x": x, "y": y},
                                                       {"t": ring + 1.2, "x": x + 6, "y": y}, {"t": d, "x": x, "y": y, "alpha": 1}],
                    "prop", f"The {label} line rings"),
                text(f"ph{i}-t", label, x + 10, y + 170, 42, keys=appear(t1(word), x + 10, y + 170, d))]
    lay.append(img("rohit-busy", "rohit_desk_busy", 190, 890, 900, bob(d, 190, 890, 4, 0.4), "actor", "Rohit at his desk, pulled four ways at once"))
    shots.append({"start": b[0], "end": b[1], "layers": lay,
                  "portrait": {"intent": "Four phones ring in a row across the top, each labelled with who is calling; Rohit at his desk below.",
                               "background_ids": ["office"],
                               "regions": [region("phones", "information", [l["id"] for l in lay if l["id"].startswith("ph")], 90, 460, 1030, 330,
                                                  "Customer, supplier, technician and accounts, all calling at once"),
                                           region("desk", "actor", ["rohit-busy"], 190, 880, 900, 790, "Rohit at his desk with the list on his screen")]}})

    # 2 · one list, the most serious work on top
    d = b[2] - b[1]
    t2 = lambda w: round(c_at(w, b[1]) - b[1], 3)
    rows = [("bar_red", "माल — तारीख बदलली", RUST), ("bar_amber", "साइटवर अडथळा", None),
            ("bar_amber", "बिल मंजुरी", None), ("bar_green", "नवीन कर्मचारी — कागदपत्रं", None)]
    lay = [*heading("h-list", "एकच यादी", 110),
           img("list", "card_summary", 90, 460, 640, appear(0.2, 90, 460, d), "information", "The office's one list of work needing attention"),
           text("list-t", "लक्ष द्यायची कामं", 140, 520, 46, keys=appear(0.4, 140, 520, d))]
    top = t2("सर्वांत")
    for i, (bar, label, col) in enumerate(rows):
        y = 640 + i * 120
        at = top if i == 0 else round(0.9 + i * 0.3, 3)
        lay += [img(f"bar{i}", bar, 120, y - 10, 24, appear(at, 120, y - 10, d, 0), "information", f"Priority of: {label}"),
                text(f"row{i}", label, 165, y, 40, col or "#2b2620", keys=appear(at, 165, y, d), w=520)]
    for j, (label, word) in enumerate((("किती दिवस?", "किती"), ("कोणाकडे?", "कोणाकडे"), ("पुढची आठवण", "आठवण"))):
        y = 480 + j * 150
        at = t2(word) if word != "आठवण" else round(t2("कोणाकडे") + 1.6, 3)
        lay += [img(f"chip{j}", "chip", 760, y, 340, appear(at, 760, y, d), "information", f"For the top item: {label}"),
                text(f"chip{j}-t", label, 790, y + 30, 44, TEAL, keys=appear(at, 790, y + 30, d), w=280)]
    lay.append(img("rohit-point", "rohit_point", 760, 980, 340, sway(d, 760, 980, 4, 1.0, "x"), "actor", "Rohit points at the top of the list"))
    shots.append({"start": b[1], "end": b[2], "layers": lay,
                  "portrait": {"intent": "The priority list on the left with the most serious item on top; for that item, how long, with whom and the next reminder on the right; Rohit below.",
                               "background_ids": [],
                               "regions": [region("list", "information", [l["id"] for l in lay if l["id"].startswith(("list", "bar", "row"))], 80, 440, 660, 800,
                                                  "The list ordered by how serious each item is"),
                                           region("chips", "information", [l["id"] for l in lay if l["id"].startswith("chip")], 750, 460, 370, 470,
                                                  "How long, with whom, and who to remind next"),
                                           region("rohit", "actor", ["rohit-point"], 740, 970, 380, 695, "Rohit pointing up at the list")]}})

    # 3 · a supplier delay, handled by telling each person what they need
    d = b[3] - b[2]
    t3 = lambda w: round(c_at(w, b[2]) - b[2], 3)
    people = [("vijay_mini", "विजय — कळवलं", "विजयला", 470), ("shekhar_mini", "शेखर — नवी तारीख", "शेखरकडून", 820), ("vinayak_mini", "विनायक — कारण", "विनायकला", 1170)]
    lay = [*heading("h-delay", "उशीराची बातमी", 104),
           img("van", "van_late", 100, 470, 320, appear(0.2, 100, 470, d), "information", "The supplier's delivery will be late"),
           img("rohit-phone", "rohit_phone", 120, 880, 380, sway(d, 120, 880, 3, 1.1), "actor", "Rohit makes the calls")]
    for i, (art, label, word, y) in enumerate(people):
        at = t3(word)
        lay += [img(f"p{i}", art, 900, y, 210, appear(at, 900, y, d), "actor", f"{label}"),
                text(f"p{i}-t", label, 560, y + 130, 42, TEAL, keys=appear(at, 560, y + 130, d), w=330)]
    shots.append({"start": b[2], "end": b[3], "layers": lay,
                  "portrait": {"intent": "The late van at the top left, Rohit on the phone below it; on the right, Vijay, Shekhar and Vinayak each get what they need, one after another.",
                               "background_ids": [],
                               "regions": [region("news", "information", ["van"], 90, 450, 360, 290, "News that the delivery is late"),
                                           region("caller", "actor", ["rohit-phone"], 100, 870, 420, 795, "Rohit on the phone"),
                                           region("relay", "actor", [l["id"] for l in lay if l["id"].startswith("p") and l["id"] != "rohit-phone"], 550, 450, 570, 1215,
                                                  "Vijay is told, Shekhar gives a new date, Vinayak hears the reason")]}})

    # 4 · paused, with a reason, is not "late"
    d = b[4] - b[3]
    t4 = lambda w: round(c_at(w, b[3]) - b[3], 3)
    not_late = t4("उगाच")
    shots.append({"start": b[3], "end": b[4], "layers": [
        *heading("h-paused", "थांबलेलं, उशीर नाही", 92),
        img("tag-a", "tag_amber", 110, 500, 600, appear(0.3, 110, 500, d), "information", "Paused, with the reason recorded"),
        img("pause", "pause", 160, 540, 110, appear(0.6, 160, 540, d, 0), "information", "Paused"),
        text("tag-a-t", "थांबलेलं — कारणासह", 290, 560, 50, keys=appear(0.6, 290, 560, d), w=400),
        img("tag-r", "tag_red", 110, 800, 600, appear(not_late - 0.3, 110, 800, d), "information", "It is not shown as late"),
        text("tag-r-t", "उशीर", 300, 860, 60, RUST, keys=appear(not_late - 0.3, 300, 860, d)),
        img("x", "cross", 560, 830, 120, appear(not_late + 0.4, 560, 830, d, 0), "information", "Not late"),
        img("rohit-point2", "rohit_point", 760, 940, 340, sway(d, 760, 940, 4, 1.0, "x"), "actor", "Rohit records the pause and its reason"),
    ], "portrait": {"intent": "Two tags: 'paused, with reason' on top, and 'late' crossed out below; Rohit at the lower right.",
                    "background_ids": [],
                    "regions": [region("tags", "information", ["tag-a", "pause", "tag-a-t", "tag-r", "tag-r-t", "x"], 100, 480, 640, 540,
                                       "Paused for a reason is recorded as paused, never as late"),
                                region("rohit", "actor", ["rohit-point2"], 740, 930, 380, 735, "Rohit pointing at the tags")]}})

    # 5 · what Rohit has understood
    d = b[5] - b[4]
    t5 = lambda w: round(c_at(w, b[4]) - b[4], 3)
    shots.append({"start": b[4], "end": b[5], "layers": [
        *heading("h-truth", "रोहितला उमगलेलं", 96),
        img("summary", "card_summary", 90, 470, 640, appear(0.2, 90, 470, d), "information", "What matters in his office"),
        text("tr-1", "कोण किती व्यस्त — नाही", 140, 600, 50, GREY, keys=appear(t5("कोण"), 140, 600, d), w=560),
        text("tr-2", "काय पूर्ण झालं", 140, 760, 62, TEAL, keys=appear(t5("पूर्ण"), 140, 760, d), w=560),
        text("tr-3", "काय कुठे थांबलं", 140, 920, 62, RUST, keys=appear(t5("आणि"), 140, 920, d), w=560),
        img("rohit-smile", "rohit_smile", 750, 920, 370, sway(d, 750, 920, 4, 1.2), "actor", "Rohit, calm with a clear picture"),
    ], "portrait": {"intent": "The summary card on the left, written line by line; Rohit on the right.",
                    "background_ids": [],
                    "regions": [region("truth", "information", ["summary", "tr-1", "tr-2", "tr-3"], 90, 460, 660, 790, "Not who is busy, but what is done and what is stuck where"),
                                region("smile", "actor", ["rohit-smile"], 740, 910, 380, 755, "Rohit stands calmly beside his summary")]}})

    sfx = [{"time": round(0.4 + i * 0.5 + 0.2, 2), "kind": "jingle", "gain": 0.035} for i in range(4)]
    sfx += [{"time": round(b[1] + top, 2), "kind": "tap", "gain": 0.05},
            {"time": round(b[2] + t3("विजयला"), 2), "kind": "tap", "gain": 0.04},
            {"time": round(b[3] + not_late + 0.4, 2), "kind": "paper", "gain": 0.05},
            {"time": round(b[4] + t5("पूर्ण"), 2), "kind": "chime", "gain": 0.04}]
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
    S8.PROJ = PROJ                      # scene 08's office ambience and Yaman score, written here
    S8.beds(total)
    project = {
        "version": 1, "style": "B2", "width": 720, "height": 1280, "fps": 30,
        "font": "fonts/Kalam-Bold.ttf",
        "voice": {"path": "narration.wav", "lead": 0, "tail": 0.3},
        "captions": cues, "shots": shots, "sfx": sfx,
        "ambience": [{"path": "amb_office.wav", "start": 0, "end": total, "gain": 0.045, "fadeIn": 0.5, "fadeOut": 0.8}],
        "music": {"path": "music.wav", "gain": 0.08},
        "portrait": {"safe_area": SAFE},
        "reference_review": REVIEW,
    }
    json.dump(project, open(os.path.join(PROJ, "project.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"project.json: {len(shots)} shots, {len(cues)} captions, {total} s")


if __name__ == "__main__":
    main()
