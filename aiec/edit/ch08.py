# -*- coding: utf-8 -*-
"""Chapter 08 — Helpdesk / Dispatch (08:45–10:00). Blueprint: a panicked customer calls Pooja —
lift stopped, passengers trapped; emergency ticket, nearest eligible technician, dispatch alert
and customer update.  Mostly the pilot's footage; new: helpdesk queue, the customer's SMS, and
Pooja calm at the end (bible arc: stressed -> fast and confident)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FPS, PROOF, PILOT, bp, derived, duration, card, desc  # noqa: E402,F401

TOTAL_SECONDS = duration(8)          # 75.0
OUT_NAME = "AIEC_CH08_HELPDESK_DISPATCH"
TITLE = "AIEC Elevator OS — प्रकरण 8: Helpdesk / Dispatch"
ABSORB = "C08_QUEUE"

SHOTS = [
    card(8, "C08_CARD"),
    {"id": "C08_LOBBY", "kind": "reuse", "frames_dir": PILOT + "A02_LOBBY_CALL", "lead": 1.0, "amb": "lobby",
     "music": "tension", "card": "रात्री 2:01 · सनराईज सोसायटी",
     "lines": [derived("NARRATOR_M", "पूजा — हेल्पडेस्क. घाबरलेल्या ग्राहकाचा कॉल: लिफ्ट बंद, आत प्रवासी अडकले.", desc(8, 0), 8)]},
    {"id": "C08_POOJA", "kind": "reuse", "frames_dir": PILOT + "A03_POOJA_CU", "fixed_lines": [0.5],
     "amb": "office_night", "music": "tension", "lines": [bp(8, 0, 0, gap=0.4)]},
    {"id": "C08_DISPATCH", "kind": "reuse", "frames_dir": PILOT + "A04_UI_DISPATCH", "fixed_lines": [1.0],
     "amb": "office_night", "music": "tension", "sfx": [(0.3, "ui_tick"), (3.0, "ui_tick"), (5.8, "alert")],
     "lines": [bp(8, 1, 0, gap=0.4, vo=True)]},
    {"id": "C08_TECH", "kind": "reuse", "frames_dir": PILOT + "A05_UI_TECH_ALERT", "amb": "city_night",
     "music": "tension", "sfx": [(0.25, "notify"), (2.5, "ui_tick")], "lines": []},
    {"id": "C08_SMS", "kind": "ui", "min": 6.5, "lead": 0.8, "amb": "lobby", "music": "drive",
     "states": [("hd_sms", 0)], "sfx": [(0.2, "notify")],
     "lines": [derived("NARRATOR_M", "आपत्कालीन तिकीट, जवळचा पात्र तंत्रज्ञ, डिस्पॅच अलर्ट — आणि ग्राहकाला अपडेट.", desc(8, 1), 8)]},
    {"id": "C08_SLA", "kind": "reuse", "frames_dir": PILOT + "A07_UI_SLA", "amb": "office_night", "music": "drive",
     "sfx": [(0.2, "ui_tick"), (2.4, "ui_tick"), (4.8, "success")], "lines": []},
    {"id": "C08_QUEUE", "kind": "ui", "min": 15.0, "lead": 0.0, "amb": "office_night", "music": "drive",
     "states": [("hd_q", 0), ("dispatch_3", 8.0), ("tech_2", 16.0)],
     "sfx": [(0.2, "ui_tick"), (8.0, "ui_tick"), (16.0, "ui_tick")], "lines": []},
    {"id": "C08_POOJA_AFTER", "kind": "talk", "character": "CHAR_POOJA", "plate": "helpdesk", "min": 6.0,
     "lead": 0.0, "amb": "office_night", "music": "hope", "yaw": 16,
     "camera": {"dist_start": 1.25, "dist_end": 1.08, "side": -0.12, "look_drop": -0.1},
     "expr": {"mouth-corner-puller": 0.2}, "look": {"pitch": 1.0, "yaw": 4.0}, "fade_out": 0.5, "lines": []},
]
