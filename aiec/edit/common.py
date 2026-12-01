# -*- coding: utf-8 -*-
"""Shared helpers for the chapter edit scripts (Milestone M4).

A chapter script lists its sub-shots in the pilot format (kinds: reuse / talk / scene /
ui / montage) and is built by the aiec/pilot tools with AIEC_SEQ=<chNN>.

Line sources
  bp(ch, shot, line)  verbatim from production/screenplay.py (the blueprint) — never retyped
  derived(...)        narration turned from the blueprint's own shot/chapter descriptions;
                      src="derived" + the description it came from -> needs script approval
  proof line          the proof's Pooja phone line (src="proof", already flagged)
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "production"))
from screenplay import CHAPTERS  # noqa: E402

FPS = 24
PROOF = "aiec/build/proof/frames/"
PILOT = "aiec/build/pilot/frames/"
LIPSYNC = "aiec/build/lipsync/frames"


def L(who, text, gap=0.45, sub=None, src="blueprint", ch=None, vo=False, basis=None):
    return {"who": who, "text": text, "gap": gap, "sub": sub, "src": src, "ch": ch, "vo": vo, "basis": basis}


def bp(ch, shot, line, gap=0.45, vo=False):
    """Blueprint line, verbatim (tts text + optional subtitle variant from the screenplay)."""
    t = CHAPTERS[[c["ch"] for c in CHAPTERS].index(ch)]["shots"][shot]["lines"][line]
    extra = t[2] if len(t) > 2 else {}
    return L(t[0], extra.get("tts", t[1]), gap, sub=extra.get("sub"), ch=f"{ch:02d}", vo=vo)


def derived(who, text, basis, ch, gap=0.45):
    """Narration made from a blueprint description (quoted in `basis`) — flagged for approval."""
    return L(who, text, gap, src="derived", ch=f"{ch:02d}", vo=True, basis=basis)


def desc(ch, shot):
    """A blueprint shot description, verbatim (the basis quoted for derived narration)."""
    return chapter(ch)["shots"][shot]["desc"]


def chapter(ch):
    return CHAPTERS[[c["ch"] for c in CHAPTERS].index(ch)]


def duration(ch):
    a, b = chapter(ch)["tc"]
    sec = lambda s: int(s.split(":")[0]) * 60 + int(s.split(":")[1])
    return float(sec(b) - sec(a))


def card(ch, sid, secs=3.0):
    """Chapter title card: number + blueprint title + blueprint event line."""
    c = chapter(ch)
    return {"id": sid, "kind": "ui", "min": secs, "lead": 0.0, "music": "none", "amb": "none",
            "sfx": [(0.05, "whoosh")], "states": [(f"card_ch{ch:02d}", 0)], "fade_in": 0.3,
            "ui_pages": {f"card_ch{ch:02d}": ["chapter", {"n": f"प्रकरण {ch}", "title": c["title"], "event": c["event"]}]},
            "lines": []}
