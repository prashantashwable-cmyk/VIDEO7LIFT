# -*- coding: utf-8 -*-
"""Chapter 07 — Accounts / AMC Billing (07:45–08:45). Blueprint: Sneha is buried in old files and overdue bills; then AMC expiry alerts, invoice generation, payment status and the collection dashboard."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FPS, PROOF, PILOT, bp, derived, duration, card, desc  # noqa: E402,F401

TOTAL_SECONDS = duration(7)          # 60.0
OUT_NAME = "AIEC_CH07_ACCOUNTS"
TITLE = "AIEC Elevator OS — प्रकरण 7: Accounts / AMC Billing"
ABSORB = "C07_SCREENS"
BEFORE, AFTER = desc(7, 0), desc(7, 1)
WHO = "CHAR_SNEHA"
LOOK = dict(plate="accounts_office", look_preset="day_office")

SHOTS = [
    card(7, "C07_CARD"),
    {"id": "C07_BEFORE_CU", "kind": "talk", "character": WHO, **LOOK, "min": 5.0, "lead": 0.6,
     "amb": "office", "music": "tension", "yaw": -14, "camera": {"dist_start": 1.35, "dist_end": 1.2, "side": 0.12, "look_drop": -0.13},
     "look": {"pitch": 13.0, "yaw": -4.0}, "expr": {"eyebrows-left-inner-up": 0.3, "eyebrows-right-inner-up": 0.3, "mouth-depression": 0.12},
     "lines": [derived("NARRATOR_M", "स्नेहा — अकाउंट्स. जुन्या फाईल्स, आणि थकबाकीची बिलं.", BEFORE, 7)]},
    {"id": "C07_OLDWAY", "kind": "ui", "min": 6.0, "lead": 0.0, "amb": "office", "music": "tension",
     "states": [("sn_0", 0)], "sfx": [(0.1, "ui_tick")], "lines": []},
    {"id": "C07_SCREENS", "kind": "ui", "min": 18.0, "lead": 1.0, "amb": "office", "music": "drive",
     "states": [("sn_1", 0), ("sn_2", 10.0), ("sn_3", 20.0)], "sfx": [(0.0, "whoosh"), (10.0, "ui_tick"), (20.0, "ui_tick")], "fade_in": 0.3, "fade_color": "white",
     "lines": [derived("NARRATOR_M", "AMC मुदत संपण्याचे अलर्ट, इनव्हॉइस, पेमेंट स्टेटस आणि वसुली — एका डॅशबोर्डवर.", AFTER, 7)]},
    {"id": "C07_LINE_CU", "kind": "talk", "character": WHO, **LOOK, "min": 8.0, "lead": 0.6,
     "amb": "office", "music": "hope", "yaw": 14, "camera": {"dist_start": 1.3, "dist_end": 1.08, "side": -0.12, "look_drop": -0.12},
     "expr": {"mouth-corner-puller": 0.12}, "lines": [bp(7, 1, 0, gap=0.4)]},
    {"id": "C07_PAYOFF", "kind": "ui", "min": 7.0, "lead": 0.0, "amb": "office", "music": "hope",
     "states": [("sn_4", 0)], "sfx": [(0.2, "success")], "fade_out": 0.5, "lines": []},
]
