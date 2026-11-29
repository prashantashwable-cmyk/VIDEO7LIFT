# -*- coding: utf-8 -*-
"""Generate Marathi voice lines (edge-tts neural voices) and build build/timeline.json."""
import asyncio, json, os, re, subprocess, sys, hashlib
import numpy as np
import edge_tts
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import SEGMENTS, VOICES

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "build", "voice")
os.makedirs(OUT, exist_ok=True)
SR = 48000
PROXY = os.environ.get("HTTPS_PROXY")

# Latin brand names / acronyms -> Devanagari so the Marathi voice says them cleanly.
SAY = [
    ("AIEC Elevator OS", "ए आय ई सी एलिव्हेटर ओ एस"),
    ("AIEC", "ए आय ई सी"),
    ("AMC", "ए एम सी"), ("VVVF", "व्ही व्ही व्ही एफ"), ("QR", "क्यू आर"), ("OTP", "ओ टी पी"),
    ("SOS", "एस ओ एस"), ("ARD", "ए आर डी"), ("RFQ", "आर एफ क्यू"), ("AGM", "ए जी एम"),
    ("ICU", "आय सी यू"), ("UPI", "यू पी आय"), ("PDF", "पी डी एफ"), ("LOP", "एल ओ पी"),
    ("GPS", "जी पी एस"), ("G", "जी"), ("A", "ए"),
]


def to_say(s):
    for a, b in SAY:
        s = re.sub(r"(?<![A-Za-z])" + re.escape(a) + r"(?![A-Za-z])", b, s)
    return s.replace("‘", "").replace("’", "")


async def tts(text, voice, rate, pitch, path):
    for attempt in range(6):
        try:
            c = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, proxy=PROXY)
            await c.save(path)
            if os.path.getsize(path) > 1000:
                return
        except Exception as e:
            print("retry", attempt, e)
        await asyncio.sleep(2 * (attempt + 1))
    raise RuntimeError("tts failed: " + text)


def load(path):
    wav = path + ".raw.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), wav], check=True)
    sr, x = wavfile.read(wav)
    x = x.astype(np.float32) / 32768.0
    a = np.abs(x)
    idx = np.where(a > 0.01)[0]
    if len(idx):
        x = x[max(0, idx[0] - int(0.03 * SR)): idx[-1] + int(0.12 * SR)]
    return x


def fx(x, kind):
    if kind == "phone":
        y = sosfilt(butter(4, [320, 3400], btype="band", fs=SR, output="sos"), x) * 1.6
        return (np.tanh(y * 1.5) / 1.2).astype(np.float32)
    if kind == "app":
        y = sosfilt(butter(2, [240, 7000], btype="band", fs=SR, output="sos"), x)
        d = int(0.04 * SR); y2 = y.copy(); y2[d:] += 0.18 * y[:-d]
        return (y2 * 1.05).astype(np.float32)
    return x


def anchor(off, dur, lines, t0):
    """sfx offset: number (negative = from end) | 'D@f' fraction of shot | 'Li@f' fraction of line i | 'Li+s' / 'Li-s'."""
    if isinstance(off, (int, float)):
        return off if off >= 0 else dur + off
    m = re.match(r"D@([\d.]+)$", off)
    if m:
        return dur * float(m.group(1))
    m = re.match(r"L(\d+)(@|\+|-)([\d.]+)$", off)
    ln = lines[int(m.group(1))]
    st, en = ln["start"] - t0, ln["end"] - t0
    v = float(m.group(3))
    return st + v * (en - st) if m.group(2) == "@" else st + v if m.group(2) == "+" else st - v


async def main():
    jobs = []
    for si, seg in enumerate(SEGMENTS):
        for li, ln in enumerate(seg.get("lines", [])):
            v, rate, pitch, _, _ = VOICES[ln["who"]]
            say = to_say(ln["say"] or ln["text"])
            key = hashlib.md5(f"{say}|{v}|{rate}|{pitch}".encode()).hexdigest()[:10]
            ln["mp3"] = os.path.join(OUT, f"{key}.mp3")
            if not os.path.exists(ln["mp3"]):
                jobs.append(tts(say, v, rate, pitch, ln["mp3"]))
    print("tts jobs:", len(jobs))
    for i in range(0, len(jobs), 8):
        await asyncio.gather(*jobs[i:i + 8])

    tl = {"segments": []}
    t = 0.0
    for si, seg in enumerate(SEGMENTS):
        lead = 2.6 if seg.get("card") and seg["shot"] not in ("black",) else 0.5
        if seg["shot"] == "chapter": lead = 1.0
        cur = lead
        lines = []
        for ln in seg.get("lines", []):
            v = VOICES[ln["who"]]
            x = fx(load(ln["mp3"]), v[3])
            wpath = ln["mp3"].replace(".mp3", f".{v[3] or 'dry'}.wav")
            wavfile.write(wpath, SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
            d = len(x) / SR
            lines.append({"who": ln["who"], "name": v[4], "text": ln["text"], "start": round(t + cur, 3),
                          "end": round(t + cur + d, 3), "wav": wpath})
            cur += d + ln["gap"]
        dur = max(seg.get("min", 3), cur + 0.15)
        sfx = []
        for off, name in seg.get("sfx", []):
            sfx.append({"t": round(t + anchor(off, dur, lines, t), 3), "name": name})
        tl["segments"].append({"i": si, "shot": seg["shot"], "params": seg.get("params", {}),
                               "card": seg.get("card"), "start": round(t, 3), "dur": round(dur, 3),
                               "amb": seg.get("amb", "none"), "music": seg.get("music", "none"),
                               "lines": lines, "sfx": sfx})
        t += dur
    tl["total"] = round(t, 3)
    with open(os.path.join(HERE, "build", "timeline.json"), "w", encoding="utf8") as f:
        json.dump(tl, f, ensure_ascii=False, indent=1)
    print("segments", len(tl["segments"]), "total seconds", round(t, 1), "=", f"{int(t // 60)}m{int(t % 60)}s")


asyncio.run(main())
