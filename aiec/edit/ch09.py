# -*- coding: utf-8 -*-
"""Chapter 09 — Safety Auditor (10:00–11:00). Blueprint: Ashok checks ARD, governor, safety gear and rope inspection on the safety checklist; then mandatory evidence, audit status, corrective action and compliance reminders."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FPS, PROOF, PILOT, bp, derived, duration, card, desc  # noqa: E402,F401

TOTAL_SECONDS = duration(9)          # 60.0
OUT_NAME = "AIEC_CH09_SAFETY_AUDITOR"
TITLE = "AIEC Elevator OS — प्रकरण 9: Safety Auditor"
ABSORB = "C09_SCREENS"
BEFORE, AFTER = desc(9, 0), desc(9, 1)
WHO = "CHAR_ASHOK"
LOOK = dict(plate="machine_room", look_preset="machine_room")

SHOTS = [
    card(9, "C09_CARD"),
    {"id": "C09_BEFORE_CU", "kind": "talk", "character": WHO, **LOOK, "min": 5.0, "lead": 0.6,
     "amb": "office", "music": "tension", "yaw": -14, "camera": {"dist_start": 1.35, "dist_end": 1.2, "side": 0.12, "look_drop": -0.13},
     "look": {"pitch": 13.0, "yaw": -4.0}, "flags": ["TECH_REVIEW"], "expr": {"eyebrows-left-inner-up": 0.3, "eyebrows-right-inner-up": 0.3, "mouth-depression": 0.12},
     "lines": [derived("NARRATOR_M", "अशोक — सेफ्टी ऑडिटर. ARD, गव्हर्नर, सेफ्टी गियर आणि रोपची तपासणी.", BEFORE, 9)]},
    {"id": "C09_OLDWAY", "kind": "ui", "min": 6.0, "lead": 0.0, "amb": "office", "music": "tension",
     "states": [("as_0", 0)], "sfx": [(0.1, "ui_tick")], "lines": []},
    {"id": "C09_SCREENS", "kind": "ui", "min": 18.0, "lead": 1.0, "amb": "office", "music": "drive",
     "states": [("as_1", 0), ("as_2", 10.0), ("as_3", 20.0)], "sfx": [(0.0, "whoosh"), (10.0, "ui_tick"), (20.0, "ui_tick")], "fade_in": 0.3, "fade_color": "white",
     "lines": [derived("NARRATOR_M", "अनिवार्य पुरावा, ऑडिट स्टेटस, सुधारात्मक कृती आणि अनुपालन रिमाइंडर.", AFTER, 9)]},
    {"id": "C09_LINE_CU", "kind": "talk", "character": WHO, **LOOK, "min": 8.0, "lead": 0.6,
     "amb": "office", "music": "hope", "yaw": 14, "camera": {"dist_start": 1.3, "dist_end": 1.08, "side": -0.12, "look_drop": -0.12},
     "expr": {"mouth-corner-puller": 0.12}, "lines": [bp(9, 1, 0, gap=0.4)]},
    {"id": "C09_PAYOFF", "kind": "ui", "min": 7.0, "lead": 0.0, "amb": "office", "music": "hope",
     "states": [("as_4", 0)], "sfx": [(0.2, "success")], "fade_out": 0.5, "lines": []},
]
