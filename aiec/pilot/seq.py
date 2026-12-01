# -*- coding: utf-8 -*-
"""Which sequence the pilot tools work on.

    AIEC_SEQ=pilot   (default)  script aiec/pilot/pilot_script.py   build aiec/build/pilot
    AIEC_SEQ=ch01               script aiec/edit/ch01.py             build aiec/build/ch01

Every tool in aiec/pilot (timeline, ui/capture.js, ui_clips, shots, render_pilot.sh,
post) builds whichever sequence AIEC_SEQ names, so the pilot method scales to the
chapters of the 30-minute film (Milestone M4).  Voices share one cache
(aiec/build/voice) so a line voiced once is reused everywhere (lip-sync stays valid).
"""
import importlib.util, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
SEQ = os.environ.get("AIEC_SEQ", "pilot")
B = os.path.join(ROOT, "aiec", "build", SEQ)
VOICE = os.path.join(ROOT, "aiec", "build", "voice")
SCRIPT_PATH = (os.path.join(HERE, "pilot_script.py") if SEQ == "pilot"
               else os.path.join(ROOT, "aiec", "edit", SEQ + ".py"))


def script():
    spec = importlib.util.spec_from_file_location(f"seq_{SEQ}", SCRIPT_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
