# -*- coding: utf-8 -*-
"""Chapter 01 — Super Admin / MD (01:00–02:15). Blueprint: Rajesh takes a 2 AM breakdown
call in low-key light; by day the dashboard shows fleet status, pending calls, AMC renewals
and payments, and the camera settles on his face."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FPS, PROOF, PILOT, LIPSYNC, L, bp, derived, duration, card, chapter  # noqa: E402,F401

TOTAL_SECONDS = duration(1)          # 75.0
OUT_NAME = "AIEC_CH01_SUPER_ADMIN_MD"
TITLE = "AIEC Elevator OS — प्रकरण 1: Super Admin / MD"
ABSORB = "C01_RAJESH_CU"
EVENT = chapter(1)["event"]
DASH = "दिवसाचे दृश्य: डॅशबोर्डवर fleet status, pending calls, AMC renewals, payments."

SHOTS = [
    card(1, "C01_CARD"),
    {"id": "C01_BEDROOM", "kind": "reuse", "frames_dir": PROOF + "P02_BEDROOM_2AM", "lead": 0.4,
     "amb": "night_room", "music": "dread", "card": "रात्री 2:00 · पुणे",
     "sfx": [(0.6, "vibrate"), (1.9, "vibrate"), (3.2, "vibrate")], "lines": []},
    {"id": "C01_PHONE", "kind": "reuse", "frames_dir": PROOF + "P03_PHONE_ALERT", "lead": 0.5,
     "amb": "night_room", "music": "dread", "sfx": [(0.1, "pickup")],
     "lines": [L("POOJA_PHONE", "सर, सनराईज सोसायटीची लिफ्ट बंद पडलीय. आत दोन जण अडकलेत… आणि संतोषचा फोन लागत नाही.",
                 0.3, src="proof", vo=True)]},
    {"id": "C01_RAJESH", "kind": "reuse", "frames_dir": LIPSYNC, "fixed_lines": [0.6, 5.05],
     "amb": "night_room", "music": "dark", "lines": [bp(1, 0, 0, gap=0.3), bp(1, 0, 1, gap=0.35)]},
    {"id": "C01_WINDOW", "kind": "reuse", "frames_dir": PROOF + "P04_WINDOW_RAJESH", "frames": 168, "lead": 1.2,
     "amb": "night_room", "music": "dark", "fade_out": 0.15, "fade_color": "white",
     "lines": [derived("NARRATOR_M", "तीनशे लिफ्ट्सची जबाबदारी, आणि रात्री-अपरात्री वाजणारा फोन.", EVENT, 1)]},
    {"id": "C01_OFFICE", "kind": "reuse", "frames_dir": PROOF + "P06_COMMAND_CENTER", "frames": 216, "lead": 0.7,
     "amb": "office", "music": "hope", "card": "सकाळी 9:00", "sfx": [(0.0, "whoosh")],
     "fade_in": 0.35, "fade_color": "white", "lines": [bp(1, 1, 0, vo=True)]},
    {"id": "C01_DASH", "kind": "ui", "min": 12.0, "lead": 1.0, "amb": "office", "music": "hope",
     "states": [("md_1", 0), ("md_2", 4.5), ("md_3", 8.5)], "sfx": [(0.2, "ui_tick"), (4.5, "ui_tick"), (8.5, "ui_tick")],
     "lines": [derived("NARRATOR_M", "फ्लीट स्टेटस, प्रलंबित कॉल्स, AMC नूतनीकरण आणि पेमेंट्स — सर्व एका स्क्रीनवर.", DASH, 1)]},
    {"id": "C01_OFFICE_B", "kind": "reuse", "frames_dir": PROOF + "P06_COMMAND_CENTER", "frames_start": 217,
     "frames": 144, "amb": "office", "music": "hope", "lines": []},
    {"id": "C01_RAJESH_CU", "kind": "talk", "character": "CHAR_RAJESH", "plate": "md_office", "min": 9.0,
     "lead": 0.0, "amb": "office", "music": "hope", "yaw": -10,
     "camera": {"dist_start": 1.55, "dist_end": 1.12, "side": 0.1, "look_drop": -0.11},
     "expr": {"mouth-corner-puller": 0.22, "eye-left-slit": 0.08, "eye-right-slit": 0.08},
     "look": {"pitch": 2.0, "yaw": -4.0}, "fade_out": 0.5, "lines": []},
]
