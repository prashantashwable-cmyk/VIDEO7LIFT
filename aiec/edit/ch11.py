# -*- coding: utf-8 -*-
"""Chapter 11 — Whole Company Day-in-Life (12:00–13:00). Blueprint: 8–10 AM parallel cuts of
helpdesk, dispatch, survey, store and field team; the night dashboard — completed tasks, pending
approvals, collections, open exceptions.  Quad split-screens of footage already rendered (pilot
+ chapters 4–7), the night dashboard, and the pilot's modules shot that carries this chapter's
narrator line — no new render."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FPS, PROOF, PILOT, bp, derived, duration, card, desc  # noqa: E402,F401

TOTAL_SECONDS = duration(11)         # 60.0
OUT_NAME = "AIEC_CH11_DAY_IN_LIFE"
TITLE = "AIEC Elevator OS — प्रकरण 11: Whole Company Day-in-Life"
ABSORB = "C11_NIGHT"
CH = "aiec/build/ch0{}/frames/"

SHOTS = [
    card(11, "C11_CARD"),
    {"id": "C11_GRID_A", "kind": "grid", "min": 8.0, "lead": 1.0, "amb": "office", "music": "drive", "card": "सकाळी 8:00",
     "tiles": [[PILOT + "A04_UI_DISPATCH", 1], ["ui:hd_q", 1], ["ui:ro_2", 1], [CH.format(6) + "C06_BEFORE_CU", 1]],
     "sfx": [(0.2, "ui_tick"), (3.0, "ui_tick"), (5.8, "notify")],
     "lines": [derived("NARRATOR_M", "सकाळी आठ ते दहा — हेल्पडेस्क, डिस्पॅच, सर्व्हे, स्टोअर आणि फील्ड टीम, एकाच वेळी.", desc(11, 0), 11)]},
    {"id": "C11_GRID_B", "kind": "grid", "min": 8.0, "lead": 0.0, "amb": "office", "music": "drive",
     "tiles": [[PILOT + "A09_LOBBY_OPEN", 1], ["ui:mh_2", 1], ["ui:sn_3", 1], [PILOT + "A02_LOBBY_CALL", 1]],
     "sfx": [(1.2, "ding"), (4.0, "ui_tick")], "lines": []},
    {"id": "C11_CUTS", "kind": "montage", "lead": 0.0, "amb": "office", "music": "drive",
     "segments": [[CH.format(4) + "C04_BEFORE_CU", 60, 2.0], [CH.format(7) + "C07_BEFORE_CU", 30, 2.0],
                  [PILOT + "A07_UI_SLA", 60, 2.0]], "fade_out": 0.4, "lines": []},
    {"id": "C11_NIGHT", "kind": "ui", "min": 14.0, "lead": 1.0, "amb": "office", "music": "hope", "card": "रात्री 9:30",
     "states": [("nd_1", 0), ("nd_2", 9.0)], "fade_in": 0.4, "sfx": [(0.2, "ui_tick"), (9.0, "ui_tick")],
     "lines": [derived("NARRATOR_M", "रात्रीचा डॅशबोर्ड — पूर्ण झालेली कामे, प्रलंबित मंजुऱ्या, वसुली आणि अपवाद.", desc(11, 1), 11)]},
    {"id": "C11_MODULES", "kind": "reuse", "frames_dir": PILOT + "A14_UI_MODULES", "fixed_lines": [0.4],
     "amb": "office", "music": "hope", "sfx": [(0.0, "ui_tick"), (2.25, "ui_tick"), (4.5, "ui_tick"), (6.75, "ui_tick")],
     "lines": [bp(11, 1, 0, gap=0.4, vo=True)]},
    {"id": "C11_WINDOW", "kind": "reuse", "frames_dir": PROOF + "P04_WINDOW_RAJESH", "frames_start": 160, "frames": 144,
     "amb": "night_room", "music": "hope", "fade_out": 0.6, "lines": []},
]
