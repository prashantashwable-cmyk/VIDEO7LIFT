# -*- coding: utf-8 -*-
"""Write the stickman-video-director B2 manifest for scene 10 (Shekhar, supplier), 9:16, in Marathi.

usage: python3 film_stick/s10/build_project.py
Reads voice/manifest.json (marathi-voice) and art/*.png (make_art.py); writes project/ with narration,
fonts, ambience, music and project.json. Helpers come from scenes 06, 08 and 09.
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
    room = SA.room_tone(n) * 0.4 + SA.traffic(n) * 0.12
    st = np.stack([room, room * 0.97], axis=1) + SA.birds(n) * 0.2
    write_wav(os.path.join(PROJ, "amb_warehouse.wav"), st / (np.max(np.abs(st)) + 1e-9) * 0.7)
    # an original dawn score: tanpura under a slow plucked line on Lalit-like notes (S r G M M# d N)
    drone = SA.tanpura(n, sa=146.8)
    t = np.arange(n) / SR
    mel = np.zeros(n, np.float32)
    notes = [11, 12, 13, 16, 17, 18, 17, 16, 13, 12, 11, 8, 11, 12, 16, 17]
    k, pos = 0, 1.0
    while pos < total - 1.5:
        f = 293.7 * 2 ** ((notes[k % len(notes)] - 12) / 12)
        i0 = int(pos * SR)
        m = min(int(1.8 * SR), n - i0)
        tt = np.arange(m) / SR
        mel[i0:i0 + m] += (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 2.8)
        pos += 1.4 if k % 4 != 3 else 2.2
        k += 1
    mel /= np.max(np.abs(mel)) + 1e-9
    music = drone * 0.6 + mel * 0.4
    music *= np.minimum(1, t / 2.0) * np.minimum(1, (total - t) / 2.5)
    write_wav(os.path.join(PROJ, "music.wav"), np.stack([music, music * 0.96], axis=1) * 0.8)


def build(man, cues):
    L = {ln["id"]: ln for ln in man["lines"]}
    with wave.open(os.path.join(HERE, "voice", "voiceover.wav"), "rb") as w:
        total = math.floor((w.getnframes() / w.getframerate() + 0.3) * 1000) / 1000
    c_at = lambda txt, after=0.0: next(c["start"] for c in cues if txt in c["text"] and c["start"] >= after - 0.01)
    s = lambda lid, pad=0.25: round(L[lid]["start"] - pad, 3)
    b = [0, s("s10_02"), s("s10_03"), s("s10_05"), s("s10_06"), s("s10_07", 0.3), s("s10_08", 0.3), s("s10_09", 0.35), total]
    shots = []

    # 1 · dawn in the warehouse: checking, stamping, counting
    d = b[1] - b[0]
    t1 = lambda w: round(c_at(w, b[0]) - b[0], 3)
    hit = t1("शिक्के")
    shots.append({"start": b[0], "end": b[1], "layers": [
        img("warehouse", "warehouse_room", 0, 420, 1280),
        *heading("h-wh", "गोदाम", 110, "पहाट"),
        img("table", "table", 180, 1372, 360),
        img("box", "box_closed", 210, 1180, 300),
        img("tick-box", "tick", 420, 1120, 90, appear(t1("तपासणी"), 420, 1120, d, 0), "information", "The box has been checked"),
        img("mark", "stamp_mark", 260, 1290, 150, appear(hit + 0.15, 260, 1290, d, 0), "information", "The box gets its stamp"),
        img("shekhar", "shekhar_stamp", 480, 940, 400, [*[{"t": round(i * 0.6, 3), "x": 480 + (6 if i % 2 else 0), "y": 930 - (5 if i % 2 else 0)}
                                                           for i in range(int((hit - 0.3) / 0.6) + 1)],
                                                         {"t": hit - 0.2, "x": 480, "y": 930}, {"t": hit + 0.1, "x": 480, "y": 948},
                                                         {"t": hit + 0.5, "x": 480, "y": 936}, {"t": hit + 1.2, "x": 486, "y": 930}, {"t": d, "x": 480, "y": 936}],
            "actor", "Shekhar stamps the checked box"),
        img("count-card", "card_wide", 740, 1230, 360, appear(t1("मोजणी"), 740, 1230, d), "information", "The count is noted"),
        text("count", "मोजणी : १ २ ३", 775, 1275, 46, SLATE, keys=appear(t1("मोजणी"), 775, 1275, d)),
    ], "portrait": {"intent": "The warehouse at dawn; Shekhar stamps a box at the front while the count is noted.",
                    "background_ids": ["warehouse", "table", "box"],
                    "regions": [region("work", "actor", ["tick-box", "mark", "shekhar", "count-card", "count"], 200, 920, 920, 745,
                                       "Checking, stamping and counting one box")]}})

    # 2 · one mistake stops many people
    d = b[2] - b[1]
    t2 = lambda w: round(c_at(w, b[1]) - b[1], 3)
    shots.append({"start": b[1], "end": b[2], "layers": [
        *heading("h-err", "एक चूक", 110),
        img("tag", "tag", 120, 560, 260, appear(t2("चुकीचा"), 120, 560, d), "information", "A wrong serial number"),
        img("tag-x", "cross", 300, 540, 80, appear(t2("चुकीचा") + 0.4, 300, 540, d, 0), "information", "It is wrong"),
        img("short", "box_short", 430, 500, 300, appear(t2("कमी"), 430, 500, d), "information", "A part short in the crate"),
        img("arrow", "arrow", 740, 600, 90, appear(t2("म्हणजे"), 740, 600, d, 0), "information", "and so"),
        img("idle", "idle_workers", 830, 500, 290, appear(t2("म्हणजे") + 0.3, 830, 500, d), "information", "People at the site are left waiting"),
        text("stop-t", "अनेकांचं काम थांबतं", 160, 860, 64, RUST, keys=appear(t2("थांबतं") - 0.3, 160, 860, d), w=900),
        img("shekhar-worry", "shekhar_worry", 440, 1040, 360, sway(d, 440, 1040, 6, 1.1, "x"), "actor", "Shekhar knows what one slip costs"),
    ], "portrait": {"intent": "A wrong tag and a short crate lead to workers left waiting; Shekhar, worried, below.",
                    "background_ids": [],
                    "regions": [region("chain", "information", ["tag", "tag-x", "short", "arrow", "idle", "stop-t"], 100, 470, 1020, 500,
                                       "Wrong number, missing part, everyone waiting"),
                                region("worry", "actor", ["shekhar-worry"], 420, 1030, 400, 635, "Shekhar with his hand on his head")]}})

    # 3 · the order on his phone: how many, by when; he accepts and gives a dispatch date
    d = b[3] - b[2]
    t3 = lambda w: round(c_at(w, b[2]) - b[2], 3)
    acc = t3("स्वीकारतो")
    PX, PY, PS = 120, 450, 1.1
    shots.append({"start": b[2], "end": b[3], "layers": [
        *heading("h-order", "ऑर्डर", 110),
        img("phone", "phone_order", PX, PY, round(400 * PS), appear(0.2, PX, PY, d), "information", "Shekhar's own order, on his phone"),
        text("ph-title", "AIEC ऑर्डर", PX + 50, PY + 40, 46, "#ffffff", keys=appear(0.4, PX + 50, PY + 40, d, 0)),
        text("f-qty", "किती वस्तू?", PX + 60, PY + 250, 48, keys=appear(t3("किती"), PX + 60, PY + 250, d)),
        img("t-qty", "tick", PX + 330, PY + 236, 70, appear(t3("किती") + 0.5, PX + 330, PY + 236, d, 0), "information", "Quantity is clear"),
        text("f-date", "कधीपर्यंत?", PX + 60, PY + 380, 48, keys=appear(t3("कोणत्या"), PX + 60, PY + 380, d)),
        img("t-date", "tick", PX + 330, PY + 366, 70, appear(t3("कोणत्या") + 0.5, PX + 330, PY + 366, d, 0), "information", "Deadline is clear"),
        img("chip-ok", "chip_ok", PX + 50, PY + 560, 170, appear(acc - 0.6, PX + 50, PY + 560, d), "information", "Accept"),
        text("chip-ok-t", "स्वीकार", PX + 80, PY + 575, 44, GREEN, keys=appear(acc - 0.6, PX + 80, PY + 575, d)),
        img("chip-no", "chip_no", PX + 240, PY + 560, 170, appear(acc - 0.6, PX + 240, PY + 560, d), "information", "Or decline, with a reason"),
        text("chip-no-t", "नकार", PX + 285, PY + 575, 44, RUST, keys=appear(acc - 0.6, PX + 285, PY + 575, d)),
        img("t-acc", "tick", PX + 170, PY + 640, 80, appear(acc + 0.2, PX + 170, PY + 640, d, 0), "information", "He accepts"),
        img("cal", "calendar", 700, 500, 260, appear(t3("पाठवणीची"), 700, 500, d), "information", "The dispatch date he commits to"),
        text("cal-t", "पाठवणीची तारीख", 660, 790, 46, TEAL, keys=appear(t3("पाठवणीची"), 660, 790, d), w=440),
        img("shekhar-order", "shekhar_order", 720, 960, 380, bob(d, 720, 960, 3, 0.8), "actor", "Shekhar reads the order on his phone"),
    ], "portrait": {"intent": "The order screen on the left fills in as it is read; the dispatch date and Shekhar on the right.",
                    "background_ids": [],
                    "regions": [region("order", "information", ["phone", "ph-title", "f-qty", "t-qty", "f-date", "t-date", "chip-ok", "chip-ok-t", "chip-no", "chip-no-t", "t-acc"],
                                       100, 430, 500, 1000, "How many, by when, and his accept"),
                                region("date", "information", ["cal", "cal-t"], 640, 480, 480, 400, "The dispatch date"),
                                region("reader", "actor", ["shekhar-order"], 700, 950, 420, 715, "Shekhar holding his phone")]}})

    # 4 · the packing list: serial numbers, challan, seal, photo
    d = b[4] - b[3]
    t4 = lambda w: round(c_at(w, b[3]) - b[3], 3)
    rows = [("part_machine", "मशीन", "मशीन"), ("part_controller", "कंट्रोलर", "कंट्रोलर"), ("part_governor", "गव्हर्नर", "गव्हर्नरचे")]
    lay = [*heading("h-pack", "पॅकिंग यादी", 110)]
    for i, (art, label, word) in enumerate(rows):
        y = 480 + i * 200
        at = t4(word) if i == 0 else round(t4("मशीन") + 0.8 * i, 3)
        lay += [img(f"part{i}", art, 110, y, 170, appear(at, 110, y, d), "information", f"The {label} goes in"),
                text(f"part{i}-t", label, 300, y + 40, 50, keys=appear(at, 300, y + 40, d)),
                img(f"tag{i}", "tag", 480, y + 40, 130, appear(at + 0.4, 480, y + 40, d, 0), "information", f"Its serial number is noted")]
    chal, seal, photo = t4("चलन"), t4("शिक्का"), t4("फोटो")
    lay += [text("chal", "चलन", 720, 500, 54, keys=appear(chal, 720, 500, d)),
            img("t-chal", "tick", 900, 480, 80, appear(chal + 0.4, 900, 480, d, 0), "information", "Challan noted"),
            text("seal", "शिक्का", 720, 630, 54, keys=appear(seal, 720, 630, d)),
            img("t-seal", "tick", 900, 610, 80, appear(seal + 0.4, 900, 610, d, 0), "information", "Seal noted"),
            img("camera", "camera", 760, 760, 220, appear(photo - 0.2, 760, 760, d), "information", "A photo before dispatch"),
            img("shekhar-photo", "shekhar_photo", 700, 1055, 360, sway(d, 700, 1055, 4, 1.0, "x"), "actor", "Shekhar photographs the packed crate")]
    shots.append({"start": b[3], "end": b[4], "layers": lay,
                  "portrait": {"intent": "The three parts with their serial tags on the left; challan, seal and the photo on the right; Shekhar below.",
                               "background_ids": [],
                               "regions": [region("list", "information", [l["id"] for l in lay if l["id"].startswith(("part", "tag"))], 100, 460, 540, 620,
                                                  "Machine, controller and governor, each with its number"),
                                           region("docs", "information", ["chal", "t-chal", "seal", "t-seal", "camera"], 700, 470, 420, 520, "Challan, seal and photo"),
                                           region("photographer", "actor", ["shekhar-photo"], 680, 1045, 440, 620, "Shekhar taking the photo")]}})

    # 5 · at the site: Sagar finds a part missing
    d = b[5] - b[4]
    t5 = lambda w: round(c_at(w, b[4]) - b[4], 3)
    miss = t5("एका")
    shots.append({"start": b[4], "end": b[5], "layers": [
        *heading("h-site", "साइटवर", 110),
        img("crate", "box_short", 330, 520, 480, appear(0.2, 330, 520, d), "information", "The crate as it arrived"),
        img("ring", "ring", 620, 580, 170, appear(miss + 0.6, 620, 580, d, 0), "information", "One slot is empty"),
        text("miss-t", "एक भाग कमी", 360, 930, 62, RUST, keys=appear(miss + 0.6, 360, 930, d)),
        img("photo", "phone_crate", 880, 520, 200, appear(t5("फोटोसह"), 880, 520, d), "information", "The shortage is recorded with a photo"),
        img("sagar", "sagar_count", 120, 1000, 360, sway(d, 120, 1000, 5, 0.9, "x"), "actor", "Sagar counts what came in the crate"),
    ], "portrait": {"intent": "The crate in the middle with its empty slot circled; the photo on the right; Sagar counting at the lower left.",
                    "background_ids": [],
                    "regions": [region("short", "information", ["crate", "ring", "miss-t", "photo"], 320, 500, 800, 530, "The missing part, circled and photographed"),
                                region("counter", "actor", ["sagar"], 100, 990, 420, 675, "Sagar counting")]}})

    # 6 · Shekhar checks his records and resends the part
    d = b[6] - b[5]
    t6 = lambda w: round(c_at(w, b[5]) - b[5], 3)
    send = t6("भाग")
    shots.append({"start": b[5], "end": b[6], "layers": [
        *heading("h-resend", "चूक आमची", 110),
        img("card", "card_summary", 620, 460, 480, appear(0.2, 620, 460, d), "information", "His warehouse record"),
        text("card-t", "गोदामाची नोंद तपासली", 665, 560, 46, keys=appear(0.3, 665, 560, d), w=400),
        text("card-t2", "चूक आमच्या बाजूने", 665, 760, 50, RUST, keys=appear(0.9, 665, 760, d), w=400),
        img("van", "van", 520, 1150, 340, [{"t": send, "x": 520, "y": 1150, "alpha": 0}, {"t": send + 0.4, "x": 540, "y": 1150, "alpha": 1},
                                           {"t": d, "x": 760, "y": 1150, "alpha": 1}], "prop", "The missing part goes out the same day"),
        text("van-t", "भाग पुन्हा रवाना", 560, 1400, 52, TEAL, keys=appear(send + 0.5, 560, 1400, d)),
        img("shekhar-phone", "shekhar_phone", 130, 900, 400, sway(d, 130, 900, 3, 1.2), "actor", "Shekhar on the phone with his records"),
    ], "portrait": {"intent": "Shekhar on the phone at the left; his record on the right; the van leaves with the part.",
                    "background_ids": [],
                    "regions": [region("record", "information", ["card", "card-t", "card-t2", "van", "van-t"], 520, 460, 600, 1020, "His record and the resend"),
                                region("caller", "actor", ["shekhar-phone"], 110, 890, 420, 775, "Shekhar on the phone")]}})

    # 7 · no argument: one shared record
    d = b[7] - b[6]
    t7 = lambda w: round(c_at(w, b[6]) - b[6], 3)
    one = t7("एकच")
    rec = ["माल आला", "कोणी मोजला", "काय कमी", "भरपाई कधी"]
    lay = [*heading("h-one", "एकच नोंद", 110),
           img("b1", "bubble", 90, 460, 420, appear(0.1, 90, 460, d), "information", "The old argument: 'I sent it'"),
           text("b1-t", "मी दिला होता!", 130, 500, 46, keys=appear(0.1, 130, 500, d)),
           img("b2", "bubble_r", 640, 520, 420, appear(0.5, 640, 520, d), "information", "The old argument: 'you didn't count it'"),
           text("b2-t", "तुम्ही मोजला नाही!", 680, 560, 46, keys=appear(0.5, 680, 560, d)),
           img("x1", "cross", 240, 480, 110, appear(t7("वाद"), 240, 480, d, 0), "information", "No more of that"),
           img("x2", "cross", 800, 540, 110, appear(t7("वाद") + 0.2, 800, 540, d, 0), "information", "No more of that"),
           img("rec", "card_summary", 260, 800, 600, appear(one - 0.2, 260, 800, d), "information", "One record both sides can see")]
    for i, r in enumerate(rec):
        y = 900 + i * 110
        lay += [text(f"r{i}", r, 320, y, 48, keys=appear(one + i * 0.35, 320, y, d), w=380),
                img(f"rt{i}", "tick", 740, y - 10, 70, appear(one + i * 0.35 + 0.3, 740, y - 10, d, 0), "information", f"{r}: on record")]
    shots.append({"start": b[6], "end": b[7], "layers": lay,
                  "portrait": {"intent": "The two old accusations crossed out on top; the shared record fills in below.",
                               "background_ids": [],
                               "regions": [region("old", "information", ["b1", "b1-t", "b2", "b2-t", "x1", "x2"], 80, 440, 1040, 320, "The argument that no longer happens"),
                                           region("record", "information", [l["id"] for l in lay if l["id"].startswith(("rec", "r", "rt")) and l["id"] not in ("b1", "b2")],
                                                  250, 790, 620, 875, "Arrived, counted, short, made good")]}})

    # 8 · what Shekhar has understood
    d = b[8] - b[7]
    t8 = lambda w: round(c_at(w, b[7]) - b[7], 3)
    shots.append({"start": b[7], "end": b[8], "layers": [
        *heading("h-truth", "शेखरला उमगलेलं", 96),
        img("summary", "card_summary", 90, 470, 640, appear(0.2, 90, 470, d), "information", "Two responsibilities, side by side"),
        text("tr-1", "माझी जबाबदारी —", 140, 600, 50, keys=appear(t8("माझी"), 140, 600, d), w=560),
        text("tr-2", "योग्य माल", 160, 690, 64, TEAL, keys=appear(t8("माझी") + 0.6, 160, 690, d), w=540),
        text("tr-3", "तुमची जबाबदारी —", 140, 860, 50, keys=appear(t8("तुमची"), 140, 860, d), w=560),
        text("tr-4", "योग्य माहिती", 160, 950, 64, SLATE, keys=appear(t8("तुमची") + 0.6, 160, 950, d), w=540),
        img("shekhar-smile", "shekhar_smile", 750, 920, 370, sway(d, 750, 920, 4, 1.2), "actor", "Shekhar, clear about who owes what"),
    ], "portrait": {"intent": "The summary card on the left, written line by line; Shekhar on the right.",
                    "background_ids": [],
                    "regions": [region("truth", "information", ["summary", "tr-1", "tr-2", "tr-3", "tr-4"], 90, 460, 660, 790, "His two lines"),
                                region("smile", "actor", ["shekhar-smile"], 740, 910, 380, 755, "Shekhar stands calmly beside his summary")]}})

    sfx = [{"time": round(b[0] + hit + 0.1, 2), "kind": "tap", "gain": 0.07},
           {"time": round(b[2] + acc + 0.2, 2), "kind": "chime", "gain": 0.04},
           {"time": round(b[3] + photo, 2), "kind": "tap", "gain": 0.06},
           {"time": round(b[4] + miss + 0.6, 2), "kind": "paper", "gain": 0.05},
           {"time": round(b[6] + one, 2), "kind": "chime", "gain": 0.045}]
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
        "ambience": [{"path": "amb_warehouse.wav", "start": 0, "end": total, "gain": 0.045, "fadeIn": 0.5, "fadeOut": 0.8}],
        "music": {"path": "music.wav", "gain": 0.08},
        "portrait": {"safe_area": SAFE},
        "reference_review": REVIEW,
    }
    json.dump(project, open(os.path.join(PROJ, "project.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"project.json: {len(shots)} shots, {len(cues)} captions, {total} s")


if __name__ == "__main__":
    main()
