# -*- coding: utf-8 -*-
"""Chapter 04 — Installation / Project Engineer (04:45–05:45). Blueprint: Amit checks shaft, pit, machine room and site measurements; the project dashboard shows milestones, material readiness, QC and pending approvals."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FPS, PROOF, PILOT, bp, derived, duration, card, desc  # noqa: E402,F401

TOTAL_SECONDS = duration(4)          # 60.0
OUT_NAME = "AIEC_CH04_PROJECT_ENGINEER"
TITLE = "AIEC Elevator OS — प्रकरण 4: Installation / Project Engineer"
ABSORB = "C04_SCREENS"
BEFORE, AFTER = desc(4, 0), desc(4, 1)
WHO = "CHAR_AMIT"
LOOK = dict(plate="site_office", look_preset="day_office")

SHOTS = [
    card(4, "C04_CARD"),
    {"id": "C04_BEFORE_CU", "kind": "talk", "character": WHO, **LOOK, "min": 5.0, "lead": 0.6,
     "amb": "office", "music": "tension", "yaw": 14, "camera": {"dist_start": 1.35, "dist_end": 1.2, "side": -0.12, "look_drop": -0.13},
     "look": {"pitch": 13.0, "yaw": 4.0}, "expr": {"eyebrows-left-inner-up": 0.3, "eyebrows-right-inner-up": 0.3, "mouth-depression": 0.12},
     "flags": ["TECH_REVIEW"], "lines": [derived("NARRATOR_M", "अमित — प्रोजेक्ट इंजिनियर. शाफ्ट, पिट, मशीन रूम आणि साइटचे मोजमाप तो स्वतः तपासतो.", BEFORE, 4)]},
    {"id": "C04_OLDWAY", "kind": "ui", "min": 5.0, "lead": 0.0, "amb": "office", "music": "tension",
     "states": [("am_0", 0)], "sfx": [(0.1, "ui_tick")], "lines": []},
    {"id": "C04_SHAFT", "kind": "reuse", "frames_dir": PROOF + "P05_SHAFT_STUCK", "frames_start": 30, "frames": 96,
     "amb": "shaft", "music": "tension", "flags": ["TECH_REVIEW"], "lines": []},
    {"id": "C04_SCREENS", "kind": "ui", "min": 18.0, "lead": 1.0, "amb": "office", "music": "drive",
     "states": [("am_1", 0), ("am_2", 9.0), ("am_3", 18.0)], "sfx": [(0.0, "whoosh"), (9.0, "ui_tick"), (18.0, "alert")], "fade_in": 0.3, "fade_color": "white",
     "lines": [derived("NARRATOR_M", "प्रकल्पाचे टप्पे, मटेरियलची तयारी, QC आणि प्रलंबित मंजुऱ्या — एका प्रकल्प डॅशबोर्डवर.", AFTER, 4)]},
    {"id": "C04_LINE_CU", "kind": "talk", "character": WHO, **LOOK, "min": 8.0, "lead": 0.6,
     "amb": "office", "music": "hope", "yaw": -14, "camera": {"dist_start": 1.3, "dist_end": 1.08, "side": 0.12, "look_drop": -0.12},
     "expr": {"mouth-corner-puller": 0.12}, "lines": [bp(4, 1, 0, gap=0.4)]},
    {"id": "C04_PAYOFF", "kind": "ui", "min": 7.0, "lead": 0.0, "amb": "office", "music": "hope",
     "states": [("am_4", 0)], "sfx": [(0.2, "success")], "fade_out": 0.5, "lines": []},
]
