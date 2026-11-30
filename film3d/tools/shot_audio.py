# -*- coding: utf-8 -*-
"""Sound for a 3D shot: morning city ambience, a soft tanpura drone, and the voice lines placed in time.

usage: python3 film3d/tools/shot_audio.py LINES.json VOICE_DIR SECONDS OUT.wav [--drone-db -30]
  LINES.json  lines with an "at" time in seconds (same ids as the marathi-voice batch)
  VOICE_DIR   output folder of `marathi_voice.py batch` (lines/<id>.wav)
Writes a 48 kHz stereo WAV normalised to -16 LUFS. Needs numpy and ffmpeg.
"""
import argparse
import json
import subprocess
import wave
from pathlib import Path

import numpy as np

SR = 48000
rng = np.random.default_rng(11)


def read_wav(path):
    with wave.open(str(path), "rb") as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2:
            x = x.reshape(-1, 2).mean(axis=1)
        assert w.getframerate() == SR, f"{path}: expected {SR} Hz"
    return x


def traffic(n):
    """Distant traffic: brown noise low-passed, slowly swelling."""
    brown = np.cumsum(rng.normal(0, 1, n)).astype(np.float32)
    brown -= np.convolve(brown, np.ones(4801) / 4801, mode="same")   # remove drift
    brown /= np.max(np.abs(brown)) + 1e-9
    spec = np.fft.rfft(brown)
    f = np.fft.rfftfreq(n, 1 / SR)
    spec *= 1 / (1 + (f / 350.0) ** 4)
    rum = np.fft.irfft(spec, n).astype(np.float32)
    rum /= np.max(np.abs(rum)) + 1e-9
    t = np.arange(n) / SR
    return rum * (0.6 + 0.4 * np.sin(2 * np.pi * t / 7.3 + 1.0))


def birds(n):
    """Sparrow/myna-like chirps scattered in time, alternating left and right."""
    out = np.zeros((n, 2), np.float32)
    t_now = 0.3
    while t_now < n / SR - 0.4:
        dur = rng.uniform(0.05, 0.12)
        reps = rng.integers(2, 5)
        f0 = rng.uniform(2800, 4600)
        pan = rng.uniform(0.15, 0.85)
        for r in range(reps):
            m = int(dur * SR)
            tt = np.arange(m) / SR
            sweep = f0 * (1 + 0.35 * np.sin(np.pi * tt / dur)) * (1 + 0.04 * np.sin(2 * np.pi * 38 * tt))
            ph = 2 * np.pi * np.cumsum(sweep) / SR
            env = np.sin(np.pi * tt / dur) ** 2
            s = (np.sin(ph) + 0.25 * np.sin(2 * ph)) * env * rng.uniform(0.4, 1.0)
            i0 = int((t_now + r * dur * 1.3) * SR)
            if i0 + m >= n:
                break
            out[i0:i0 + m, 0] += s * (1 - pan)
            out[i0:i0 + m, 1] += s * pan
        t_now += rng.uniform(0.5, 1.6)
    return out


def tanpura(n, sa=138.6):
    """Pa-Sa'-Sa'-Sa plucks with long decays and a buzzy upper spectrum (jawari)."""
    out = np.zeros(n, np.float32)
    seq = [sa * 1.5 / 2, sa, sa, sa / 2]
    t_now, k = 0.0, 0
    while t_now < n / SR:
        f = seq[k % 4]
        m = min(int(4.5 * SR), n - int(t_now * SR))
        tt = np.arange(m) / SR
        tone = np.zeros(m, np.float32)
        for h in range(1, 14):
            amp = (1 / h) * (1 + 0.6 * np.sin(2 * np.pi * 0.7 * tt + h)) * np.exp(-tt * (0.35 + 0.05 * h))
            tone += amp * np.sin(2 * np.pi * f * h * tt * (1 + 0.0007 * np.sin(2 * np.pi * 0.2 * tt)))
        i0 = int(t_now * SR)
        out[i0:i0 + m] += tone * np.minimum(1, tt / 0.01)
        t_now += 1.15
        k += 1
    return out / (np.max(np.abs(out)) + 1e-9)


def db(x):
    return 10 ** (x / 20)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lines")
    ap.add_argument("voice_dir")
    ap.add_argument("seconds", type=float)
    ap.add_argument("out")
    ap.add_argument("--drone-db", type=float, default=-30)
    a = ap.parse_args()
    n = int(a.seconds * SR)
    mix = np.zeros((n, 2), np.float32)
    tr = traffic(n) * db(-28)
    mix += np.stack([tr, tr], axis=1)
    mix += birds(n) * db(-30)
    dr = tanpura(n) * db(a.drone_db)
    fade = np.minimum(1, np.arange(n) / (1.5 * SR))
    mix += np.stack([dr * fade, dr * fade], axis=1)
    data = json.loads(Path(a.lines).read_text(encoding="utf-8"))
    for ln in data["lines"]:
        v = read_wav(Path(a.voice_dir) / "lines" / f"{ln['id']}.wav") * db(-3)
        i0 = int(float(ln.get("at", 0)) * SR)
        m = min(len(v), n - i0)
        mix[i0:i0 + m] += np.stack([v[:m], v[:m]], axis=1)
    edge = int(0.4 * SR)
    mix[:edge] *= np.linspace(0, 1, edge)[:, None]
    mix[-edge:] *= np.linspace(1, 0, edge)[:, None]
    tmp = Path(a.out).with_suffix(".raw.wav")
    pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(tmp), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                    "-ar", str(SR), "-c:a", "pcm_s16le", a.out], check=True)
    tmp.unlink()
    print(f"wrote {a.out} ({a.seconds:.1f} s)")


if __name__ == "__main__":
    main()
