# -*- coding: utf-8 -*-
"""Write the stickman-video-director B2 manifest for scene 08 (Kavita, accounts), 9:16, in Marathi.

usage: python3 film_stick/s08/build_project.py
Reads voice/manifest.json (marathi-voice) and art/*.png (make_art.py); writes project/ with narration,
fonts, ambience, music and project.json. Caption, layer and region helpers come from scene 06.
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

_spec = importlib.util.spec_from_file_location("s06_build", os.path.join(HERE, "..", "s06", "build_project.py"))
S6 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S6)
captions, write_wav, img, text, sway, pop = S6.captions, S6.write_wav, S6.img, S6.text, S6.sway, S6.pop
STAGE_BOTTOM = 1665          # caption band starts at 1693.96 on the design plane; regions stay above it


def region(id_, role, ids, x, y, w, h, intent):
    return S6.region(id_, role, ids, x, y, w, min(h, STAGE_BOTTOM - y), intent)
SR, SAFE = S6.SR, S6.SAFE
TEAL, RUST, SLATE, GREY = "#3f807e", "#b5523b", "#4f6d8a", "#8c8273"


def heading(id_, s, size=110, sub=None):
    out = [text(id_, s, 110, 230, size, keys=[{"t": 0, "x": 110, "y": 250, "alpha": 0}, {"t": 0.4, "x": 110, "y": 230, "alpha": 1}])]
    if sub:
        out.append(text(id_ + "-sub", sub, 115, 380, 60, "#7a4b2a", False, [{"t": 0.5, "x": 115, "y": 380, "alpha": 0}, {"t": 1.0, "x": 115, "y": 380, "alpha": 1}]))
    return out


def appear(t, x, y, d, dy=30):
    """Fade/rise in at t, then hold (with a tiny drift) to the end of the shot."""
    return [{"t": max(0, round(t, 3)), "x": x, "y": y + dy, "alpha": 0}, {"t": round(t + 0.4, 3), "x": x, "y": y, "alpha": 1},
            {"t": round(d, 3), "x": x, "y": y - 6, "alpha": 1}]


def bob(d, x, y, amp=4, every=0.45):
    return sway(d, x, y, amp, every)


def beds(total):
    n = int(total * SR)
    room = SA.room_tone(n) * 0.35 + SA.ceiling_fan(n) * 0.25 + SA.traffic(n) * 0.08
    write_wav(os.path.join(PROJ, "amb_office.wav"), np.stack([room, room * 0.97], axis=1) / (np.max(np.abs(room)) + 1e-9) * 0.7)
    # an original score: tanpura under a slow plucked line on Yaman notes (S R G M# P D N)
    drone = SA.tanpura(n, sa=146.8)
    t = np.arange(n) / SR
    mel = np.zeros(n, np.float32)
    notes = [11, 14, 16, 18, 16, 14, 12, 11, 7, 9, 11, 12, 11, 9, 7, 4]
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
        total = math.floor((w.getnframes() / w.getframerate() + 0.3) * 1000) / 1000      # never past voice + tail
    c_at = lambda txt, after=0.0: next(c["start"] for c in cues if txt in c["text"] and c["start"] >= after - 0.01)
    s = lambda lid, pad=0.25: round(L[lid]["start"] - pad, 3)
    b = [0, s("s08_03"), s("s08_04"), s("s08_05"), s("s08_06"), s("s08_07", 0.3), s("s08_10", 0.35), total]
    shots = []

    # 1 · the language of money: three kinds of "I paid"
    d = b[1] - b[0]
    t1 = lambda w: round(c_at(w, b[0]) - b[0], 3)
    shots.append({"start": b[0], "end": b[1], "layers": [
        img("office", "office_room", 0, 420, 1280),
        *heading("h-acc", "हिशेब विभाग", 110, "दुपार"),
        img("kavita-desk", "kavita_desk", 150, 880, 900, bob(d, 150, 880), "actor", "Kavita types, reading the bank statement on her screen"),
        img("bubble", "bubble", 80, 520, 420, appear(t1("मी"), 80, 520, d), "information", "Someone says 'I sent it'"),
        text("bubble-t", "मी पाठवले!", 130, 560, 60, keys=appear(t1("मी"), 130, 560, d)),
        img("shot", "phone_screenshot", 560, 470, 190, appear(t1("स्क्रीनशॉट"), 560, 470, d), "information", "Someone shows a payment screenshot"),
        img("slip", "slip", 770, 650, 340, appear(t1("व्यवहार"), 770, 650, d), "information", "Someone reads out a transaction number"),
        text("slip-t", "व्यवहार क्र.", 810, 700, 50, keys=appear(t1("व्यवहार"), 810, 700, d)),
    ], "portrait": {"intent": "Heading on top; the three kinds of 'I paid' pop up above Kavita at her desk.",
                    "background_ids": ["office"],
                    "regions": [region("claims", "information", ["bubble", "bubble-t", "shot", "slip", "slip-t"], 80, 460, 1040, 420,
                                       "Bubble, screenshot and slip, left to right, as each is named"),
                                region("desk", "actor", ["kavita-desk"], 150, 880, 900, 790, "Kavita at her desk with the statement on screen")]}})

    # 2 · the one question: did the money land?
    d = b[2] - b[1]
    t2 = lambda w: round(c_at(w, b[1]) - b[1], 3)
    q = t2("रक्कम")
    coins = []
    for i, x0 in enumerate((200, 330, 460)):
        coins.append(img(f"coin{i}", "coin", x0, 300, 90, [{"t": round(0.2 + i * 0.3, 3), "x": x0, "y": 300, "alpha": 0},
                                                          {"t": round(0.6 + i * 0.3, 3), "x": x0, "y": 420, "alpha": 1},
                                                          {"t": round(1.4 + i * 0.3, 3), "x": 330, "y": 640, "alpha": 1},
                                                          {"t": round(1.7 + i * 0.3, 3), "x": 330, "y": 660, "alpha": 0}],
                         "prop", "Money heads for the bank"))
    shots.append({"start": b[1], "end": b[2], "layers": [
        *heading("h-q", "एकच प्रश्न", 110),
        img("bank", "bank", 120, 560, 440, sway(d, 120, 560, 4, 1.3), "prop", "The company's bank account"),
        *coins,
        img("q-card", "card_wide", 110, 1080, 620, appear(q - 0.2, 110, 1080, d), "information", "Kavita's only question"),
        text("q-t", "खात्यात प्रत्यक्ष जमा?", 160, 1150, 62, RUST, keys=appear(q - 0.2, 160, 1150, d), w=540),
        img("kavita-ask", "kavita_point_left", 720, 760, 380, sway(d, 720, 760, 6, 1.1, "x"), "actor", "Kavita points at the bank: has it really arrived?"),
    ], "portrait": {"intent": "The bank on the left with coins going in; Kavita on the right pointing at it; her question below the bank.",
                    "background_ids": [],
                    "regions": [region("bank-q", "information", ["bank", "coin0", "coin1", "coin2", "q-card", "q-t"], 100, 290, 660, 1080,
                                       "Money going into the bank and the question under it"),
                                region("ask", "actor", ["kavita-ask"], 720, 760, 400, 660, "Kavita points across at the bank, asking whether the money has really arrived")]}})

    # 3 · matching: the token message against the bank record
    d = b[3] - b[2]
    t3 = lambda w: round(c_at(w, b[2]) - b[2], 3)
    shots.append({"start": b[2], "end": b[3], "layers": [
        *heading("h-match", "जुळवणी", 110),
        img("msg", "msg_card", 80, 470, 520, appear(0.3, 80, 470, d), "information", "Vinayak's 'token paid' message arrives"),
        text("msg-t", "टोकन भरलं", 230, 520, 54, keys=appear(0.3, 230, 520, d)),
        text("msg-from", "— विनायक", 250, 600, 44, SLATE, False, keys=appear(0.5, 250, 600, d)),
        img("statement", "statement", 640, 460, 470, appear(t3("बँकेची"), 640, 460, d), "information", "The bank statement, with the matching row"),
        text("st-t", "बँकेची नोंद", 700, 512, 40, "#ffffff", keys=appear(t3("बँकेची"), 700, 512, d, 0)),
        img("arrow", "arrow", 520, 700, 120, appear(t3("रक्कम") + 0.3, 520, 700, d, 0), "information", "Message and bank row are compared"),
        text("m-amt", "रक्कम", 130, 820, 64, keys=appear(t3("रक्कम"), 130, 820, d)),
        img("tick-amt", "tick", 340, 800, 90, appear(t3("रक्कम") + 0.6, 340, 800, d, 0), "information", "The amount matches"),
        text("m-ref", "संदर्भ", 130, 940, 64, keys=appear(t3("संदर्भ"), 130, 940, d)),
        img("tick-ref", "tick", 340, 920, 90, appear(t3("संदर्भ") + 0.6, 340, 920, d, 0), "information", "The reference matches"),
        img("kavita-desk2", "kavita_desk", 160, 1130, 620, bob(d, 160, 1130), "actor", "Kavita checks the statement line by line"),
    ], "portrait": {"intent": "Message top left, bank statement top right, the two ticks between; Kavita at her desk below.",
                    "background_ids": [],
                    "regions": [region("match", "information", ["msg", "msg-t", "msg-from", "statement", "st-t", "arrow", "m-amt", "tick-amt", "m-ref", "tick-ref"],
                                       80, 460, 1040, 620, "What is compared, and both ticks"),
                                region("desk2", "actor", ["kavita-desk2"], 160, 1080, 640, 590, "Kavita at her desk typing while she compares the message with the statement")]}})

    # 4 · confirmed — but the one who records does not approve
    d = b[4] - b[3]
    t4 = lambda w: round(c_at(w, b[3]) - b[3], 3)
    own = t4("पण")
    shots.append({"start": b[3], "end": b[4], "layers": [
        *heading("h-ok", "खात्री", 110),
        img("statement2", "statement", 330, 400, 380, sway(d, 330, 400, 3, 1.4), "prop", "The matched bank row"),
        img("stamp", "stamp_ring", 470, 520, 260, [{"t": 0.4, "x": 470, "y": 440, "alpha": 0}, {"t": 0.8, "x": 470, "y": 520, "alpha": 1},
                                                   {"t": d, "x": 470, "y": 520, "alpha": 1}], "information", "Kavita stamps the payment as confirmed"),
        text("stamp-t", "खात्री", 530, 610, 64, RUST, keys=[{"t": 0.4, "x": 530, "y": 530, "alpha": 0}, {"t": 0.8, "x": 530, "y": 610, "alpha": 1},
                                                           {"t": d, "x": 530, "y": 610, "alpha": 1}]),
        img("divider", "divider", 620, 960, 30, appear(own, 620, 960, d, 0), "information", "Recording and approving are kept apart"),
        text("lab-rec", "नोंद : कविता", 120, 960, 54, TEAL, keys=appear(own, 120, 960, d)),
        img("kavita-rec", "kavita_point", 150, 1040, 360, appear(own, 150, 1040, d, 0), "actor", "Kavita records the payment"),
        text("lab-app", "मंजुरी : दुसरी व्यक्ती", 680, 960, 50, SLATE, keys=appear(own + 0.6, 680, 960, d), w=440),
        img("approver", "approver", 720, 1040, 360, appear(own + 0.6, 720, 1040, d, 0), "actor", "A different person approves it"),
    ], "portrait": {"intent": "The stamped statement on top; below it, Kavita (records) and a colleague (approves), split by a dashed line.",
                    "background_ids": [],
                    "regions": [region("stamp", "information", ["statement2", "stamp", "stamp-t"], 320, 390, 480, 520, "The matched bank row gets Kavita's confirmation stamp"),
                                region("split", "actor", ["divider", "lab-rec", "kavita-rec", "lab-app", "approver"], 100, 890, 1020, 800,
                                       "Kavita records the payment on one side of the line; a different colleague approves it on the other")]}})

    # 5 · no verified money, no next step
    d = b[5] - b[4]
    t5 = lambda w: round(c_at(w, b[4]) - b[4], 3)
    lock = t5("तर")
    xs = (80, 440, 800)
    cards = []
    for i, (x, label) in enumerate(zip(xs, ("टोकन", "माल", "अंतिम हप्ता"))):
        cards.append(img(f"step{i}", "step_card", x, 760, 280, appear(0.2 + i * 0.35, x, 760, d), "information", f"Stage: {label}"))
        cards.append(text(f"step{i}-t", label, x + 30, 810, 46, keys=appear(0.2 + i * 0.35, x + 30, 810, d), w=230))
    shots.append({"start": b[4], "end": b[5], "layers": [
        *heading("h-next", "पुढचं पाऊल", 110),
        *cards,
        img("ar1", "arrow", 360, 820, 80, appear(0.5, 360, 820, d, 0), "information", "The stages follow one another"),
        img("ar2", "arrow", 720, 820, 80, appear(0.85, 720, 820, d, 0), "information", "The stages follow one another"),
        text("pending", "पडताळणी बाकी", 110, 960, 52, RUST, keys=appear(t5("पडताळला"), 110, 960, d)),
        img("lock", "lock_closed", 500, 520, 160, [{"t": lock, "x": 500, "y": 400, "alpha": 0}, {"t": lock + 0.35, "x": 500, "y": 540, "alpha": 1},
                                                  {"t": lock + 0.5, "x": 500, "y": 520, "alpha": 1}, {"t": d, "x": 500, "y": 520, "alpha": 1}],
            "information", "The next stage stays locked until the money is verified"),
        img("kavita-think", "kavita_desk_puzzled", 250, 1080, 700, bob(d, 250, 1080), "actor", "Kavita waits for the money to show in the bank"),
    ], "portrait": {"intent": "Three stage cards in a row; a lock drops on the next one; Kavita at her desk below.",
                    "background_ids": [],
                    "regions": [region("steps", "information", [l["id"] for l in cards] + ["ar1", "ar2", "pending", "lock"], 80, 390, 1040, 710,
                                       "Stages, the lock and the pending note"),
                                region("think", "actor", ["kavita-think"], 250, 1100, 700, 590, "Kavita at her desk, waiting until the payment shows in the bank")]}})

    # 6 · the angry call, the calm answer, the money shows up
    d = b[6] - b[5]
    t6 = lambda lid: round(L[lid]["start"] - b[5], 3)
    k8, k9 = t6("s08_08"), t6("s08_09")
    fade_out = lambda t0, x, y, t1: [{"t": round(t0, 3), "x": x, "y": y + 30, "alpha": 0}, {"t": round(t0 + 0.4, 3), "x": x, "y": y, "alpha": 1},
                                     {"t": round(t1, 3), "x": x, "y": y, "alpha": 1}, {"t": round(t1 + 0.4, 3), "x": x, "y": y, "alpha": 0}]
    shots.append({"start": b[5], "end": b[6], "layers": [
        *heading("h-call", "फोनवर", 110),
        img("divider2", "divider", 620, 760, 30),
        img("cust-angry", "customer_angry", 120, 860, 400, [{"t": 0, "x": 120, "y": 860, "alpha": 1}, {"t": 0.5, "x": 132, "y": 856}, {"t": 1.0, "x": 118, "y": 862},
                                                             {"t": 1.5, "x": 130, "y": 856}, {"t": k9 - 0.05, "x": 124, "y": 860, "alpha": 1},
                                                             {"t": k9 + 0.3, "x": 124, "y": 860, "alpha": 0}], "actor", "The customer, angry, on the phone"),
        img("cust-calm", "customer_calm", 124, 860, 400, [{"t": k9 - 0.05, "x": 124, "y": 860, "alpha": 0}, {"t": k9 + 0.3, "x": 124, "y": 860, "alpha": 1},
                                                          {"t": d, "x": 124, "y": 856, "alpha": 1}], "actor", "The money shows up; he calms down"),
        img("kav-phone", "kavita_phone", 720, 860, 400, sway(d, 720, 860, 3, 1.2), "actor", "Kavita answers calmly"),
        img("bubble2", "bubble", 60, 470, 520, fade_out(0.1, 60, 470, k8), "information", "'I sent the money! Why has work stopped?'"),
        text("bubble2-t", "मी पैसे पाठवलेत!", 100, 515, 54, keys=fade_out(0.1, 100, 515, k8)),
        img("shot2", "phone_screenshot", 200, 440, 170, fade_out(k8 + 0.2, 200, 440, k9), "information", "His screenshot"),
        img("cross", "cross", 250, 540, 100, fade_out(k8 + 1.2, 250, 540, k9), "information", "A screenshot is not the final proof"),
        img("card6", "card_wide", 580, 470, 520, appear(k8 + 0.2, 580, 470, d), "information", "Kavita's answer, then the result"),
        text("card6-a", "स्क्रीनशॉट अंतिम पुरावा नाही", 620, 520, 46, RUST, keys=fade_out(k8 + 0.2, 620, 520, k9), w=440),
        text("card6-b", "पैसे खात्यात जमा", 620, 520, 52, TEAL, keys=appear(k9 + 0.3, 620, 520, d), w=440),
        img("tick6", "tick", 960, 600, 100, appear(k9 + 0.6, 960, 600, d, 0), "information", "Received and recorded"),
        text("done", "नोंद पूर्ण", 760, 1580, 54, TEAL, keys=appear(t6("s08_09") + 2.6, 760, 1580, d, 20)),
    ], "portrait": {"intent": "Customer left, Kavita right, a dashed line between; his bubble, then her answer card, then the money shows up.",
                    "background_ids": ["divider2"],
                    "regions": [region("talk", "information", ["bubble2", "bubble2-t", "shot2", "cross", "card6", "card6-a", "card6-b", "tick6"], 80, 430, 1040, 420,
                                       "What each side says, then the result"),
                                region("callers", "actor", ["cust-angry", "cust-calm", "kav-phone", "done"], 100, 860, 1020, 810, "The angry customer on the left and calm Kavita on the right, each on the phone; he calms once the money shows")]}})

    # 7 · what Kavita has understood
    d = b[7] - b[6]
    t7 = lambda w: round(c_at(w, b[6]) - b[6], 3)
    shots.append({"start": b[6], "end": b[7], "layers": [
        *heading("h-truth", "कविताला उमगलेलं", 96),
        img("summary", "card_summary", 90, 470, 640, appear(0.2, 90, 470, d), "information", "The two different things, side by side"),
        text("tr-1", "पैसे आले — ऐकलं", 140, 600, 56, GREY, keys=appear(t7("पैसे"), 140, 600, d), w=560),
        text("tr-2", "पैसे खात्यात — खात्री", 140, 760, 56, TEAL, keys=appear(t7("खात्री"), 140, 760, d), w=560),
        img("tick7", "tick", 600, 860, 100, appear(t7("खात्री") + 0.5, 600, 860, d, 0), "information", "Only the second one counts"),
        text("tr-3", "दोन वेगळ्या गोष्टी", 140, 1010, 62, RUST, keys=appear(t7("दोन"), 140, 1010, d), w=560),
        img("kavita-smile", "kavita_smile", 740, 920, 380, sway(d, 740, 920, 4, 1.2), "actor", "Kavita, sure of her numbers"),
    ], "portrait": {"intent": "The summary card on the left, written line by line; Kavita smiling on the right.",
                    "background_ids": [],
                    "regions": [region("truth", "information", ["summary", "tr-1", "tr-2", "tick7", "tr-3"], 90, 460, 660, 790, "The two lines and the conclusion"),
                                region("smile", "actor", ["kavita-smile"], 740, 920, 380, 750, "Kavita stands smiling beside her summary, sure of what she has checked")]}})

    sfx = [{"time": round(c_at("मी", 0), 2), "kind": "paper", "gain": 0.05},
           {"time": round(c_at("स्क्रीनशॉट", 0), 2), "kind": "tap", "gain": 0.05},
           {"time": round(c_at("व्यवहार", 0), 2), "kind": "paper", "gain": 0.05},
           {"time": round(b[2] + 0.4, 2), "kind": "chime", "gain": 0.04},
           {"time": round(b[3] + 0.8, 2), "kind": "tap", "gain": 0.07},
           {"time": round(b[4] + lock + 0.35, 2), "kind": "tap", "gain": 0.06},
           {"time": round(b[5] + k9 + 0.6, 2), "kind": "chime", "gain": 0.045}]
    for sh in shots:                       # the scene heading gets its own native region at the top
        heads = [l["id"] for l in sh["layers"] if l["id"].startswith("h-")]
        if heads:
            sh["portrait"]["regions"].insert(0, region("heading", "information", heads, 100, 200, 1020, 260,
                                                       "The handwritten scene heading, read first, inside the top safe margin"))
    for sh in shots:                       # layers that arrive later exist from their first visible key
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
        "reference_review": {"author_id": "claude-code", "capability": {
            "mode": "sample_target", "environment": "Claude Code cloud container, CPU only, no image-generation tool",
            "limitations": ["Artwork drawn with a Python ink kit (b2ink.py), not an image model",
                            "Marathi narration from free edge-tts voices (marathi-voice skill); captions aligned per line, split at measured pauses",
                            "Music and ambience synthesised locally (original, no licence needed)"]}},
    }
    json.dump(project, open(os.path.join(PROJ, "project.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"project.json: {len(shots)} shots, {len(cues)} captions, {total} s")


if __name__ == "__main__":
    main()
