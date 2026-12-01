# -*- coding: utf-8 -*-
"""Chapter 03 — Field Technician (03:30–04:45). Blueprint: Santosh checks the lift in the
basement with no network, scans the site QR, takes photo proof; when the network returns the
offline queue syncs and his phone shows the task completed."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FPS, PROOF, PILOT, bp, derived, duration, card  # noqa: E402,F401

TOTAL_SECONDS = duration(3)          # 75.0
OUT_NAME = "AIEC_CH03_FIELD_TECHNICIAN"
TITLE = "AIEC Elevator OS — प्रकरण 3: Field Technician"
ABSORB = "C03_RECORD"
PIT = "संतोष बेसमेंटमध्ये लिफ्ट तपासत आहे. नेटवर्क नाही. तो साइट QR स्कॅन करतो, फोटो पुरावा घेतो."
SYNC = "नेटवर्क परत आल्यावर offline queue sync होते. मोबाईल स्क्रीनवर task completed."

SHOTS = [
    card(3, "C03_CARD"),
    {"id": "C03_ALERT", "kind": "reuse", "frames_dir": PILOT + "A05_UI_TECH_ALERT", "amb": "city_night",
     "music": "tension", "sfx": [(0.25, "notify"), (2.5, "ui_tick")], "lines": []},
    {"id": "C03_SHAFT", "kind": "reuse", "frames_dir": PROOF + "P05_SHAFT_STUCK", "lead": 0.5, "amb": "shaft",
     "music": "tension", "sfx": [(0.0, "clunk")], "flags": ["TECH_REVIEW"],
     "lines": [derived("NARRATOR_M", "संतोष — फील्ड टेक्निशियन. बेसमेंटमध्ये नेटवर्क नाही.", PIT, 3)]},
    {"id": "C03_SANTOSH_PIT", "kind": "talk", "character": "CHAR_SANTOSH", "plate": "pit", "look_preset": "pit",
     "min": 9.0, "lead": 1.5, "amb": "shaft", "music": "tension", "yaw": -20,
     "camera": {"dist_start": 1.25, "dist_end": 1.05, "side": 0.12, "look_drop": -0.14},
     "pose": {"phone": "chest", "side": "r"}, "look": {"pitch": 14.0, "yaw": -6.0},
     "expr": {"eyebrows-left-down": 0.15, "eyebrows-right-down": 0.15}, "practical_strobe": 0.6,
     "sfx": [(3.2, "scan"), (6.0, "shutter")], "flags": ["TECH_REVIEW"],
     "lines": [derived("NARRATOR_M", "तो साइटचा QR स्कॅन करतो, आणि कामाचा फोटो पुरावा घेतो.", PIT, 3)]},
    {"id": "C03_FIELD", "kind": "reuse", "frames_dir": PILOT + "A08_UI_FIELD", "lead": 7.9, "amb": "shaft",
     "music": "drive", "flags": ["TECH_REVIEW"],
     "sfx": [(1.5, "scan"), (3.0, "shutter"), (4.0, "ui_tick"), (7.8, "sync"), (10.0, "success")],
     "lines": [derived("NARRATOR_M", "नेटवर्क परत आल्यावर, ऑफलाइन नोंदी सिंक होतात.", SYNC, 3)]},
    {"id": "C03_DOORS", "kind": "reuse", "frames_dir": PILOT + "A09_LOBBY_OPEN", "amb": "lobby", "music": "hope",
     "sfx": [(1.2, "ding"), (1.6, "doors")], "lines": []},
    {"id": "C03_SANTOSH", "kind": "reuse", "frames_dir": PILOT + "A10_SANTOSH_CU", "fixed_lines": [0.5],
     "amb": "lobby", "music": "hope", "lines": [bp(3, 1, 0, gap=0.4)]},
    {"id": "C03_PORTAL", "kind": "reuse", "frames_dir": PILOT + "A11_UI_PORTAL", "amb": "lobby", "music": "hope",
     "sfx": [(0.3, "notify"), (2.8, "success")], "lines": []},
    {"id": "C03_RECORD", "kind": "ui", "min": 12.0, "lead": 0.0, "amb": "office", "music": "hope",
     "states": [("st_1", 0), ("st_2", 5.5), ("st_3", 11.0)],
     "sfx": [(0.2, "ui_tick"), (5.5, "ui_tick"), (11.0, "success")], "fade_out": 0.6, "lines": []},
]
