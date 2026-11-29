# -*- coding: utf-8 -*-
"""Synthesize the score (with tanpura / santoor / tabla colours), ambience and SFX,
then mix under the Marathi voices -> build/mix.wav (48 kHz stereo)."""
import json, os
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, oaconvolve

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
TL = json.load(open(os.path.join(HERE, os.environ.get("TIMELINE", "build/timeline.json")), encoding="utf8"))
N = int((TL["total"] + 2) * SR)
rng = np.random.default_rng(7)


def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], btype="band", fs=SR, output="sos"), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, btype="low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, btype="high", fs=SR, output="sos"), x)
def noise(n): return rng.standard_normal(int(n)).astype(np.float32)
def tt(d): return np.arange(int(d * SR)) / SR
def midi(m): return 440 * 2 ** ((m - 69) / 12)
def f32(x): return np.asarray(x, dtype=np.float32)


_IR = {}
def reverb(x, sec=2.8, wet=0.35):
    if sec not in _IR:
        n = int(sec * SR); t = np.arange(n) / SR
        ir = noise(n) * np.exp(-t * 6.9 / sec); ir = lp(ir, 6000); _IR[sec] = f32(ir / np.sqrt(np.sum(ir ** 2)))
    y = oaconvolve(x, _IR[sec])[: len(x)]
    return f32((1 - wet) * x + wet * y * 0.9)


def add(buf, x, at):
    i = int(at * SR)
    if i >= len(buf) or i + len(x) <= 0: return
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), len(buf) - i)
    buf[i:i + n] += x[:n]


# ---------------- instruments ----------------
def piano(f, d=4.0, vel=0.5):
    t = tt(d)
    y = sum((1 / k ** 1.4) * np.sin(2 * np.pi * f * k * (1 + 0.0004 * k * k) * t) * np.exp(-t * (0.9 + k * 0.55)) for k in range(1, 8))
    return f32(vel * y * np.minimum(1, t / 0.004))

def pad(freqs, d, att=1.5, rel=1.5, bright=1800, vol=0.12):
    t = tt(d); y = np.zeros_like(t)
    for f in freqs:
        for det in (-0.1, 0.0, 0.1):
            ph = rng.random() * 6.28; ff = f * 2 ** (det / 12)
            y += sum(np.sin(2 * np.pi * ff * k * t + ph * k) / k for k in range(1, 7))
    y = lp(y, bright)
    e = np.minimum(1, t / att) * np.minimum(1, np.maximum(0, d - t) / rel)
    return f32(vol * y * e / max(1, len(freqs)))

def drone(f, d, vol=0.2):
    t = tt(d)
    y = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.003 * t) + 0.3 * np.sin(2 * np.pi * f * 3.01 * t)
    y *= 0.7 + 0.3 * np.sin(2 * np.pi * 0.11 * t)
    return f32(vol * y * np.minimum(1, t / 2) * np.minimum(1, np.maximum(0, d - t) / 2))

def tanpura(root, d, vol=0.08):
    """Pa - Sa' - Sa' - Sa cycle with jawari-like buzz."""
    out = np.zeros(int(d * SR) + SR * 4, np.float32)
    cyc = [root - 5, root + 12, root + 12, root]; per = 1.25
    for i, s in enumerate(np.arange(0, d, per)):
        f = midi(cyc[i % 4]); t = tt(4.5)
        y = sum((1 / k ** 0.75) * np.sin(2 * np.pi * f * k * t + 0.3 * np.sin(2 * np.pi * 0.7 * t * k)) * np.exp(-t * (0.35 + 0.05 * k)) for k in range(1, 14))
        add(out, f32(y * np.minimum(1, t / 0.02)), s)
    out = lp(out, 3200)[: int(d * SR)]
    e = np.minimum(1, tt(d) / 2) * np.minimum(1, np.maximum(0, d - tt(d)) / 2)
    return f32(vol * out * e)

def santoor(f, d=1.8, vel=0.18):
    t = tt(d); y = np.zeros_like(t)
    for det in (-0.0012, 0.0012):
        y += sum((1 / k) * np.sin(2 * np.pi * f * (1 + det) * k * (1 + 0.0008 * k) * t) * np.exp(-t * (2.2 + 1.2 * k)) for k in range(1, 6))
    click = np.zeros_like(t); n = int(0.004 * SR); click[:n] = hp(noise(n), 3000) * 0.3
    return f32(vel * (y * 0.5 + click) * np.minimum(1, t / 0.002))

def tabla(kind, vol=0.3):
    t = tt(0.6)
    if kind == "na":   y = np.sin(2 * np.pi * 520 * t) * np.exp(-t * 18) + 0.4 * np.sin(2 * np.pi * 1040 * t) * np.exp(-t * 30)
    elif kind == "tin": y = np.sin(2 * np.pi * 610 * t) * np.exp(-t * 26)
    elif kind == "ge":  f = 85 * (1 + 0.25 * (1 - np.exp(-t * 8))); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5)
    else:              y = np.sin(2 * np.pi * 95 * t) * np.exp(-t * 9) + 0.6 * np.sin(2 * np.pi * 520 * t) * np.exp(-t * 18)  # dha
    n = int(0.003 * SR); y[:n] += hp(noise(n), 2000) * 0.4
    return f32(vol * y)

def kick(vol=0.9):
    t = tt(0.5); f = 50 + 90 * np.exp(-t * 30)
    return f32(vol * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7))

def tom(f=90, vol=0.5):
    t = tt(0.6); ff = f * (1 + 0.5 * np.exp(-t * 20))
    return f32(vol * np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.exp(-t * 6))

def pluck(f, d=1.2, vol=0.25):
    t = tt(d)
    y = (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t) + 0.15 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 4.5)
    return f32(vol * y * np.minimum(1, t / 0.003))

def hat(vol=0.03):
    n = int(0.04 * SR); return f32(hp(noise(n), 7000) * np.exp(-np.arange(n) / SR * 90) * vol)


# ---------------- score ----------------
Dm = [50, 53, 57]; Bb = [46, 50, 53]; Fm = [41, 45, 48]; C = [48, 52, 55]; Gm = [43, 46, 50]
A = [45, 49, 52]; D = [50, 54, 57]; G = [43, 47, 50]; Bm = [47, 50, 54]; Em = [40, 43, 47]
DMAJ = [62, 64, 66, 69, 71, 74, 76, 78]  # bilawal-ish pentatonic-heavy line

def music_block(mood, d):
    L = int(d * SR); out = np.zeros(L + SR * 5, np.float32)
    if mood in ("none", None) or d <= 0: return out[:L]
    if mood == "dark":
        add(out, drone(midi(38), d + 1, 0.10), 0); add(out, pad([midi(n) for n in Dm], d + 1, 3, 2, 900, 0.07), 0)
        notes = [62, 65, 69, 67, 65, 62, 60, 62]
        for i, s in enumerate(np.arange(1.0, d, 2.6)): add(out, piano(midi(notes[i % 8]), 4, 0.15), s)
    elif mood == "title":
        add(out, pad([midi(n) for n in [38, 50, 53, 57, 64]], d + 1, 2.5, 3, 2500, 0.16), 0)
        add(out, tanpura(50, d, 0.05), 0)
        for i, n in enumerate([62, 69, 72, 74]): add(out, piano(midi(n), 5, 0.22), 2.2 + i * 0.9)
    elif mood == "tension":
        add(out, drone(midi(38), d + 1, 0.07), 0)
        for i, s in enumerate(np.arange(0, d, 0.36)):
            add(out, f32(lp(pluck(midi([38, 38, 41, 38, 39, 38, 41, 43][i % 8]), 0.4, 0.13), 900)), s)
        add(out, pad([midi(n) for n in [62, 63]], d + 1, 3, 2, 3000, 0.03), 0)
    elif mood == "chaos":
        add(out, drone(midi(37), d + 1, 0.06), 0)
        b = 60 / 138
        for i, s in enumerate(np.arange(0, d, b / 2)):
            add(out, f32(lp(pluck(midi([38, 50, 39, 51, 38, 50, 41, 53][i % 8]), 0.25, 0.11), 1500)), s); add(out, hat(0.025), s + b / 4)
            if i % 4 == 0: add(out, kick(0.3), s)
        add(out, pad([midi(n) for n in [62, 63, 68]], d + 1, 2, 2, 3500, 0.03), 0)
    elif mood == "sad":
        prog = [Dm, Bb, Gm, A]
        for i, s in enumerate(np.arange(0, d, 4.0)):
            ch = prog[i % 4]; add(out, pad([midi(n) for n in ch], 4.6, 1.5, 1.5, 1100, 0.07), s)
            add(out, piano(midi(ch[0] + 12), 4, 0.14), s); add(out, piano(midi(ch[2] + 12), 4, 0.10), s + 1.0); add(out, piano(midi(ch[1] + 24), 4, 0.09), s + 2.0)
    elif mood == "dread":
        add(out, drone(midi(33), d + 1, 0.12), 0); add(out, pad([midi(n) for n in [69, 70, 75]], d + 1, 2, 2, 5000, 0.025), 0)
        for s in np.arange(0.5, d, 1.6): add(out, f32(lp(tom(55, 0.18), 300)), s)
    elif mood == "decision":
        prog = [Dm, Bb, Fm, C]
        for i, s in enumerate(np.arange(0, d, 3.0)):
            ch = prog[i % 4]; add(out, pad([midi(n) for n in ch], 3.6, 1.2, 1.2, 1300 + 200 * i, 0.06 + 0.01 * i), s)
            add(out, piano(midi(ch[0] + 12), 4, 0.16), s); add(out, piano(midi(ch[2] + 12), 4, 0.12), s + 1.5)
        add(out, tanpura(50, d, 0.035), 0)
    elif mood == "hope":
        add(out, tanpura(50, d, 0.06), 0); add(out, pad([midi(n) for n in [50, 54, 57, 62]], d + 1, 2, 2, 2200, 0.08), 0)
        mel = [66, 69, 74, 73, 71, 69, 66, 64]
        for i, s in enumerate(np.arange(0.6, d, 2.2)): add(out, piano(midi(mel[i % 8]), 4, 0.15), s)
    elif mood == "bright":
        add(out, tanpura(50, d, 0.05), 0)
        prog = [D, G, A, D]; b = 60 / 92
        for i, s in enumerate(np.arange(0, d, b * 8)):
            ch = prog[i % 4]; add(out, pad([midi(n) for n in ch], b * 8 + 1, 1, 1.2, 1800, 0.06), s)
        theka = ["dha", "na", "na", "dha", "dha", "na", "na", "dha", "dha", "tin", "tin", "na", "na", "dha", "dha", "na"]
        for i, s in enumerate(np.arange(1.0, d, b / 2)): add(out, tabla(theka[i % 16], 0.12), s)
        arp = [62, 66, 69, 74, 69, 66, 71, 69]
        for i, s in enumerate(np.arange(0.5, d, b / 2)):
            if i % 16 < 12: add(out, santoor(midi(arp[i % 8] + 12 * (i // 32 % 2)), 1.6, 0.07), s)
    elif mood == "tech":
        b = 60 / 104
        for i, s in enumerate(np.arange(0, d, b / 2)):
            n = [50, 57, 62, 57, 53, 57, 62, 64][i % 8]; add(out, f32(lp(pluck(midi(n), 0.35, 0.07), 2500)), s)
            if i % 2 == 0: add(out, kick(0.22), s)
            add(out, hat(0.018), s + b / 4)
        add(out, pad([midi(n) for n in [50, 57, 62, 66]], d + 1, 2, 2, 2400, 0.05), 0)
    elif mood == "urgent":
        b = 60 / 120
        for i, s in enumerate(np.arange(0, d, b)):
            add(out, kick(0.45), s)
            if i % 2 == 1: add(out, tom(110, 0.22), s + b / 2)
        for i, s in enumerate(np.arange(0, d, b / 2)):
            add(out, f32(lp(pluck(midi([38, 38, 45, 38, 41, 38, 45, 43][i % 8]), 0.3, 0.17), 1200)), s)
        add(out, pad([midi(n) for n in [62, 65, 69]], d + 1, 2, 1, 2500, 0.05), 0)
    elif mood == "release":
        prog = [D, A, Bm, G]; add(out, tanpura(50, d, 0.04), 0)
        for i, s in enumerate(np.arange(0, d, 2.5)):
            ch = prog[i % 4]; add(out, pad([midi(n) for n in ch + [ch[0] - 12]], 3.2, 0.8, 1.2, 2400, 0.10), s)
            add(out, piano(midi(ch[-1] + 12), 4, 0.2), s); add(out, piano(midi(ch[0] + 12), 4, 0.13), s + 1.25)
    elif mood == "triumph":
        b = 60 / 96; prog = [D, Bm, G, A]
        add(out, tanpura(50, d, 0.04), 0)
        for i, s in enumerate(np.arange(0, d, b * 4)):
            ch = prog[i % 4]; add(out, pad([midi(n) for n in ch + [ch[0] - 12, ch[0] + 12]], b * 4 + 1, 0.4, 1.0, 3000, 0.11), s)
            add(out, kick(0.4), s); add(out, kick(0.3), s + b * 2)
            for k in range(8): add(out, santoor(midi(ch[k % 3] + 24), 1.2, 0.05), s + k * b / 2)
        theka = ["dha", "ge", "na", "dha", "ge", "na", "tin", "na"]
        for i, s in enumerate(np.arange(0, d, b / 2)): add(out, tabla(theka[i % 8], 0.10), s)
    elif mood in ("end", "end_tail"):
        prog = [D, A, Bm, G]; mel = [74, 73, 71, 69, 71, 73, 74, 76]
        add(out, tanpura(50, d, 0.05), 0)
        for i, s in enumerate(np.arange(0, d, 3.0)):
            ch = prog[i % 4]; add(out, pad([midi(n) for n in ch + [ch[0] - 12]], 3.6, 1.0, 1.5, 1800, 0.09), s)
            add(out, piano(midi(ch[0]), 4, 0.14), s); add(out, piano(midi(ch[1]), 4, 0.1), s + 0.75); add(out, piano(midi(mel[i % 8]), 4, 0.18), s + 1.5)
    return out[:L]


# ---------------- SFX ----------------
def tone(f, d, vol, shape="sin"):
    t = tt(d); y = np.sin(2 * np.pi * f * t) if shape == "sin" else np.sign(np.sin(2 * np.pi * f * t))
    return f32(vol * y * np.minimum(1, np.minimum(t, d - t) / 0.006))

def sfx(name, extra=None):
    if name == "vibrate":
        t = tt(0.5); return f32(lp(np.sign(np.sin(2 * np.pi * 160 * t)), 400) * 0.10 * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)) * np.minimum(1, np.minimum(t, 0.5 - t) / 0.02))
    if name in ("ring", "ring1"):
        t = tt(0.4); burst = (np.sin(2 * np.pi * 400 * t) + np.sin(2 * np.pi * 450 * t)) * 0.16 * np.minimum(1, np.minimum(t, 0.4 - t) / 0.01)
        return f32(bp(np.concatenate([burst, np.zeros(int(0.2 * SR)), burst]), 300, 3400))
    if name == "pop":
        t = tt(0.07); f = 700 + 900 * t / 0.07; return f32(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 40) * 0.16)
    if name == "switchoff":
        return np.concatenate([tone(950, 0.28, 0.12), tone(1400, 0.28, 0.12), tone(1800, 0.28, 0.12), np.zeros(int(0.3 * SR), np.float32)])
    if name == "beep": return tone(2000, 0.12, 0.09)
    if name == "chime":
        t = tt(1.4); y = (np.sin(2 * np.pi * 1318 * t) * np.exp(-t * 4) + np.sin(2 * np.pi * 1976 * np.maximum(0, t - 0.12)) * np.exp(-np.maximum(0, t - 0.12) * 4) * (t > 0.12)) * 0.09
        return f32(y)
    if name == "cash":
        t = tt(0.9); y = (np.sin(2 * np.pi * 1760 * t) * np.exp(-t * 7) + np.sin(2 * np.pi * 2637 * np.maximum(0, t - 0.09)) * np.exp(-np.maximum(0, t - 0.09) * 6) * (t > 0.09)) * 0.08
        return f32(y)
    if name == "alert":
        return np.concatenate([tone(880, 0.12, 0.1), np.zeros(int(0.05 * SR), np.float32), tone(1175, 0.12, 0.1)] * 3)
    if name == "tap":
        n = int(0.02 * SR); return f32(hp(noise(n), 2000) * np.exp(-np.arange(n) / SR * 300) * 0.18)
    if name == "shutter":
        n = int(0.025 * SR); c = hp(noise(n), 1500) * np.exp(-np.arange(n) / SR * 200) * 0.3
        return f32(np.concatenate([c, np.zeros(int(0.06 * SR)), c * 0.7]))
    if name == "whoosh":
        t = tt(0.9); y = noise(len(t)); out = np.zeros_like(t)
        for k in range(6):
            sl = slice(k * len(t) // 6, (k + 1) * len(t) // 6); lo = 300 + 600 * k; out[sl] = bp(y, lo, lo * 3)[sl]
        return f32(out * np.sin(np.pi * t / 0.9) ** 2 * 0.12)
    if name == "bike":
        t = tt(3.0); rate = 28 - 12 * np.clip(t / 3, 0, 1); ph = np.cumsum(rate) / SR
        y = lp(noise(len(t)), 400) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * ph))) + 0.4 * np.sin(2 * np.pi * ph * 2)
        return f32(lp(y, 600) * 0.3 * np.minimum(1, t / 0.3) * np.minimum(1, (3 - t) / 1.0))
    if name == "horn":
        t = tt(0.5); y = bp(np.sign(np.sin(2 * np.pi * 420 * t)) + np.sign(np.sin(2 * np.pi * 525 * t)), 300, 3000)
        return f32(y * 0.05 * np.minimum(1, np.minimum(t, 0.5 - t) / 0.02))
    if name == "siren":
        d = extra or 3.5; t = tt(d); f = 700 + 500 * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 1.6 * t)))
        return f32(lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.05, 4000))
    if name == "alarm":
        t = tt(3.0); y = sum(np.sin(2 * np.pi * f * t) for f in (2200, 2950, 3700)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 22 * t)))
        return f32(bp(y, 1500, 6000) * 0.035 * np.minimum(1, np.minimum(t, 3 - t) / 0.05))
    if name == "liftdoor":
        t = tt(0.9); ding = (np.sin(2 * np.pi * 880 * t) + 0.6 * np.sin(2 * np.pi * 1318 * t)) * np.exp(-t * 3) * 0.11
        s = tt(1.4); slide = bp(noise(len(s)), 300, 2000) * np.sin(np.pi * s / 1.4) * 0.06
        return f32(np.concatenate([ding, slide]))
    if name == "clunk":
        t = tt(1.5); return f32(lp(noise(len(t)), 200) * np.exp(-t * 10) * 0.9 + np.sin(2 * np.pi * 70 * t) * np.exp(-t * 6) * 0.6 + np.sin(2 * np.pi * 410 * t) * np.exp(-t * 4) * 0.05)
    if name == "power_off":
        t = tt(1.4); f = 120 * np.exp(-t * 2); return f32(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2) * 0.25 + lp(noise(len(t)), 300) * np.exp(-t * 6) * 0.1)
    if name == "heart":
        out = []
        for _ in range(8):
            t = tt(0.15); lub = np.sin(2 * np.pi * 55 * t) * np.exp(-t * 25) * 0.6
            out += [lub, np.zeros(int(0.12 * SR)), lub * 0.6, np.zeros(int(0.5 * SR))]
        return f32(np.concatenate(out))
    if name == "steps":
        out = []
        for i in range(10):
            n = int(0.28 * SR); out.append(lp(noise(n), 500) * np.exp(-np.arange(n) / SR * 40) * 0.3)
        return f32(np.concatenate(out))
    if name == "knock":
        out = []
        for i in range(3):
            n = int(0.22 * SR); t = np.arange(n) / SR; out.append(np.sin(2 * np.pi * 120 * t) * np.exp(-t * 30) * 0.5 + lp(noise(n), 800) * np.exp(-t * 50) * 0.3)
        return f32(np.concatenate(out))
    if name == "paper":
        t = tt(1.2); return f32(bp(noise(len(t)), 1500, 7000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 5 * t))) * np.sin(np.pi * t / 1.2) * 0.06)
    if name == "pen":
        t = tt(1.8); return f32(bp(noise(len(t)), 2500, 8000) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 7 * t))) * np.minimum(1, np.minimum(t, 1.8 - t) / 0.1) * 0.05)
    if name == "stamp":
        t = tt(0.8); return f32(lp(noise(len(t)), 300) * np.exp(-t * 20) * 0.8 + np.sin(2 * np.pi * 80 * t) * np.exp(-t * 15) * 0.6)
    if name == "applause":
        d = 6.0; L = int(d * SR); y = np.zeros(L, np.float32); t = np.arange(L) / SR
        env = np.minimum(1, t / 0.8) * np.minimum(1, (d - t) / 2.0)
        k = rng.integers(0, L - 2000, 2600)
        for i in k:
            n = 900; c = bp(noise(n), 800, 5000) * np.exp(-np.arange(n) / SR * 120); y[i:i + n] += c * rng.uniform(0.3, 1.0)
        return f32(y * env * 0.05)
    if name == "boom":
        t = tt(4); f = 30 + 50 * np.exp(-t * 3)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 0.9) * 0.9 + lp(noise(len(t)), 300) * np.exp(-t * 2) * 0.3
        return reverb(f32(y), 3.5, 0.4)
    if name == "hit":
        t = tt(3); y = kick(0.8); y = np.pad(y, (0, len(t) - len(y)))
        y = y + np.sin(2 * np.pi * 220 * t) * np.exp(-t * 2.5) * 0.08 + np.sin(2 * np.pi * 331 * t) * np.exp(-t * 3) * 0.05
        return reverb(f32(y), 3.0, 0.5)
    return np.zeros(10, np.float32)


# ---------------- ambience ----------------
def amb_block(kind, d):
    n = int(d * SR)
    if kind in ("none", None) or n <= 0: return np.zeros(n, np.float32)
    t = np.arange(n) / SR; y = np.zeros(n, np.float32)
    def sprinkle(fn, rate, vol=1.0):
        for s in np.arange(rng.random() * 2, d, 1 / rate):
            if rng.random() < 0.7: add(y, fn() * vol, s + rng.random() * 0.5)
    if kind in ("rain",):
        drops = np.zeros(n, np.float32); k = rng.integers(0, n, int(d * 120)); drops[k] = rng.random(len(k)) * 0.5
        y += f32(bp(noise(n), 400, 9000) * 0.05 + lp(noise(n), 500) * 0.04 + bp(drops, 1500, 7000) * 0.5)
    if kind == "night":
        y += f32(lp(noise(n), 300) * 0.012)
        def cricket():
            tc = tt(0.25); return f32(np.sin(2 * np.pi * 4300 * tc) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 30 * tc))) * 0.010)
        sprinkle(cricket, 1.1)
    if kind == "office":
        y += f32(lp(noise(n), 300) * 0.018 + np.sin(2 * np.pi * 100 * t) * 0.003)
        cl = np.zeros(n, np.float32)
        for s in np.arange(0.5, d, 0.17):
            if rng.random() < 0.35: cl[int(s * SR)] = 0.2
        y += f32(hp(cl, 2500) * 0.5)
    if kind in ("street", "heat"):
        y += f32(lp(noise(n), 350) * 0.05 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.07 * t)) + bp(noise(n), 500, 2500) * 0.008)
        sprinkle(lambda: sfx("horn") * rng.uniform(0.3, 0.8), 0.25)
        if kind == "heat":
            y += f32(bp(noise(n), 4500, 7000) * 0.012 * (0.5 + 0.5 * np.sin(2 * np.pi * 5 * t)))
            def crow():
                tc = tt(0.32); return f32(bp(noise(len(tc)) + np.sign(np.sin(2 * np.pi * 650 * tc)) * 0.6, 700, 2200) * np.sin(np.pi * tc / 0.32) * 0.025)
            sprinkle(lambda: np.concatenate([crow(), np.zeros(int(0.15 * SR), np.float32), crow()]), 0.18)
    if kind == "store":
        y += f32(lp(noise(n), 250) * 0.015 + sum(np.sin(2 * np.pi * 100 * k * t) / k for k in (1, 2, 3)) * 0.004)
        def clink():
            tc = tt(0.5); return f32(sum(np.sin(2 * np.pi * f * tc) for f in (1900, 2870, 4100)) * np.exp(-tc * 9) * 0.012)
        sprinkle(clink, 0.3)
    if kind == "site":
        y += f32(bp(noise(n), 150, 1200) * 0.04 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * t)))
        def clank():
            tc = tt(0.6); return f32((sum(np.sin(2 * np.pi * f * tc) for f in (520, 1310, 2100)) * np.exp(-tc * 8) * 0.03 + lp(noise(len(tc)), 2000) * np.exp(-tc * 40) * 0.1))
        sprinkle(clank, 0.7)
    if kind == "hospital":
        y += f32(lp(noise(n), 300) * 0.015)
        for s in np.arange(0.3, d, 1.0): add(y, tone(1000, 0.09, 0.03), s)
    if kind == "hall":
        mur = np.zeros(n, np.float32)
        for k in range(8):
            mur += f32(bp(noise(n), 250 + 60 * k, 900 + 80 * k) * (0.5 + 0.5 * np.sin(2 * np.pi * (0.3 + 0.13 * k) * t + k)))
        y += f32(mur * 0.008 + lp(noise(n), 200) * 0.01)
    if kind == "morning":
        y += f32(lp(noise(n), 400) * 0.02)
        def bird():
            tc = tt(0.18); f = 3000 + 1500 * np.sin(2 * np.pi * 6 * tc); return f32(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tc / 0.18) * 0.018)
        sprinkle(bird, 1.0)
        sprinkle(lambda: sfx("horn") * 0.25, 0.08)
    return y[:n]


TARGET = {  # block RMS (dBFS) per mood / ambience, before mix gains
    "music": {"dark": -27, "title": -25, "tension": -28, "chaos": -27, "sad": -27, "dread": -28, "decision": -26, "hope": -26,
              "bright": -27.5, "tech": -27.5, "urgent": -25, "release": -25, "triumph": -23.5, "end": -25, "end_tail": -26},
    "amb": {"night": -41, "rain": -32, "office": -37, "street": -34, "heat": -34, "store": -39, "site": -35, "hospital": -37, "hall": -35, "morning": -37},
}


def level(blk, key, k):
    tgt = TARGET[key].get(k)
    nz = blk[np.abs(blk) > 1e-5]
    if tgt is None or len(nz) < SR: return blk
    cur = 10 * np.log10(np.mean(nz.astype(np.float64) ** 2) + 1e-12)
    return f32(blk * 10 ** ((tgt - cur) / 20))


def stitch(kind_key, builder, xf=1.2):
    out = np.zeros(N, np.float32); segs = TL["segments"]; i = 0
    while i < len(segs):
        k = segs[i][kind_key]; j = i
        while j + 1 < len(segs) and segs[j + 1][kind_key] == k: j += 1
        st = segs[i]["start"]; en = segs[j]["start"] + segs[j]["dur"]
        blk = level(builder(k, en - st + xf), kind_key, k)
        n = len(blk); e = np.ones(n, np.float32); f = int(xf * SR)
        if n > 2 * f: e[:f] = np.linspace(0, 1, f); e[-f:] = np.linspace(1, 0, f)
        add(out, blk * e, st - (xf / 2 if i else 0))
        print(f"  {kind_key:5s} {k:9s} {st:7.1f}-{en:7.1f}")
        i = j + 1
    return out


print("music…"); music = reverb(stitch("music", music_block, 1.6), 2.8, 0.28)
print("ambience…"); amb = stitch("amb", amb_block, 1.0)
print("voice + sfx…")
voice = np.zeros(N, np.float32); fx = np.zeros(N, np.float32)
for s in TL["segments"]:
    for l in s["lines"]:
        sr, x = wavfile.read(l["wav"]); add(voice, x.astype(np.float32) / 32768, l["start"])
    for e in s["sfx"]:
        extra = None
        if e["name"] == "siren": extra = min(4.0, s["start"] + s["dur"] - e["t"])
        add(fx, sfx(e["name"], extra), e["t"])
voice = f32(hp(voice, 75))
voice = f32(voice + 0.22 * bp(voice, 2500, 6000))  # gentle presence lift for clarity on phone speakers
voice = reverb(voice, 0.9, 0.07)
fx = reverb(fx, 1.6, 0.18)

envv = np.clip(lp(np.abs(voice), 4) / 0.035, 0, 1)
duck = 1 - 0.6 * envv
d = int(0.012 * SR)
mus_r = np.concatenate([np.zeros(d, np.float32), music[:-d]]); amb_r = np.concatenate([amb[d // 2:], np.zeros(d // 2, np.float32)])
L_ = voice * 1.0 + music * duck * 0.85 + amb * (1 - 0.35 * envv) * 0.9 + fx * 0.85
R_ = voice * 1.0 + mus_r * duck * 0.85 + amb_r * (1 - 0.35 * envv) * 0.9 + fx * 0.85
st = np.stack([L_, R_], 1)[: int(TL["total"] * SR)]
fade = int(2.5 * SR); st[-fade:] *= np.linspace(1, 0, fade)[:, None]
st = np.tanh(st / (np.max(np.abs(st)) / 1.4)) / np.tanh(1.4) * 0.95
wavfile.write(os.path.join(HERE, "build", "mix.wav"), SR, (st * 32767).astype(np.int16))
print("done", round(st.shape[0] / SR, 1), "s")
