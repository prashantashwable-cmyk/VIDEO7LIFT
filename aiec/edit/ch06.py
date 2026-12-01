# -*- coding: utf-8 -*-
"""Chapter 06 — Inventory Manager (06:45–07:45). Blueprint: Mahesh counts VVVF drives and door sensors in the store and finds the register doesn't match; then QR scanning, part issue, project mapping and the low-stock alert."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FPS, PROOF, PILOT, bp, derived, duration, card, desc  # noqa: E402,F401

TOTAL_SECONDS = duration(6)          # 60.0
OUT_NAME = "AIEC_CH06_INVENTORY"
TITLE = "AIEC Elevator OS — प्रकरण 6: Inventory Manager"
ABSORB = "C06_SCREENS"
BEFORE, AFTER = desc(6, 0), desc(6, 1)
WHO = "CHAR_MAHESH"
LOOK = dict(plate="warehouse", look_preset="warehouse")

SHOTS = [
    card(6, "C06_CARD"),
    {"id": "C06_BEFORE_CU", "kind": "talk", "character": WHO, **LOOK, "min": 5.0, "lead": 0.6,
     "amb": "office", "music": "tension", "yaw": 14, "camera": {"dist_start": 1.35, "dist_end": 1.2, "side": -0.12, "look_drop": -0.13},
     "look": {"pitch": 13.0, "yaw": 4.0}, "expr": {"eyebrows-left-inner-up": 0.3, "eyebrows-right-inner-up": 0.3, "mouth-depression": 0.12},
     "flags": ["TECH_REVIEW"], "lines": [derived("NARRATOR_M", "महेश — इन्व्हेंटरी. स्टोअरमधले पार्ट्स मोजले, की वहीत फरक दिसतो.", BEFORE, 6)]},
    {"id": "C06_OLDWAY", "kind": "ui", "min": 6.0, "lead": 0.0, "amb": "office", "music": "tension",
     "states": [("mh_0", 0)], "sfx": [(0.1, "ui_tick")], "lines": []},
    {"id": "C06_SCREENS", "kind": "ui", "min": 18.0, "lead": 1.0, "amb": "office", "music": "drive",
     "states": [("mh_1", 0), ("mh_2", 10.0), ("mh_3", 20.0)], "sfx": [(0.0, "whoosh"), (1.5, "scan"), (10.0, "ui_tick"), (20.0, "ui_tick")], "fade_in": 0.3, "fade_color": "white",
     "lines": [derived("NARRATOR_M", "QR स्कॅन, पार्ट जारी करणे, प्रकल्पाशी जोडणी, आणि कमी साठ्याचा अलर्ट.", AFTER, 6)]},
    {"id": "C06_LINE_CU", "kind": "talk", "character": WHO, **LOOK, "min": 8.0, "lead": 0.6,
     "amb": "office", "music": "hope", "yaw": -14, "camera": {"dist_start": 1.3, "dist_end": 1.08, "side": 0.12, "look_drop": -0.12},
     "expr": {"mouth-corner-puller": 0.12}, "lines": [bp(6, 1, 0, gap=0.4)]},
    {"id": "C06_PAYOFF", "kind": "ui", "min": 7.0, "lead": 0.0, "amb": "office", "music": "hope",
     "states": [("mh_4", 0)], "sfx": [(0.2, "success")], "fade_out": 0.5, "lines": []},
]
