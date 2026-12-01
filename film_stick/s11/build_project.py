# -*- coding: utf-8 -*-
"""Write the stickman-video-director B2 manifest for scene 11 (Vijay Kadam, licensed partner company), 9:16, in Marathi.

usage: python3 film_stick/s11/build_project.py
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
    room = SA.room_tone(n) * 0.35 + SA.ceiling_fan(n) * 0.2 + SA.traffic(n) * 0.15
    write_wav(os.path.join(PROJ, "amb_office.wav"), np.stack([room, room * 0.97], axis=1) / (np.max(np.abs(room)) + 1e-9) * 0.7)
    # an original score: tanpura under a slow plucked line on Bilawal notes (S R G M P D N), bright morning
    drone = SA.tanpura(n, sa=146.8)
    t = np.arange(n) / SR
    mel = np.zeros(n, np.float32)
    notes = [0, 2, 4, 5, 7, 9, 11, 12, 11, 9, 7, 4, 5, 4, 2, 0]
    k, pos = 0, 1.0
    while pos < total - 1.5:
        f = 293.7 * 2 ** (notes[k % len(notes)] / 12)
        i0 = int(pos * SR)
        m = min(int(1.8 * SR), n - i0)
        tt = np.arange(m) / SR
        mel[i0:i0 + m] += (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 2.8)
        pos += 1.3 if k % 4 != 3 else 2.1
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
    b = [0, s("s11_02"), s("s11_03"), s("s11_05"), s("s11_06"), s("s11_08", 0.35), total]
    shots = []

    # 1 · a licensed company with experienced people
    d = b[1] - b[0]
    t1 = lambda w: round(c_at(w, b[0]) - b[0], 3)
    shots.append({"start": b[0], "end": b[1], "layers": [
        img("office", "office_kadam", 0, 420, 1280),
        *heading("h-kadam", "कदम लिफ्ट सर्व्हिसेस", 84, "सकाळ"),
        text("lic-t", "परवाना", 830, 600, 60, RUST, keys=appear(t1("परवाना"), 830, 600, d)),
        img("team", "team3", 90, 1215, 520, appear(t1("अनुभवी"), 90, 1215, d), "information", "His experienced technicians"),
        img("vijay", "vijay_licence", 560, 960, 400, sway(d, 560, 960, 5, 1.0, "x"), "actor", "Vijay points proudly at the company licence"),
    ], "portrait": {"intent": "The office with the framed licence; Vijay points at it; his team stands at the lower left.",
                    "background_ids": ["office"],
                    "regions": [region("lic", "information", ["lic-t"], 800, 580, 320, 120, "The word licence written over the framed certificate on the wall"),
                                region("people", "actor", ["team", "vijay"], 100, 940, 1020, 725, "Vijay points at the licence while his experienced team waits at the counter")]}})

    # 2 · the small company's two questions
    d = b[2] - b[1]
    t2 = lambda w: round(c_at(w, b[1]) - b[1], 3)
    shots.append({"start": b[1], "end": b[2], "layers": [
        *heading("h-q", "छोट्या कंपनीचा प्रश्न", 90),
        img("bq1", "bubble", 90, 500, 440, appear(t2("नवं"), 90, 500, d), "information", "Where will the next job come from?"),
        text("bq1-t", "नवं काम कुठून?", 130, 545, 52, keys=appear(t2("नवं"), 130, 545, d)),
        img("bq2", "bubble_r", 640, 640, 440, appear(t2("बिल"), 640, 640, d), "information", "Where is the bill stuck?"),
        text("bq2-t", "बिल कुठे अडकलं?", 680, 685, 52, RUST, keys=appear(t2("बिल"), 680, 685, d)),
        img("vijay-think", "vijay_think", 430, 1000, 360, sway(d, 430, 1000, 6, 1.1, "x"), "actor", "Vijay worries about work and payment"),
    ], "portrait": {"intent": "Two question bubbles above; Vijay thinking below them.",
                    "background_ids": [],
                    "regions": [region("qs", "information", ["bq1", "bq1-t", "bq2", "bq2-t"], 80, 480, 1040, 420, "Where the next job will come from, and where the bill is stuck"),
                                region("thinker", "actor", ["vijay-think"], 410, 990, 400, 675, "Vijay with his hand on his head")]}})

    # 3 · the opportunity: what he sees now, and what only unlocks once he gets the job
    d = b[3] - b[2]
    t3 = lambda w: round(c_at(w, b[2]) - b[2], 3)
    PX, PY, PS = 120, 440, 1.1
    fields = [("भाग", "भाग"), ("मजले", "मजले"), ("सुरुवात", "सुरुवात"), ("मोबदला", "मोबदला")]
    unlock = t3("मिळाल्यावरच")
    lay = [*heading("h-opp", "कामाची संधी", 110),
           img("phone", "phone_opp", PX, PY, round(400 * PS), appear(0.2, PX, PY, d), "information", "The job opportunity on Vijay's phone"),
           text("ph-title", "कामाची संधी", PX + 50, PY + 50, 42, "#ffffff", keys=appear(0.4, PX + 50, PY + 50, d, 0))]
    for i, (label, word) in enumerate(fields):
        y = PY + 170 + i * 85
        lay += [text(f"f{i}", label, PX + 60, y, 46, keys=appear(t3(word), PX + 60, y, d)),
                img(f"t{i}", "tick", PX + 320, y - 10, 66, appear(t3(word) + 0.4, PX + 320, y - 10, d, 0), "information", f"{label} is shown")]
    lay += [text("hidden-t", "ग्राहकाची माहिती", PX + 50, PY + 560, 38, SLATE, keys=appear(t3("ग्राहकाचं"), PX + 50, PY + 560, d)),
            img("lock-c", "lock_closed", PX + 330, PY + 600, 90, fade(t3("ग्राहकाचं"), PX + 330, PY + 600, unlock + 0.6, 0), "information",
                "Customer name, address and phone stay locked"),
            img("lock-o", "lock_open", PX + 330, PY + 600, 90, appear(unlock + 0.6, PX + 330, PY + 600, d, 0), "information",
                "They open only once the job is his"),
            text("unlock-t", "काम मिळाल्यावर", 660, 560, 50, TEAL, keys=appear(unlock + 0.6, 660, 560, d), w=440),
            img("vijay-phone", "vijay_phone", 700, 900, 380, bob(d, 700, 900, 3, 0.8), "actor", "Vijay reads the opportunity")]
    shots.append({"start": b[2], "end": b[3], "layers": lay,
                  "portrait": {"intent": "The opportunity screen on the left fills in field by field; the customer details stay locked until the job is his; Vijay reads on the right.",
                               "background_ids": [],
                               "regions": [region("screen", "information", [l["id"] for l in lay if not l["id"].startswith(("h-", "vijay", "unlock"))], 100, 420, 500, 1000,
                                                  "What he can see now and what stays locked"),
                                           region("unlock", "information", ["unlock-t"], 640, 540, 480, 120, "The customer details unlock only after the company gets the job"),
                                           region("reader", "actor", ["vijay-phone"], 680, 890, 440, 775, "Vijay stands reading the job opportunity on his phone")]}})

    # 4 · picking the team: Sagar leads, two helpers, papers checked
    d = b[4] - b[3]
    t4 = lambda w: round(c_at(w, b[3]) - b[3], 3)
    lead, helpers, docs = t4("सागर"), t4("सोबत"), t4("कागदपत्रं")
    shots.append({"start": b[3], "end": b[4], "layers": [
        *heading("h-team", "पथक", 110),
        img("vijay-choose", "vijay_choose", 90, 940, 380, sway(d, 90, 940, 4, 1.1, "x"), "actor", "Vijay picks his team"),
        img("sagar", "sagar_lead", 460, 980, 300, appear(lead - 0.2, 460, 980, d), "actor", "Sagar, the team lead"),
        img("badge", "badge", 560, 1010, 90, appear(lead + 0.3, 560, 1010, d, 0), "information", "He leads the team"),
        text("lead-t", "प्रमुख", 480, 930, 48, TEAL, keys=appear(lead + 0.3, 480, 930, d)),
        img("helper-a", "helper_a", 690, 1010, 260, appear(helpers, 690, 1010, d), "actor", "First helper"),
        img("helper-b", "helper_b", 860, 1010, 260, appear(helpers + 0.3, 860, 1010, d), "actor", "Second helper"),
        text("help-t", "मदतनीस", 760, 1040, 46, SLATE, keys=appear(helpers + 0.3, 760, 1040, d)),
        img("doc1", "doc_ok", 120, 480, 120, appear(docs, 120, 480, d), "information", "Papers checked"),
        img("doc2", "doc_ok", 250, 480, 120, appear(docs + 0.2, 250, 480, d), "information", "Papers checked"),
        img("doc3", "doc_ok", 380, 480, 120, appear(docs + 0.4, 380, 480, d), "information", "Papers checked"),
        text("docs-t", "कागदपत्रं तपासलेली", 530, 540, 50, TEAL, keys=appear(docs + 0.2, 530, 540, d), w=560),
    ], "portrait": {"intent": "Checked papers along the top; Vijay on the left choosing Sagar as lead and two helpers beside him.",
                    "background_ids": [],
                    "regions": [region("docs", "information", ["doc1", "doc2", "doc3", "docs-t"], 100, 460, 1020, 260, "Everyone's papers checked"),
                                region("crew", "actor", ["vijay-choose", "sagar", "badge", "lead-t", "helper-a", "helper-b", "help-t"], 80, 740, 1040, 925,
                                       "Vijay, Sagar as lead and two helpers")]}})

    # 5 · the weekly account, then the money flow
    d = b[5] - b[4]
    t5 = lambda w: round(c_at(w, b[4]) - b[4], 3)
    every, flow = t5("प्रत्येक"), round(L["s11_07"]["start"] - b[4], 3)
    lay = [*heading("h-acc", "हिशेब", 110),
           img("sheet", "card_summary", 90, 460, 560, appear(0.2, 90, 460, d), "information", "The company's weekly account"),
           text("sheet-t", "आठवड्याचा हिशेब", 140, 520, 50, keys=appear(0.4, 140, 520, d), w=480)]
    for i in range(3):
        y = 650 + i * 110
        lay += [text(f"row{i}", f"नोंद {'१२३'[i]}", 150, y, 46, keys=appear(0.8 + i * 0.25, 150, y, d)),
                img(f"rt{i}", "tick", 480, y - 10, 66, appear(every + i * 0.35, 480, y - 10, d, 0), "information", "Vijay checks each entry")]
    lay += [img("vijay-check", "vijay_check", 720, 480, 340, sway(d, 720, 480, 4, 1.0, "x"), "actor", "Vijay goes through each entry"),
            img("aiec", "icon_aiec", 100, 1200, 190, appear(flow, 100, 1200, d), "information", "AIEC pays the company"),
            text("aiec-t", "AIEC", 150, 1410, 46, keys=appear(flow, 150, 1410, d)),
            img("ar1", "arrow", 310, 1270, 110, appear(flow + 0.3, 310, 1270, d, 0), "information", "money to the company"),
            img("company", "icon_company", 450, 1200, 190, appear(flow + 0.5, 450, 1200, d), "information", "The partner company"),
            text("company-t", "कंपनी", 495, 1410, 46, keys=appear(flow + 0.5, 495, 1410, d)),
            img("ar2", "arrow", 660, 1270, 110, appear(flow + 1.6, 660, 1270, d, 0), "information", "money to the technicians"),
            img("techs", "icon_techs", 800, 1200, 190, appear(flow + 1.8, 800, 1200, d), "information", "The company pays its technicians"),
            text("techs-t", "तंत्रज्ञ", 840, 1410, 46, keys=appear(flow + 1.8, 840, 1410, d)),
            img("coin", "coin", 180, 1150, 70, [{"t": flow + 0.4, "x": 180, "y": 1150, "alpha": 0}, {"t": flow + 0.6, "x": 180, "y": 1150, "alpha": 1},
                                               {"t": flow + 1.5, "x": 520, "y": 1150, "alpha": 1}, {"t": flow + 2.4, "x": 870, "y": 1150, "alpha": 1},
                                               {"t": d, "x": 870, "y": 1150, "alpha": 1}], "prop", "The payment travels AIEC to company to technicians")]
    shots.append({"start": b[4], "end": b[5], "layers": lay,
                  "portrait": {"intent": "The weekly account on the left being ticked, Vijay checking on the right; below, the payment path from AIEC to the company to the technicians.",
                               "background_ids": [],
                               "regions": [region("sheet", "information", ["sheet", "sheet-t"] + [l["id"] for l in lay if l["id"].startswith(("row", "rt"))], 80, 440, 590, 690,
                                                  "The weekly account, entry by entry"),
                                           region("checker", "actor", ["vijay-check"], 700, 470, 420, 600, "Vijay reads through the weekly account with the ledger in his hands"),
                                           region("flow", "information", ["aiec", "aiec-t", "ar1", "company", "company-t", "ar2", "techs", "techs-t", "coin"], 90, 1130, 1030, 535,
                                                  "The payment travels from AIEC to the company and then to its technicians")]}})

    # 6 · Vijay to Sagar
    d = b[6] - b[5]
    t6 = lambda w: round(c_at(w, b[5]) - b[5], 3)
    shots.append({"start": b[5], "end": b[6], "layers": [
        *heading("h-talk", "विजय सागरला म्हणतो", 90),
        img("card", "card_wide", 200, 460, 860, appear(0.2, 200, 460, d), "information", "What the company stands for now"),
        text("c1", "फक्त काम मागत नाही", 250, 510, 48, GREY, keys=appear(t6("आपली"), 250, 510, d), w=760),
        text("c2", "पात्रता", 260, 640, 64, TEAL, keys=appear(t6("पात्रता"), 260, 640, d)),
        text("c3", "हिशेब", 700, 640, 64, TEAL, keys=appear(t6("आणि"), 700, 640, d)),
        img("vijay-talk", "vijay_talk", 110, 900, 400, sway(d, 110, 900, 4, 1.1, "x"), "actor", "Vijay tells Sagar what has changed"),
        img("sagar-listen", "sagar_listen", 700, 900, 400, bob(d, 700, 900, 3, 0.9), "actor", "Sagar listens, smiling"),
    ], "portrait": {"intent": "Vijay and Sagar face to face; the card above them fills in with his words.",
                    "background_ids": [],
                    "regions": [region("words", "information", ["card", "c1", "c2", "c3"], 190, 440, 930, 420, "The card fills with what the company now stands for: qualification and keeping account"),
                                region("pair", "actor", ["vijay-talk", "sagar-listen"], 100, 890, 1020, 775, "Vijay explains to Sagar, who listens and smiles")]}})

    sfx = [{"time": round(b[2] + unlock + 0.6, 2), "kind": "chime", "gain": 0.04},
           {"time": round(b[3] + lead + 0.3, 2), "kind": "tap", "gain": 0.05},
           {"time": round(b[4] + flow + 0.6, 2), "kind": "paper", "gain": 0.05},
           {"time": round(b[5] + t6("पात्रता"), 2), "kind": "chime", "gain": 0.04}]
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
        "ambience": [{"path": "amb_office.wav", "start": 0, "end": total, "gain": 0.045, "fadeIn": 0.5, "fadeOut": 0.8}],
        "music": {"path": "music.wav", "gain": 0.08},
        "portrait": {"safe_area": SAFE},
        "reference_review": REVIEW,
    }
    json.dump(project, open(os.path.join(PROJ, "project.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"project.json: {len(shots)} shots, {len(cues)} captions, {total} s")


if __name__ == "__main__":
    main()
