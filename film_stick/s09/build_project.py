# -*- coding: utf-8 -*-
"""Write the stickman-video-director B2 manifest for scene 09 (Nilesh, quality inspector), 9:16, in Marathi.

usage: python3 film_stick/s09/build_project.py
Reads voice/manifest.json (marathi-voice) and art/*.png (make_art.py); writes project/ with narration,
fonts, ambience, music and project.json. Helpers come from scenes 06 and 08.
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


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, "..", rel))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


S8 = _load("s08_build", "s08/build_project.py")
captions, write_wav, img, text, sway = S8.captions, S8.write_wav, S8.img, S8.text, S8.sway
heading, appear, bob, region = S8.heading, S8.appear, S8.bob, S8.region
SR, SAFE = S8.SR, S8.SAFE
TEAL, RUST, SLATE, GREY, GREEN = S8.TEAL, S8.RUST, S8.SLATE, S8.GREY, "#5f7a3a"


def fade(t0, x, y, t1, dy=30):
    """In at t0, out at t1."""
    return [{"t": round(t0, 3), "x": x, "y": y + dy, "alpha": 0}, {"t": round(t0 + 0.4, 3), "x": x, "y": y, "alpha": 1},
            {"t": round(t1, 3), "x": x, "y": y, "alpha": 1}, {"t": round(t1 + 0.4, 3), "x": x, "y": y, "alpha": 0}]


def beds(total):
    n = int(total * SR)
    site = SA.room_tone(n) * 0.35 + SA.traffic(n) * 0.22
    st = np.stack([site, site * 0.97], axis=1) + SA.birds(n) * 0.25
    write_wav(os.path.join(PROJ, "amb_site.wav"), st / (np.max(np.abs(st)) + 1e-9) * 0.7)
    # an original morning score: tanpura under a slow plucked line on Bhairav notes (S r G M P d N)
    drone = SA.tanpura(n, sa=146.8)
    t = np.arange(n) / SR
    mel = np.zeros(n, np.float32)
    notes = [0, 1, 4, 5, 7, 8, 7, 5, 4, 1, 0, -1, 0, 4, 5, 4]
    k, pos = 0, 1.0
    while pos < total - 1.5:
        f = 293.7 * 2 ** (notes[k % len(notes)] / 12)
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
    b = [0, s("s09_02"), s("s09_03"), s("s09_04"), s("s09_05"), s("s09_06", 0.3), s("s09_08", 0.3), s("s09_09", 0.35), total]
    shots = []

    # 1 · Nilesh arrives at the lift shaft
    d = b[1] - b[0]
    shots.append({"start": b[0], "end": b[1], "layers": [
        img("site", "site_room", 0, 420, 1280),
        *heading("h-site", "लिफ्टची जागा", 110, "सकाळ"),
        img("nilesh-walk", "nilesh_walk", 760, 960, 400, [{"t": 0, "x": 760, "y": 960}, {"t": d * 0.7, "x": 620, "y": 960}, {"t": d, "x": 612, "y": 960}],
            "actor", "Nilesh walks up to the lift shaft with his clipboard"),
    ], "portrait": {"intent": "The bare shaft fills the frame; Nilesh walks in from the right and stops in front of it.",
                    "background_ids": ["site"],
                    "regions": [region("arrive", "actor", ["nilesh-walk"], 600, 940, 520, 725, "Nilesh's walk to the shaft and his stop beside it")]}})

    # 2 · what he is really thinking about
    d = b[2] - b[1]
    t2 = lambda w: round(c_at(w, b[1]) - b[1], 3)
    shots.append({"start": b[1], "end": b[2], "layers": [
        *heading("h-think", "तो विचार करतो", 100),
        img("people", "lift_people", 120, 500, 420, appear(t2("रोज"), 120, 500, d), "information", "A lift car full of the people who will ride it every day"),
        text("people-t", "रोज किती लोक?", 130, 950, 58, keys=appear(t2("रोज"), 130, 950, d)),
        img("warn", "warn", 700, 520, 300, appear(t2("माप"), 700, 520, d), "information", "One wrong measurement becomes a danger"),
        text("warn-t", "एक माप चुकलं तर?", 640, 830, 54, RUST, keys=appear(t2("माप"), 640, 830, d), w=470),
        img("nilesh-think", "nilesh_think", 420, 1060, 340, sway(d, 420, 1060, 6, 1.1, "x"), "actor", "Nilesh thinks it through"),
    ], "portrait": {"intent": "His two questions side by side, each with its picture; Nilesh thinking below them.",
                    "background_ids": [],
                    "regions": [region("questions", "information", ["people", "people-t", "warn", "warn-t"], 110, 470, 1010, 580,
                                       "The people who will ride it and the cost of a wrong measurement"),
                                region("thinker", "actor", ["nilesh-think"], 400, 1050, 380, 615, "Nilesh with his hand on his helmet, thinking")]}})

    # 3 · every measurement
    d = b[3] - b[2]
    t3 = lambda w: round(c_at(w, b[2]) - b[2], 3)
    X, Y, K = 380, 400, 520 / 600                    # where the shaft diagram sits, and its scale
    P = lambda cx, cy: (round(X + cx * K), round(Y + cy * K))
    wx, wy = P(110, 560)
    dx_, dy_ = P(110, 790)
    px, py = P(560, 930)
    hx, hy = P(560, 145)
    shots.append({"start": b[2], "end": b[3], "layers": [
        *heading("h-measure", "प्रत्येक माप", 110),
        img("shaft", "shaft", X, Y, 520, sway(d, X, Y, 3, 1.4), "prop", "The lift shaft in section: headroom on top, the pit below the floor"),
        img("dim-w", "dim_h", wx, wy, round(380 * K), appear(t3("रुंदी"), wx, wy, d, 0), "information", "Width across the shaft"),
        text("lab-w", "रुंदी", wx + 110, wy + 40, 50, RUST, keys=appear(t3("रुंदी"), wx + 110, wy + 40, d)),
        img("dim-d", "dim_d", dx_, dy_, 130, appear(t3("खोली"), dx_, dy_, d, 0), "information", "Depth into the shaft"),
        text("lab-d", "खोली", dx_ + 120, dy_ + 30, 50, RUST, keys=appear(t3("खोली"), dx_ + 120, dy_ + 30, d)),
        img("dim-p", "dim_v", px, py, 24, appear(t3("खड्डा"), px, py, d, 0), "information", "Pit depth below the floor"),
        text("lab-p", "खड्डा", px - 150, py + 40, 50, RUST, keys=appear(t3("खड्डा"), px - 150, py + 40, d)),
        img("dim-h", "dim_v", hx, hy, 28, appear(t3("वरची"), hx, hy, d, 0), "information", "Headroom above the top floor"),
        text("lab-h", "वरची जागा", hx - 240, hy + 50, 46, RUST, keys=appear(t3("वरची"), hx - 240, hy + 50, d)),
        img("nilesh-tape", "nilesh_tape", 100, 1190, 280, sway(d, 100, 1190, 5, 0.9, "x"), "actor", "Nilesh measures with his tape"),
    ], "portrait": {"intent": "The shaft diagram in the centre, each measurement drawn on it as it is named; Nilesh with his tape at the bottom left.",
                    "background_ids": [],
                    "regions": [region("diagram", "information", ["shaft", "dim-w", "lab-w", "dim-d", "lab-d", "dim-p", "lab-p", "dim-h", "lab-h"], 330, 380, 790, 1000,
                                       "The four measurements on the shaft"),
                                region("measurer", "actor", ["nilesh-tape"], 90, 1180, 420, 485, "Nilesh pulling out his tape measure")]}})

    # 4 · approve, or send back with the reason
    d = b[4] - b[3]
    t4 = lambda w: round(c_at(w, b[3]) - b[3], 3)
    ok, back = t4("मंजूर") - 0.6, t4("अपूर्ण")
    shots.append({"start": b[3], "end": b[4], "layers": [
        *heading("h-decide", "निर्णय", 110),
        img("card-ok", "card_wide", 100, 500, 480, appear(ok, 100, 500, d), "information", "Everything right: the next step is approved"),
        text("ok-t", "पुढचं पाऊल मंजूर", 140, 550, 48, GREEN, keys=appear(ok, 140, 550, d), w=400),
        img("tick-ok", "tick", 450, 610, 90, appear(ok + 0.5, 450, 610, d, 0), "information", "Approved"),
        img("card-back", "card_wide", 640, 500, 480, appear(back, 640, 500, d), "information", "Something incomplete: sent back with the reason"),
        text("back-t", "कारणासह परत", 680, 550, 48, RUST, keys=appear(back, 680, 550, d), w=400),
        img("arrow-back", "back_arrow", 960, 590, 110, appear(back + 0.5, 960, 590, d, 0), "information", "Returned"),
        img("nilesh-clip", "nilesh_clip", 440, 1000, 380, bob(d, 440, 1000, 4, 0.6), "actor", "Nilesh writes his decision on the clipboard"),
    ], "portrait": {"intent": "Two outcomes side by side, approve on the left and send back on the right; Nilesh writing below.",
                    "background_ids": [],
                    "regions": [region("outcomes", "information", ["card-ok", "ok-t", "tick-ok", "card-back", "back-t", "arrow-back"], 90, 480, 1030, 300,
                                       "Approved, or returned with the reason"),
                                region("writer", "actor", ["nilesh-clip"], 420, 980, 420, 685, "Nilesh writing on his clipboard")]}})

    # 5 · the earthing fault: stop the work
    d = b[5] - b[4]
    t5 = lambda w: round(c_at(w, b[4]) - b[4], 3)
    shots.append({"start": b[4], "end": b[5], "layers": [
        *heading("h-fault", "त्रुटी", 110),
        img("panel", "panel", 330, 460, 420, sway(d, 330, 460, 2, 1.5), "prop", "The electrical safety connection at the site"),
        img("ring", "ring", 450, 740, 180, [{"t": t5("त्रुटी"), "x": 450, "y": 740, "alpha": 0}, {"t": t5("त्रुटी") + 0.3, "x": 450, "y": 740, "alpha": 1},
                                            {"t": t5("त्रुटी") + 0.6, "x": 444, "y": 734, "alpha": 1}, {"t": d, "x": 450, "y": 740, "alpha": 1}],
            "information", "The fault in the earthing wire is circled"),
        text("panel-t", "विद्युत सुरक्षा जोडणी", 250, 1050, 52, keys=appear(0.4, 250, 1050, d), w=600),
        img("stop", "card_wide", 110, 1180, 560, appear(t5("थांबवतो"), 110, 1180, d), "information", "Work is stopped"),
        text("stop-t", "काम थांबवा", 170, 1260, 76, RUST, keys=appear(t5("थांबवतो"), 170, 1260, d)),
        img("nilesh-point", "nilesh_point", 760, 900, 330, sway(d, 760, 900, 5, 1.0, "x"), "actor", "Nilesh points at the fault"),
    ], "portrait": {"intent": "The panel with the circled fault on top; the stop card below it; Nilesh pointing from the right.",
                    "background_ids": [],
                    "regions": [region("fault", "information", ["panel", "ring", "panel-t", "stop", "stop-t"], 100, 440, 760, 1220,
                                       "The fault and the instruction to stop"),
                                region("pointer", "actor", ["nilesh-point"], 750, 890, 370, 775, "Nilesh pointing at the panel")]}})

    # 6 · Sagar is upset; Nilesh shows the photo and explains
    d = b[6] - b[5]
    t6 = lambda lid: round(L[lid]["start"] - b[5], 3)
    k7 = t6("s09_07")
    later = round(c_at("आज दुरुस्त", b[5]) - b[5], 3)
    shots.append({"start": b[5], "end": b[6], "layers": [
        *heading("h-talk", "सागर आणि निलेश", 96),
        img("bubble", "bubble", 80, 470, 520, fade(0.1, 80, 470, k7 + 0.3), "information", "Sagar: 'but the work was to finish today!'"),
        text("bubble-t", "आज काम पूर्ण करायचं होतं!", 120, 510, 44, keys=fade(0.1, 120, 510, k7 + 0.3), w=440),
        img("card6", "card_summary", 620, 450, 500, appear(k7, 620, 450, d), "information", "Nilesh's reason"),
        text("card6-a", "उद्या कुणाच्या जीवाशी खेळू शकते", 665, 540, 46, RUST, keys=appear(k7, 665, 540, d), w=410),
        text("card6-b", "आज दुरुस्त करू, मग पुढे जाऊ", 665, 760, 46, TEAL, keys=appear(later, 665, 760, d), w=410),
        img("photo", "phone_fault", 430, 860, 160, appear(k7 + 0.4, 430, 860, d), "information", "The photo of the fault on Nilesh's phone"),
        img("sagar-annoyed", "sagar_annoyed", 110, 880, 400, [{"t": 0, "x": 110, "y": 880, "alpha": 1}, {"t": 0.5, "x": 120, "y": 876}, {"t": 1.0, "x": 108, "y": 882},
                                                               {"t": later - 0.05, "x": 112, "y": 880, "alpha": 1}, {"t": later + 0.3, "x": 112, "y": 880, "alpha": 0}],
            "actor", "Sagar, upset that the job is held up"),
        img("sagar-ok", "sagar_ok", 112, 880, 400, [{"t": later - 0.05, "x": 112, "y": 880, "alpha": 0}, {"t": later + 0.3, "x": 112, "y": 880, "alpha": 1},
                                                    {"t": d, "x": 112, "y": 876, "alpha": 1}], "actor", "Sagar sees the photo and agrees"),
        img("nilesh-show", "nilesh_show", 700, 880, 400, sway(d, 700, 880, 3, 1.2), "actor", "Nilesh shows him the photo"),
    ], "portrait": {"intent": "Sagar on the left and Nilesh on the right, face to face; Sagar's bubble, then Nilesh's reason card and the photo between them.",
                    "background_ids": [],
                    "regions": [region("words", "information", ["bubble", "bubble-t", "card6", "card6-a", "card6-b", "photo"], 80, 430, 1040, 720,
                                       "What each of them says, and the photo"),
                                region("pair", "actor", ["sagar-annoyed", "sagar-ok", "nilesh-show"], 100, 870, 1020, 795,
                                       "Sagar upset, then agreeing, while Nilesh explains with the photo")]}})

    # 7 · the repair photo, the re-check, the record
    d = b[7] - b[6]
    t7 = lambda w: round(c_at(w, b[6]) - b[6], 3)
    CX, CY = 100, 460
    rows = ["मापं", "खड्डा", "विद्युत जोडणी", "फोटो"]
    lay = [*heading("h-recheck", "पुन्हा तपासणी", 100),
           img("checklist", "checklist", CX, CY, 760, appear(0.1, CX, CY, d), "information", "The inspection list: yes, no, not applicable")]
    for j, hdr in enumerate(("हो", "नाही", "लागू नाही")):
        lay.append(text(f"hdr{j}", hdr, CX + (362, 470, 585)[j], CY + 80, 38, SLATE, keys=appear(0.3, CX + (362, 470, 585)[j], CY + 80, d)))
    for i, r in enumerate(rows):
        lay.append(text(f"row{i}", r, CX + 40, CY + 185 + i * 120, 44, keys=appear(0.4 + i * 0.15, CX + 40, CY + 185 + i * 120, d), w=310))
        if i != 2:
            lay.append(img(f"tick{i}", "tick", CX + 362, CY + 172 + i * 120, 66, appear(0.8 + i * 0.15, CX + 362, CY + 172 + i * 120, d, 0),
                           "information", f"{r}: yes"))
    fix = t7("पुन्हा")
    lay += [img("cross2", "cross", CX + 472, CY + 412, 62, fade(0.6, CX + 472, CY + 412, fix, 0), "information", "Earthing: no, until it is repaired"),
            img("tick2", "tick", CX + 362, CY + 412, 66, appear(fix + 0.3, CX + 362, CY + 412, d, 0), "information", "Earthing: yes, after the repair"),
            img("photo-fixed", "phone_fixed", 900, 520, 200, appear(t7("फोटो") - 0.2, 900, 520, d), "information", "The repair photo"),
            text("done", "नोंद पूर्ण", 150, 1230, 60, TEAL, keys=appear(t7("नोंद"), 150, 1230, d)),
            img("nilesh-check", "nilesh_clip", 760, 1060, 330, bob(d, 760, 1060, 4, 0.6), "actor", "Nilesh re-checks and signs off")]
    shots.append({"start": b[6], "end": b[7], "layers": lay,
                  "portrait": {"intent": "The checklist on the left with the earthing row turning from no to yes; the repair photo and Nilesh on the right.",
                               "background_ids": [],
                               "regions": [region("list", "information", [l["id"] for l in lay if not l["id"].startswith(("h-", "nilesh"))], 90, 440, 1030, 880,
                                                  "The checklist, the repair photo and the completed record"),
                                           region("checker", "actor", ["nilesh-check"], 740, 1050, 380, 615, "Nilesh with his clipboard")]}})

    # 8 · what Nilesh has understood
    d = b[8] - b[7]
    t8 = lambda w: round(c_at(w, b[7]) - b[7], 3)
    shots.append({"start": b[7], "end": b[8], "layers": [
        *heading("h-truth", "निलेशला उमगलेलं", 96),
        img("summary", "card_summary", 90, 470, 640, appear(0.2, 90, 470, d), "information", "His rule, written line by line"),
        text("tr-1", "फक्त हो म्हणणं — नाही", 140, 600, 52, GREY, keys=appear(t8("हो"), 140, 600, d), w=560),
        text("tr-2", "योग्य ते योग्य", 140, 760, 62, GREEN, keys=appear(t8("योग्य"), 140, 760, d), w=560),
        text("tr-3", "अपूर्ण ते अपूर्ण", 140, 920, 62, RUST, keys=appear(t8("अपूर्ण"), 140, 920, d), w=560),
        img("nilesh-smile", "nilesh_smile", 750, 920, 370, sway(d, 750, 920, 4, 1.2), "actor", "Nilesh, at ease with the right call"),
    ], "portrait": {"intent": "The summary card on the left, written line by line; Nilesh on the right.",
                    "background_ids": [],
                    "regions": [region("truth", "information", ["summary", "tr-1", "tr-2", "tr-3"], 90, 460, 660, 790, "His three lines"),
                                region("smile", "actor", ["nilesh-smile"], 740, 910, 380, 755, "Nilesh stands calmly beside his summary")]}})

    sfx = [{"time": round(b[2] + t3("रुंदी"), 2), "kind": "tap", "gain": 0.05},
           {"time": round(b[2] + t3("खड्डा"), 2), "kind": "tap", "gain": 0.05},
           {"time": round(b[3] + ok + 0.5, 2), "kind": "chime", "gain": 0.04},
           {"time": round(b[3] + back, 2), "kind": "paper", "gain": 0.05},
           {"time": round(b[4] + t5("थांबवतो"), 2), "kind": "tap", "gain": 0.07},
           {"time": round(b[6] + fix + 0.3, 2), "kind": "chime", "gain": 0.045}]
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
        "ambience": [{"path": "amb_site.wav", "start": 0, "end": total, "gain": 0.045, "fadeIn": 0.5, "fadeOut": 0.8}],
        "music": {"path": "music.wav", "gain": 0.08},
        "portrait": {"safe_area": SAFE},
        "reference_review": S8_REVIEW,
    }
    json.dump(project, open(os.path.join(PROJ, "project.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"project.json: {len(shots)} shots, {len(cues)} captions, {total} s")


S8_REVIEW = {"author_id": "claude-code", "capability": {
    "mode": "sample_target", "environment": "Claude Code cloud container, CPU only, no image-generation tool",
    "limitations": ["Artwork drawn with a Python ink kit (b2ink.py), not an image model",
                    "Marathi narration from free edge-tts voices (marathi-voice skill); captions aligned per line, split at measured pauses",
                    "Music and ambience synthesised locally (original, no licence needed)"]}}

if __name__ == "__main__":
    main()
