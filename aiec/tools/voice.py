# -*- coding: utf-8 -*-
"""Marathi voice generation shared by the proof and the full film.

Engines
  edge     Microsoft Edge neural voices (mr-IN-Manohar / mr-IN-Aarohi) via the
           free edge-tts client. Needs internet. Used here as the scratch/temp
           track so timing, lip-sync and edit can be locked.
  indicf5  AI4Bharat IndicF5, fully local (run on the production PC with a GPU).
           Needs a licensed reference clip + its exact transcript per voice:
           set AIEC_REF_<VOICE_ID>=path.wav and AIEC_REF_<VOICE_ID>_TEXT="...".

Every line is cached by a hash of (engine, text, voice settings) so re-runs only
synthesize changed lines.
"""
import asyncio, hashlib, os, subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000

# id: (edge voice, rate, pitch, fx, gender, description)
VOICES = {
    "NARRATOR_M": ("mr-IN-ManoharNeural", "+0%", "-5Hz", None, "M", "Main male narrator, warm documentary"),
    "NARRATOR_F": ("mr-IN-AarohiNeural", "+0%", "-2Hz", None, "F", "Female narrator, clear and calm"),
    "RAJESH":     ("mr-IN-ManoharNeural", "-4%", "-13Hz", None, "M", "MD, 50, tired but composed"),
    "VIKRAM":     ("mr-IN-ManoharNeural", "+4%", "-4Hz", None, "M", "Service manager, brisk"),
    "SANTOSH":    ("mr-IN-ManoharNeural", "+6%", "+6Hz", None, "M", "Field technician, young, earnest"),
    "AMIT":       ("mr-IN-ManoharNeural", "+2%", "+2Hz", None, "M", "Project engineer"),
    "ROHAN":      ("mr-IN-ManoharNeural", "+8%", "+4Hz", None, "M", "Sales executive, energetic"),
    "MAHESH":     ("mr-IN-ManoharNeural", "-2%", "-6Hz", None, "M", "Inventory manager"),
    "ASHOK":      ("mr-IN-ManoharNeural", "-6%", "-9Hz", None, "M", "Safety auditor, grave"),
    "DESHMUKH":   ("mr-IN-ManoharNeural", "-12%", "-10Hz", None, "M", "Society secretary, 65"),
    "SUNIL":      ("mr-IN-ManoharNeural", "-1%", "-3Hz", None, "M", "Modernization specialist"),
    "SNEHA":      ("mr-IN-AarohiNeural", "-2%", "-3Hz", None, "F", "Accounts / AMC"),
    "POOJA":      ("mr-IN-AarohiNeural", "+6%", "+3Hz", None, "F", "Helpdesk / dispatch"),
    "POOJA_PHONE":("mr-IN-AarohiNeural", "+12%", "+3Hz", "phone", "F", "Pooja heard over the phone"),
    "CUSTOMER":   ("mr-IN-ManoharNeural", "-3%", "+0Hz", None, "M", "Prospect / customer (supporting)"),
    "KAVITA":     ("mr-IN-AarohiNeural", "+0%", "-1Hz", None, "F", "HR / payroll"),
}


def _band(x, lo, hi, order=4):
    return sosfilt(butter(order, [lo, hi], btype="band", fs=SR, output="sos"), x)


def apply_fx(x, kind):
    if kind == "phone":
        y = np.tanh(_band(x, 320, 3400) * 2.2) / 1.25
        return y.astype(np.float32)
    return x.astype(np.float32)


def _decode(path):
    wav = path + ".dec.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), wav], check=True)
    _, x = wavfile.read(wav)
    os.remove(wav)
    x = x.astype(np.float32) / 32768.0
    idx = np.where(np.abs(x) > 0.01)[0]
    if len(idx):  # trim leading/trailing silence, keep a natural tail
        x = x[max(0, idx[0] - int(0.03 * SR)): idx[-1] + int(0.12 * SR)]
    return x


async def _edge(text, voice, rate, pitch, out):
    import edge_tts
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    for attempt in range(5):
        try:
            await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, proxy=proxy).save(out)
            if os.path.getsize(out) > 1000:
                return
        except Exception as e:  # network hiccup: back off and retry
            print("edge-tts retry", attempt + 1, e)
        await asyncio.sleep(2 * (attempt + 1))
    raise RuntimeError("edge-tts failed: " + text)


def _indicf5(text, who, out):
    ref = os.environ.get(f"AIEC_REF_{who}")
    ref_text = os.environ.get(f"AIEC_REF_{who}_TEXT")
    if not ref or not ref_text:
        raise SystemExit(f"IndicF5 needs AIEC_REF_{who} (wav) and AIEC_REF_{who}_TEXT (its transcript)")
    from transformers import AutoModel  # local install: pip install git+https://github.com/AI4Bharat/IndicF5.git
    global _F5
    if "_F5" not in globals():
        _F5 = AutoModel.from_pretrained("ai4bharat/IndicF5", trust_remote_code=True)
    audio = _F5(text, ref_audio_path=ref, ref_text=ref_text)
    audio = np.asarray(audio)
    audio = audio / 32768.0 if audio.dtype == np.int16 else audio.astype(np.float32)
    wavfile.write(out, 24000, (np.clip(audio, -1, 1) * 32767).astype(np.int16))


def synthesize(lines, out_dir, engine=None):
    """lines: list of dicts with who/text. Adds 'wav' and 'dur' to each line."""
    engine = engine or os.environ.get("AIEC_TTS", "edge")
    os.makedirs(out_dir, exist_ok=True)
    jobs = []
    for ln in lines:
        v, rate, pitch, fx, *_ = VOICES[ln["who"]]
        key = hashlib.md5(f"{engine}|{ln['text']}|{v}|{rate}|{pitch}|{fx}".encode()).hexdigest()[:12]
        ln["_raw"] = os.path.join(out_dir, f"{ln['who']}_{key}.{'mp3' if engine == 'edge' else 'raw.wav'}")
        ln["wav"] = os.path.join(out_dir, f"{ln['who']}_{key}.wav")
        if not os.path.exists(ln["_raw"]):
            if engine == "edge":
                jobs.append(_edge(ln["text"], v, rate, pitch, ln["_raw"]))
            else:
                _indicf5(ln["text"], ln["who"], ln["_raw"])

    async def run_all():
        for i in range(0, len(jobs), 6):
            await asyncio.gather(*jobs[i:i + 6])
    if jobs:
        asyncio.run(run_all())

    for ln in lines:
        x = apply_fx(_decode(ln["_raw"]), VOICES[ln["who"]][3])
        wavfile.write(ln["wav"], SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
        ln["dur"] = round(len(x) / SR, 3)
        del ln["_raw"]
    return lines
