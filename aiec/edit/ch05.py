# -*- coding: utf-8 -*-
"""Chapter 05 — Sales / Quotation (05:45–06:45). Blueprint: Rohan meets a builder and writes the lead in a notebook (the old way); the CRM captures the lead, survey visit, lift configuration and quotation."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FPS, PROOF, PILOT, bp, derived, duration, card, desc  # noqa: E402,F401

TOTAL_SECONDS = duration(5)          # 60.0
OUT_NAME = "AIEC_CH05_SALES"
TITLE = "AIEC Elevator OS — प्रकरण 5: Sales / Quotation"
ABSORB = "C05_SCREENS"
BEFORE, AFTER = desc(5, 0), desc(5, 1)
WHO = "CHAR_ROHAN"
LOOK = dict(plate="builder_office", look_preset="day_office")

SHOTS = [
    card(5, "C05_CARD"),
    {"id": "C05_BEFORE_CU", "kind": "talk", "character": WHO, **LOOK, "min": 5.0, "lead": 0.6,
     "amb": "office", "music": "tension", "yaw": -14, "camera": {"dist_start": 1.35, "dist_end": 1.2, "side": 0.12, "look_drop": -0.13},
     "look": {"pitch": 13.0, "yaw": -4.0}, "expr": {"eyebrows-left-inner-up": 0.3, "eyebrows-right-inner-up": 0.3, "mouth-depression": 0.12},
     "lines": [derived("NARRATOR_M", "रोहन — सेल्स. बिल्डरची भेट होते, पण लीड फक्त नोटबुकमध्ये राहते.", BEFORE, 5)]},
    {"id": "C05_OLDWAY", "kind": "ui", "min": 6.0, "lead": 0.0, "amb": "office", "music": "tension",
     "states": [("ro_0", 0)], "sfx": [(0.1, "ui_tick")], "lines": []},
    {"id": "C05_SCREENS", "kind": "ui", "min": 18.0, "lead": 1.0, "amb": "office", "music": "drive",
     "states": [("ro_1", 0), ("ro_2", 10.0), ("ro_3", 20.0)], "sfx": [(0.0, "whoosh"), (10.0, "ui_tick"), (20.0, "ui_tick")], "fade_in": 0.3, "fade_color": "white",
     "lines": [derived("NARRATOR_M", "लीडची नोंद, सर्व्हे भेट, लिफ्टची रचना आणि कोटेशन — CRM मध्ये एकाच ठिकाणी.", AFTER, 5)]},
    {"id": "C05_LINE_CU", "kind": "talk", "character": WHO, **LOOK, "min": 8.0, "lead": 0.6,
     "amb": "office", "music": "hope", "yaw": 14, "camera": {"dist_start": 1.3, "dist_end": 1.08, "side": -0.12, "look_drop": -0.12},
     "expr": {"mouth-corner-puller": 0.12}, "lines": [bp(5, 1, 0, gap=0.4)]},
    {"id": "C05_PAYOFF", "kind": "ui", "min": 7.0, "lead": 0.0, "amb": "office", "music": "hope",
     "states": [("ro_4", 0)], "sfx": [(0.2, "success")], "fade_out": 0.5, "lines": []},
]
