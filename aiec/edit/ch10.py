# -*- coding: utf-8 -*-
"""Chapter 10 — Customer / Society / Builder (11:00–12:00). Blueprint: residents crowd round
Deshmukh, complaining about the stopped lift; the customer portal shows service history, QR
support, complaint status and a digital report.  Built from the pilot's lobby/portal/close-up
footage plus new portal screens — no new render."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FPS, PROOF, PILOT, bp, derived, duration, card, desc  # noqa: E402,F401

TOTAL_SECONDS = duration(10)         # 60.0
OUT_NAME = "AIEC_CH10_CUSTOMER"
TITLE = "AIEC Elevator OS — प्रकरण 10: Customer / Society / Builder"
ABSORB = "C10_PORTAL_UI"

SHOTS = [
    card(10, "C10_CARD"),
    {"id": "C10_LOBBY", "kind": "reuse", "frames_dir": PILOT + "A02_LOBBY_CALL", "lead": 1.0, "amb": "lobby",
     "music": "tension",
     "lines": [derived("NARRATOR_M", "देशमुख काका — सोसायटीचे सचिव. लिफ्ट बंद, आणि रहिवाशांच्या तक्रारी.", desc(10, 0), 10)]},
    {"id": "C10_CHAT", "kind": "ui", "min": 6.0, "lead": 0.0, "amb": "lobby", "music": "tension",
     "states": [("so_0", 0)], "sfx": [(0.3, "notify"), (1.4, "notify"), (2.6, "notify"), (3.9, "notify")], "lines": []},
    {"id": "C10_PORTAL_UI", "kind": "ui", "min": 15.0, "lead": 1.0, "amb": "lobby", "music": "hope",
     "states": [("cu_1", 0), ("cu_2", 7.0), ("cu_3", 14.0)], "fade_in": 0.3, "fade_color": "white",
     "sfx": [(0.0, "whoosh"), (7.0, "ui_tick"), (8.4, "scan"), (14.0, "ui_tick")],
     "lines": [derived("NARRATOR_M", "सर्व्हिस हिस्ट्री, QR सपोर्ट, तक्रारीचा स्टेटस आणि डिजिटल रिपोर्ट — ग्राहक पोर्टलवर.", desc(10, 1), 10)]},
    {"id": "C10_STATUS", "kind": "reuse", "frames_dir": PILOT + "A11_UI_PORTAL", "amb": "lobby", "music": "hope",
     "sfx": [(0.3, "notify"), (2.8, "success")], "lines": []},
    {"id": "C10_DESHMUKH", "kind": "reuse", "frames_dir": PILOT + "A12_DESHMUKH_CU", "fixed_lines": [0.5],
     "amb": "lobby", "music": "hope", "lines": [bp(10, 1, 0, gap=0.4)]},
    {"id": "C10_DOORS", "kind": "reuse", "frames_dir": PILOT + "A09_LOBBY_OPEN", "amb": "lobby", "music": "hope",
     "sfx": [(1.2, "ding"), (1.6, "doors")], "fade_out": 0.5, "lines": []},
]
