# -*- coding: utf-8 -*-
"""Run bb-video's tts.py for a Marathi project, with three additions.

1. Trust this machine's CA bundle (SSL_CERT_FILE). edge-tts pins certifi's bundle, which
   fails behind a TLS-inspecting proxy.
2. `"who": "SWATI"` on a line (or at the top of script.json) takes voice, rate and pitch
   from the marathi-voice cast (assets/cast-aiec.json). Explicit voice/rate/pitch on the line still win.
3. The marathi-voice lexicon (AIEC -> "ए आय ई सी", WhatsApp -> "व्हॉट्सॲप", ...) is applied
   to the text sent to the voice only. Captions keep the written text.

Usage: python3 film_bb/tools/bb_tts.py film_bb/s07
"""
import asyncio
import importlib.util
import json
import os
import re
import ssl
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TTS = ROOT / ".claude/skills/bb-video/explainer/scripts/tts.py"
VOICE = ROOT / ".claude/skills/marathi-voice/assets"

import certifi  # noqa: E402
import edge_tts  # noqa: E402
import edge_tts.communicate  # noqa: E402
import edge_tts.network  # noqa: E402

ctx = ssl.create_default_context(cafile=certifi.where())
if os.environ.get("SSL_CERT_FILE") and os.path.exists(os.environ["SSL_CERT_FILE"]):
    ctx.load_verify_locations(cafile=os.environ["SSL_CERT_FILE"])
edge_tts.network.SSL_CTX = ctx
edge_tts.communicate.SSL_CTX = ctx

CAST = {k: v for k, v in json.loads((VOICE / "cast-aiec.json").read_text()).items() if not k.startswith("_")}
LEX = json.loads((VOICE / "lexicon.json").read_text())["entries"]
_keys = sorted(LEX, key=len, reverse=True)
_pat = re.compile(r"(?<![\w])(" + "|".join(re.escape(k) for k in _keys) + r")(?![\w])")


def spoken(text: str) -> str:
    return _pat.sub(lambda m: LEX[m.group(1)], text)


class Communicate(edge_tts.Communicate):
    def __init__(self, text, *a, **k):
        super().__init__(spoken(text), *a, **k)


spec = importlib.util.spec_from_file_location("bb_tts_impl", TTS)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
mod.edge_tts = types.SimpleNamespace(Communicate=Communicate)
_synth = mod.synth


async def synth(line, cfg, out_dir, sem):
    who = line["who"] if "who" in line else cfg.get("who")
    if who:
        if who not in CAST:
            sys.exit(f"unknown speaker {who!r} on line {line['id']}; cast has: {', '.join(CAST)}")
        c = CAST[who]
        line = {"voice": c["voice"], "rate": c.get("rate", "+0%"), "pitch": c.get("pitch", "+0Hz"), **line}
    return await _synth(line, cfg, out_dir, sem)


mod.synth = synth

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    asyncio.run(mod.main(Path(sys.argv[1]).resolve()))
