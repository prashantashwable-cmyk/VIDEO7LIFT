# -*- coding: utf-8 -*-
"""Chapter 00 — प्रस्तावना (00:00–01:00). Blueprint: night city aerial push-in; fast cuts of
notebook entries, ringing phones, messages, the stuck lift, an upset society; AIEC on black."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FPS, PROOF, PILOT, bp, derived, duration  # noqa: E402,F401

TOTAL_SECONDS = duration(0)          # 60.0
OUT_NAME = "AIEC_CH00_PRASTAVANA"
TITLE = "AIEC Elevator OS — प्रकरण 0: प्रस्तावना"
ABSORB = "C00_LOGO"
MONTAGE = "रात्रीचे पुणे शहर… जलद कट्स — वहीतील नोंदी, वाजणारा फोन, WhatsApp मेसेजेस, बंद लिफ्ट, त्रस्त सोसायटी."

SHOTS = [
    {"id": "C00_CITY", "kind": "reuse", "frames_dir": PROOF + "P01_CITY_NIGHT", "lead": 0.6,
     "amb": "city_night", "music": "dark", "fade_in": 0.9,
     "lines": [bp(0, 0, 0, gap=0.5), bp(0, 0, 1, gap=0.4)]},
    {"id": "C00_CITY_LIFT", "kind": "scene", "min": 9.0, "lead": 0.0, "amb": "city_night", "music": "dark",
     "recam": {"blend": "aiec/build/proof/blend/P01_CITY_NIGHT.blend", "cam": [-36, -72, 30], "cam_end": [-30, -60, 104],
               "look": [-8, -14.8, 14], "look_end": [-8, -14.8, 96], "lens": 36},  # crane up the street canyon
     "lines": []},
    {"id": "C00_CHAOS", "kind": "montage", "lead": 0.8, "amb": "night_room", "music": "dread",
     "segments": [["ui:notebook_1", 1, 2.4], [PROOF + "P02_BEDROOM_2AM", 20, 2.0], ["ui:chat_1", 1, 2.2],
                  [PROOF + "P03_PHONE_ALERT", 40, 2.0], [PROOF + "P05_SHAFT_STUCK", 1, 2.4],
                  [PILOT + "A02_LOBBY_CALL", 40, 2.6], ["ui:missed_1", 1, 2.0],
                  [PROOF + "P04_WINDOW_RAJESH", 80, 2.4], ["ui:chat_2", 1, 1.8],
                  [PROOF + "P03_PHONE_ALERT", 140, 1.4], ["ui:notebook_2", 1, 1.6]],
     "sfx": [(0.1, "ui_tick"), (2.5, "vibrate"), (4.5, "notify"), (5.0, "notify"), (8.7, "clunk"),
             (13.3, "vibrate"), (15.6, "ui_tick"), (18.2, "notify"), (18.6, "notify"), (20.0, "vibrate")],
     "lines": [derived("NARRATOR_M", "वहीतील नोंदी, न थांबणारे फोन, आणि WhatsApp वरचे शेकडो मेसेज.", MONTAGE, 0, gap=3.2),
               derived("NARRATOR_M", "लिफ्ट बंद पडली, की संपूर्ण सोसायटी अडकते.", MONTAGE, 0)]},
    {"id": "C00_LOGO", "kind": "ui", "min": 12.0, "lead": 1.2, "amb": "none", "music": "hope",
     "states": [("logo_dark", 0), ("title_main", 5.8)], "sfx": [(0.0, "whoosh"), (5.8, "success")],
     "fade_out": 0.5, "lines": [bp(0, 1, 0)]},
]
