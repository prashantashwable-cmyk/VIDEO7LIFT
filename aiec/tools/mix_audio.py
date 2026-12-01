# -*- coding: utf-8 -*-
"""Score, ambience, SFX and dialogue mix for an AIEC timeline -> 48 kHz stereo WAV.

    python aiec/tools/mix_audio.py aiec/build/proof/timeline.json aiec/build/proof/mix.wav

Everything is synthesised (no sample libraries, nothing to license). Music and
ambience are generated per run of identical mood, cross-faded at changes, and
side-chain ducked under dialogue. Replace with a composed score when available:
drop a WAV path into a shot's "music_file" and it is used instead.
"""
import json, os, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
rng = np.random.default_rng(11)


def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], btype="band", fs=SR, output="sos"), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, btype="low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, btype="high", fs=SR, output="sos"), x)
def noise(n): return rng.standard_normal(n).astype(np.float32)
def tt(d): return np.arange(int(d * SR)) / SR
def midi(m): return 440 * 2 ** ((m - 69) / 12)


def add(buf, x, at):
    i = int(at * SR)
    if i >= len(buf) or i + len(x) <= 0:
        return
    if i < 0:
        x, i = x[-i:], 0
    n = min(len(x), len(buf) - i)
    buf[i:i + n] += x[:n]


_IR = {}
def reverb(x, sec=2.6, wet=0.3):
    if sec not in _IR:
        n = int(sec * SR); t = np.arange(n) / SR
        ir = lp(noise(n) * np.exp(-t * 6.9 / sec), 6500)
        _IR[sec] = (ir / np.sqrt(np.sum(ir ** 2))).astype(np.float32)
    return (1 - wet) * x + wet * fftconvolve(x, _IR[sec])[: len(x)] * 0.9


# ------------------------------------------------------------ instruments
def piano(f, d=4.0, vel=0.5):
    t = tt(d)
    y = sum((1 / k ** 1.4) * np.sin(2 * np.pi * f * k * (1 + 0.0004 * k * k) * t) * np.exp(-t * (0.9 + k * 0.55))
            for k in range(1, 8))
    return (vel * y * np.minimum(1, t / 0.004)).astype(np.float32)


def pad(freqs, d, att=1.5, rel=1.5, bright=1800, vol=0.12):
    t = tt(d); y = np.zeros_like(t)
    for f in freqs:
        for det in (-0.1, 0.0, 0.1):
            ff, ph = f * 2 ** (det / 12), rng.random() * 6.28
            y += sum(np.sin(2 * np.pi * ff * k * t + ph * k) / k for k in range(1, 9))
    e = np.minimum(1, t / att) * np.minimum(1, np.maximum(0, d - t) / rel)
    return (vol * lp(y, bright) * e / max(1, len(freqs))).astype(np.float32)


def drone(f, d, vol=0.2):
    t = tt(d)
    y = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.003 * t) + 0.3 * np.sin(2 * np.pi * f * 3.01 * t)
    y *= 0.7 + 0.3 * np.sin(2 * np.pi * 0.11 * t)
    return (vol * y * np.minimum(1, t / 2) * np.minimum(1, np.maximum(0, d - t) / 2)).astype(np.float32)


def pulse_hit(vol=0.5):
    t = tt(1.6); f = 45 + 70 * np.exp(-t * 18)
    return (vol * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2)).astype(np.float32)


def music_block(mood, d):
    out = np.zeros(int(d * SR) + SR, np.float32)
    if mood in (None, "none") or d <= 0:
        return out[: int(d * SR)]
    if mood == "dark":  # D minor, low drone, sparse piano
        add(out, drone(midi(38), d + 1, 0.09), 0)
        add(out, pad([midi(n) for n in (50, 53, 57)], d + 1, 3, 2, 900, 0.07), 0)
        for i, s in enumerate(np.arange(1.2, d, 2.4)):
            add(out, piano(midi((62, 65, 69, 67, 65, 62, 60, 62)[i % 8]), 4, 0.15), s)
        for s in np.arange(0.0, d, 4.8):
            add(out, pulse_hit(0.35), s)
    elif mood == "dread":
        add(out, drone(midi(33), d + 1, 0.12), 0)
        add(out, pad([midi(n) for n in (69, 70, 75)], d + 1, 2, 2, 5000, 0.028), 0)
        for s in np.arange(0.4, d, 0.9):  # heartbeat-like sub pulse
            add(out, pulse_hit(0.22), s)
    elif mood == "hope":  # D major lift into the reveal
        prog = [(50, 54, 57, 62), (45, 52, 57, 61), (47, 50, 54, 59), (43, 50, 55, 59)]
        mel = (74, 73, 71, 69, 71, 73, 74, 76)
        for i, s in enumerate(np.arange(0, d, 3.0)):
            ch = prog[i % 4]
            add(out, pad([midi(n) for n in ch + (ch[0] - 12,)], 3.6, 1.0, 1.5, 2200, 0.11), s)
            add(out, piano(midi(ch[1] + 12), 4, 0.13), s + 0.75)
            add(out, piano(midi(mel[i % 8]), 4, 0.2), s + 1.5)
    elif mood == "tension":  # D minor 8th-note ostinato, 100 bpm, high string pad
        beat = 60 / 100 / 2
        add(out, pad([midi(n) for n in (62, 65, 69)], d + 1, 2, 2, 2600, 0.05), 0)
        add(out, drone(midi(38), d + 1, 0.07), 0)
        for i, s in enumerate(np.arange(0, d, beat)):
            add(out, pluck(midi((50, 50, 57, 50, 53, 50, 57, 55)[i % 8]), 0.28, 0.16), s)
        for s in np.arange(0, d, beat * 8):
            add(out, pulse_hit(0.28), s)
    elif mood == "drive":  # forward motion: ostinato + soft kick + rising arpeggio, 112 bpm
        beat = 60 / 112
        prog = [(50, 57, 62, 65), (46, 53, 58, 62), (48, 55, 60, 64), (45, 52, 57, 61)]
        for b, s in enumerate(np.arange(0, d, beat)):
            ch = prog[(b // 4) % 4]
            add(out, kick(0.32), s)
            for k in range(2):
                add(out, pluck(midi(ch[0] - 12 + 12 * k), 0.25, 0.14), s + k * beat / 2)
            if b % 4 == 0:
                add(out, pad([midi(n) for n in ch[1:]], beat * 4 + 0.3, 0.3, 0.6, 2400, 0.07), s)
            add(out, pluck(midi(ch[(b % 3) + 1] + 12), 0.4, 0.07), s + beat * 0.5)
    elif mood == "finale":  # D major swell, wide pad, piano theme, low hits
        prog = [(50, 57, 62, 66), (47, 54, 59, 62), (43, 50, 55, 59), (45, 52, 57, 61)]
        mel = (74, 76, 78, 81, 79, 78, 76, 74)
        add(out, drone(midi(38), d + 1, 0.08), 0)
        for i, s in enumerate(np.arange(0, d, 4.0)):
            ch = prog[i % 4]
            add(out, pad([midi(n) for n in ch + (ch[0] - 12,)], 4.6, 1.2, 1.6, 3000, 0.13), s)
            add(out, pulse_hit(0.4), s)
            for k in range(2):
                add(out, piano(midi(mel[(2 * i + k) % 8]), 4, 0.22), s + 0.8 + k * 1.6)
    return out[: int(d * SR)]


def pluck(f, d=0.3, vol=0.15):
    t = tt(d)
    y = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.6 for k in range(1, 6)) * np.exp(-t * 9)
    return (vol * lp(y, 2400) * np.minimum(1, t / 0.003)).astype(np.float32)


def kick(vol=0.3):
    t = tt(0.4); f = 48 + 90 * np.exp(-t * 30)
    return (vol * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)).astype(np.float32)


def chime(notes, step=0.11, d=1.2, vol=0.12):
    out = np.zeros(int((step * len(notes) + d) * SR), np.float32)
    for i, m in enumerate(notes):
        t = tt(d); f = midi(m)
        y = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)) * np.exp(-t * 4)
        add(out, (vol * y).astype(np.float32), i * step)
    return out


# ------------------------------------------------------------ ambience
def amb_block(kind, d):
    n = int(d * SR)
    if kind in (None, "none") or n <= 0:
        return np.zeros(n, np.float32)
    t = np.arange(n) / SR
    if kind == "city_night":  # distant traffic wash + occasional horn
        y = lp(noise(n), 320) * 0.05 + bp(noise(n), 400, 2500) * 0.012 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.07 * t))
        for s in rng.uniform(1, max(1.5, d - 1), 2):
            h = tt(0.35); horn = (np.sin(2 * np.pi * 420 * h) + 0.6 * np.sin(2 * np.pi * 520 * h)) * 0.008
            add(y, lp(horn * np.minimum(1, np.minimum(h, 0.35 - h) / 0.05), 1500).astype(np.float32), s)
        return y.astype(np.float32)
    if kind == "night_room":  # fridge hum, faint crickets
        y = lp(noise(n), 200) * 0.012 + np.sin(2 * np.pi * 100 * t) * 0.003
        for s in np.arange(0, d, 1.1):
            c = tt(0.22); ch = np.sin(2 * np.pi * 4300 * c) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 28 * c))) * 0.006
            add(y, ch.astype(np.float32), s)
        return y.astype(np.float32)
    if kind == "shaft":  # hollow resonant air
        y = bp(noise(n), 60, 400) * 0.06 + bp(noise(n), 900, 1300) * 0.006
        return reverb(y.astype(np.float32), 3.5, 0.5).astype(np.float32)
    if kind == "lobby":  # quiet hall: room tone, fan hum, murmuring residents
        y = lp(noise(n), 250) * 0.012 + np.sin(2 * np.pi * 50 * t) * 0.002
        for s in np.arange(0.3, d, 0.55):
            if rng.random() < 0.6:
                m = int(rng.uniform(0.25, 0.6) * SR)
                env = np.sin(np.pi * np.arange(m) / m) ** 2 * (0.6 + 0.4 * np.sin(2 * np.pi * 5 * np.arange(m) / SR))
                v = bp(noise(m), rng.uniform(250, 400), rng.uniform(900, 1600)) * env * 0.02
                add(y, v.astype(np.float32), s)
        return reverb(y.astype(np.float32), 1.4, 0.35).astype(np.float32)
    if kind == "office_night":  # empty office at night: AC hum, PC fans, rare keys
        y = lp(noise(n), 400) * 0.01 + np.sin(2 * np.pi * 120 * t) * 0.0025 + bp(noise(n), 2000, 5000) * 0.0015
        for s in np.arange(0.5, d, 0.18):
            if rng.random() < 0.12:
                add(y, (hp(noise(160), 2500) * 0.04).astype(np.float32), s)
        return y.astype(np.float32)
    if kind == "office":
        y = lp(noise(n), 300) * 0.015
        for s in np.arange(0.5, d, 0.2):
            if rng.random() < 0.3:
                add(y, (hp(noise(200), 2500) * 0.05).astype(np.float32), s)
        return y.astype(np.float32)
    return np.zeros(n, np.float32)


# ------------------------------------------------------------ SFX
def sfx(name):
    if name == "vibrate":
        t = tt(0.5); y = np.sign(np.sin(2 * np.pi * 165 * t)) * 0.07 * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t))
        rattle = hp(noise(len(t)), 1500) * 0.02 * (np.sin(2 * np.pi * 165 * t) > 0.9)
        return lp(y + rattle, 2500).astype(np.float32)
    if name == "pickup":
        n = int(0.05 * SR); c = hp(noise(n), 1800) * np.exp(-np.arange(n) / SR * 120) * 0.25
        return np.concatenate([c, np.zeros(int(0.1 * SR)), c * 0.5]).astype(np.float32)
    if name == "clunk":
        t = tt(2.0)
        y = lp(noise(len(t)), 200) * np.exp(-t * 8) * 0.9 + np.sin(2 * np.pi * 62 * t) * np.exp(-t * 5) * 0.7 + \
            np.sin(2 * np.pi * 410 * t) * np.exp(-t * 3) * 0.05
        return reverb(y.astype(np.float32), 3.0, 0.45).astype(np.float32)
    if name == "whoosh":
        t = tt(1.6); f = np.linspace(300, 3500, len(t))
        y = bp(noise(len(t)), 200, 6000) * np.sin(np.pi * t / 1.6) ** 2 * 0.12
        shimmer = sum(np.sin(2 * np.pi * midi(m) * t) for m in (74, 78, 81, 86)) * np.exp(-((t - 1.0) ** 2) / 0.08) * 0.02
        return (y + shimmer).astype(np.float32)
    if name == "rewind":  # tape rewind: falling chirps over a hiss sweep
        t = tt(1.35)
        y = bp(noise(len(t)), 800, 7000) * 0.05 * np.minimum(1, t / 0.1)
        for s in np.arange(0, 1.3, 0.09):
            c = tt(0.06); f = np.linspace(2400, 900, len(c))
            add(y, (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.035).astype(np.float32), s)
        return y.astype(np.float32)
    if name == "ui_tick":
        n = int(0.03 * SR); c = np.sin(2 * np.pi * 2100 * np.arange(n) / SR) * np.exp(-np.arange(n) / SR * 160) * 0.08
        return c.astype(np.float32)
    if name == "alert":
        return chime((81, 76, 81, 76), 0.16, 0.5, 0.11)
    if name == "notify":
        return chime((76, 83), 0.12, 0.9, 0.11)
    if name == "scan":
        t = tt(0.12); b = np.sin(2 * np.pi * 1650 * t) * 0.07 * np.minimum(1, (0.12 - t) / 0.02)
        return np.concatenate([b, np.zeros(int(0.05 * SR))]).astype(np.float32)
    if name == "shutter":
        n = int(0.02 * SR); c = hp(noise(n), 2000) * np.exp(-np.arange(n) / SR * 200) * 0.25
        return np.concatenate([c, np.zeros(int(0.07 * SR)), c * 0.7]).astype(np.float32)
    if name == "sync":
        return chime((69, 73, 76, 81, 85), 0.09, 0.7, 0.08)
    if name == "success":
        return chime((74, 78, 81, 86), 0.08, 1.2, 0.1)
    if name == "ding":  # lift arrival
        return reverb(chime((84, 79), 0.45, 2.0, 0.14), 1.6, 0.3).astype(np.float32)
    if name == "doors":
        t = tt(1.6)
        y = lp(noise(len(t)), 300) * 0.08 + np.sin(2 * np.pi * 95 * t) * 0.012
        e = np.minimum(1, t / 0.15) * np.minimum(1, (1.6 - t) / 0.3)
        return (y * e).astype(np.float32)
    return np.zeros(10, np.float32)


# ------------------------------------------------------------ mix
def stitch(shots, key, builder, total, xf=1.2):
    out = np.zeros(total, np.float32)
    i = 0
    while i < len(shots):
        k, j = shots[i].get(key), i
        while j + 1 < len(shots) and shots[j + 1].get(key) == k:
            j += 1
        st, en = shots[i]["start"], shots[j]["start"] + shots[j]["dur"]
        blk = builder(k, en - st + xf)
        e = np.ones(len(blk), np.float32); f = int(xf * SR)
        if len(blk) > 2 * f:
            e[:f] = np.linspace(0, 1, f); e[-f:] = np.linspace(1, 0, f)
        if i == 0:
            e[:f] = 1.0
        add(out, blk * e, st - (xf / 2 if i else 0))
        i = j + 1
    return out


def level(x, target_db=-19.0, max_gain_db=8.0):
    """Even out voices: gated speech RMS -> target (female TTS voices come out ~4 dB quieter)."""
    a = np.abs(x)
    env = lp(a, 10)
    gate = env > 10 ** (-40 / 20)
    if gate.sum() < SR * 0.2:
        return x
    rms = np.sqrt(np.mean(x[gate] ** 2))
    g = min(10 ** (max_gain_db / 20), 10 ** (target_db / 20) / max(rms, 1e-6))
    return (x * g).astype(np.float32)


def mix(tl_path, out_path):
    tl = json.load(open(tl_path, encoding="utf8"))
    shots, total = tl["shots"], int(round(tl["total"] * SR))
    music = reverb(stitch(shots, "music", music_block, total, 1.6), 2.8, 0.3)
    amb = stitch(shots, "amb", amb_block, total, 0.8)
    voice = np.zeros(total, np.float32)
    fx = np.zeros(total, np.float32)
    for s in shots:
        for l in s["lines"]:
            wav = l["wav"] if os.path.isabs(l["wav"]) else os.path.join(REPO, l["wav"])
            _, x = wavfile.read(wav)
            add(voice, level(x.astype(np.float32) / 32768), l["start"])
        for off, name in s.get("sfx", []):
            add(fx, sfx(name), s["start"] + off)
    voice = reverb(voice, 0.8, 0.07)
    env = np.clip(lp(np.abs(voice), 4) / 0.035, 0, 1)
    duck = 1 - 0.6 * env
    d = int(0.011 * SR)
    L = voice + music * duck * 0.85 + amb * (1 - 0.35 * env) + fx * 0.9
    R = voice + np.concatenate([np.zeros(d, np.float32), music[:-d]]) * duck * 0.85 + \
        np.concatenate([amb[d // 2:], np.zeros(d // 2, np.float32)]) * (1 - 0.35 * env) + fx * 0.9
    st = np.stack([L, R], 1)
    fade = int(1.5 * SR)
    st[-fade:] *= np.linspace(1, 0, fade)[:, None]
    st /= max(1e-6, np.max(np.abs(st))) / 0.95
    wavfile.write(out_path, SR, (st * 32767).astype(np.int16))
    print("mix", out_path, st.shape[0] / SR, "s")


if __name__ == "__main__":
    mix(sys.argv[1], sys.argv[2])
