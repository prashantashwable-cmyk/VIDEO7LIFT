# -*- coding: utf-8 -*-
"""Chapter 02 — Service Manager (02:15–03:30). Blueprint: Vikram takes call after call,
notebook in one hand, mobile in the other (split-screen chaos); then breakdown tickets, SLA
timer and technician assignment on one screen."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FPS, PROOF, PILOT, bp, derived, duration, card, chapter  # noqa: E402,F401

TOTAL_SECONDS = duration(2)          # 75.0
OUT_NAME = "AIEC_CH02_SERVICE_MANAGER"
TITLE = "AIEC Elevator OS — प्रकरण 2: Service Manager"
ABSORB = "C02_SCREENS"
CHAOS = "विक्रम अनेक फोन कॉल्स घेतो; एका हातात वही, दुसऱ्या हातात मोबाईल. Split-screen chaos."
EVENT = chapter(2)["event"]
DASH = "Service dashboard वर breakdown tickets, SLA timer आणि technician assignment."

SHOTS = [
    card(2, "C02_CARD"),
    {"id": "C02_CHAOS", "kind": "ui", "min": 12.0, "lead": 0.8, "amb": "office", "music": "tension",
     "states": [("chaos_1", 0), ("chaos_2", 4.0), ("chaos_3", 8.0)],
     "sfx": [(0.3, "vibrate"), (1.2, "vibrate"), (2.1, "vibrate"), (4.0, "notify"), (4.6, "notify"),
             (8.0, "vibrate"), (9.0, "vibrate")],
     "lines": [derived("NARRATOR_M", "विक्रम — सर्व्हिस मॅनेजर. एका हातात वही, दुसऱ्या हातात मोबाईल.", CHAOS, 2)]},
    {"id": "C02_VIKRAM_PHONE", "kind": "talk", "character": "CHAR_VIKRAM", "plate": "service", "min": 10.0,
     "lead": 2.0, "amb": "office", "music": "tension", "yaw": -15,
     "camera": {"dist_start": 1.3, "dist_end": 1.12, "side": 0.13, "look_drop": -0.12, "lens": 75},
     # overwhelmed: hand at the back of his head (the ear-phone IK reads this way in close-up)
     "pose": {"phone": "ear", "side": "r"}, "look": {"pitch": 3.0, "yaw": -6.0},
     "expr": {"eyebrows-left-inner-up": 0.35, "eyebrows-right-inner-up": 0.35, "mouth-depression": 0.12},
     "sfx": [(0.4, "vibrate")],
     "lines": [derived("NARRATOR_M", "ब्रेकडाउन, कर्मचारी आणि कॉल्स — सगळा गोंधळ एकाच माणसावर.", EVENT, 2)]},
    {"id": "C02_MONTAGE", "kind": "montage", "lead": 0.0, "amb": "office", "music": "tension",
     "segments": [["ui:notebook_1", 1, 1.8], [PILOT + "A02_LOBBY_CALL", 120, 2.0], ["ui:missed_1", 1, 1.6],
                  [PROOF + "P05_SHAFT_STUCK", 60, 1.6], ["ui:chaos_1", 1, 1.0]],
     "sfx": [(1.8, "vibrate"), (3.8, "notify"), (5.4, "clunk"), (7.0, "vibrate")], "fade_out": 0.12,
     "fade_color": "white", "lines": []},
    {"id": "C02_SCREENS", "kind": "ui", "min": 20.0, "lead": 1.0, "amb": "office", "music": "drive",
     "states": [("vk_1", 0), ("vk_2", 6.5), ("vk_3", 13.0), ("vk_4", 19.5)],
     "sfx": [(0.0, "whoosh"), (6.5, "ui_tick"), (13.0, "ui_tick"), (19.5, "ui_tick")], "fade_in": 0.3,
     "fade_color": "white",
     "lines": [derived("NARRATOR_M", "ब्रेकडाउन तिकिटे, SLA टायमर आणि तंत्रज्ञांची नियुक्ती — आता एकाच स्क्रीनवर.", DASH, 2)]},
    {"id": "C02_SLA", "kind": "reuse", "frames_dir": PILOT + "A07_UI_SLA", "amb": "office", "music": "drive",
     "sfx": [(0.2, "ui_tick"), (2.4, "ui_tick"), (4.8, "success")], "lines": []},
    {"id": "C02_VIKRAM", "kind": "reuse", "frames_dir": PILOT + "A06_VIKRAM_CU", "fixed_lines": [0.5],
     "amb": "office", "music": "drive", "fade_out": 0.5, "lines": [bp(2, 1, 0, gap=0.4)]},
]
