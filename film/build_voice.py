# -*- coding: utf-8 -*-
"""Generate Marathi voice lines with edge-tts and build timeline.json."""
import asyncio, json, os, subprocess, sys, hashlib
import numpy as np
import edge_tts
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

sys.path.insert(0, os.path.dirname(__file__))
from script import SEGMENTS, VOICES

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "build", "voice")
os.makedirs(OUT, exist_ok=True)
SR = 48000
PROXY = os.environ.get("HTTPS_PROXY")


async def tts(text, voice, rate, pitch, path):
    for attempt in range(5):
        try:
            c = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, proxy=PROXY)
            await c.save(path)
            if os.path.getsize(path) > 1000:
                return
        except Exception as e:
            print("retry", e)
        await asyncio.sleep(2 * (attempt + 1))
    raise RuntimeError("tts failed: " + text)


def load(path):
    wav = path + ".raw.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), wav], check=True)
    sr, x = wavfile.read(wav)
    x = x.astype(np.float32) / 32768.0
    # trim silence at ends
    a = np.abs(x)
    idx = np.where(a > 0.01)[0]
    if len(idx):
        x = x[max(0, idx[0] - int(0.03 * SR)): idx[-1] + int(0.12 * SR)]
    return x


def fx(x, kind):
    if kind == "phone":
        sos = butter(4, [320, 3400], btype="band", fs=SR, output="sos")
        y = sosfilt(sos, x) * 1.6
        y = np.tanh(y * 1.5) / 1.2
        return y.astype(np.float32)
    if kind == "app":
        sos = butter(2, [260, 6500], btype="band", fs=SR, output="sos")
        y = sosfilt(sos, x)
        d = int(0.045 * SR)
        y2 = y.copy(); y2[d:] += 0.22 * y[:-d]
        return (y2 * 1.1).astype(np.float32)
    return x


async def main():
    tl = {"segments": []}
    t = 0.0
    jobs = []
    for si, seg in enumerate(SEGMENTS):
        for li, ln in enumerate(seg.get("lines", [])):
            v, rate, pitch, _ = VOICES[ln["who"]]
            key = hashlib.md5(f"{ln['text']}|{v}|{rate}|{pitch}".encode()).hexdigest()[:10]
            ln["mp3"] = os.path.join(OUT, f"{si:02d}_{li}_{key}.mp3")
            if not os.path.exists(ln["mp3"]):
                jobs.append(tts(ln["text"], v, rate, pitch, ln["mp3"]))
    # limited concurrency
    for i in range(0, len(jobs), 6):
        await asyncio.gather(*jobs[i:i + 6])

    for si, seg in enumerate(SEGMENTS):
        lead = 2.9 if seg.get("card") and seg["shot"] != "black" else 0.45
        cur = lead
        lines = []
        for ln in seg.get("lines", []):
            x = fx(load(ln["mp3"]), VOICES[ln["who"]][3])
            wpath = ln["mp3"].replace(".mp3", ".wav")
            wavfile.write(wpath, SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
            d = len(x) / SR
            lines.append({"who": ln["who"], "text": ln["sub"] or ln["text"], "start": round(t + cur, 3),
                          "end": round(t + cur + d, 3), "wav": wpath})
            cur += d + ln["gap"]
        dur = max(seg.get("min", 3), cur + 0.2)
        sfx = []
        for off, name in seg.get("sfx", []):
            sfx.append({"t": round(t + (off if off >= 0 else dur + off), 3), "name": name})
        tl["segments"].append({"i": si, "shot": seg["shot"], "params": seg.get("params", {}),
                               "card": seg.get("card"), "start": round(t, 3), "dur": round(dur, 3),
                               "amb": seg.get("amb", "none"), "music": seg.get("music", "none"),
                               "lines": lines, "sfx": sfx})
        t += dur
    tl["total"] = round(t, 3)
    with open(os.path.join(HERE, "build", "timeline.json"), "w", encoding="utf8") as f:
        json.dump(tl, f, ensure_ascii=False, indent=1)
    print("total seconds", round(t, 1))


asyncio.run(main())
