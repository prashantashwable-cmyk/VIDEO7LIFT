# -*- coding: utf-8 -*-
"""Synthesize score, ambience and SFX, mix with voice -> build/mix.wav (48k stereo)."""
import json, os
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
TL = json.load(open(os.path.join(HERE, "build", "timeline.json"), encoding="utf8"))
N = int((TL["total"] + 1) * SR)
rng = np.random.default_rng(7)


def bp(x, lo, hi, o=2):
    return sosfilt(butter(o, [lo, hi], btype="band", fs=SR, output="sos"), x)
def lp(x, f, o=2):
    return sosfilt(butter(o, f, btype="low", fs=SR, output="sos"), x)
def hp(x, f, o=2):
    return sosfilt(butter(o, f, btype="high", fs=SR, output="sos"), x)
def noise(n):
    return rng.standard_normal(n).astype(np.float32)
def tt(d):
    return np.arange(int(d * SR)) / SR
def env_ad(n, a, dcy):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / dcy)
def midi(m):
    return 440 * 2 ** ((m - 69) / 12)

IR = None
def reverb(x, sec=2.8, wet=0.35):
    global IR
    if IR is None or len(IR) != int(sec * SR):
        n = int(sec * SR); t = np.arange(n) / SR
        IR = (noise(n) * np.exp(-t * 6.9 / sec)).astype(np.float32)
        IR = lp(IR, 6000); IR /= np.sqrt(np.sum(IR ** 2))
    y = fftconvolve(x, IR)[: len(x)]
    return (1 - wet) * x + wet * y * 0.9


# ---------------- instruments ----------------
def piano(f, d=4.0, vel=0.5):
    t = tt(d)
    y = sum((1 / k ** 1.4) * np.sin(2 * np.pi * f * k * (1 + 0.0004 * k * k) * t) * np.exp(-t * (0.9 + k * 0.55)) for k in range(1, 8))
    y *= np.minimum(1, t / 0.004)
    return (vel * y).astype(np.float32)

def pad(freqs, d, att=1.5, rel=1.5, bright=1800, vol=0.12):
    t = tt(d); y = np.zeros_like(t)
    for f in freqs:
        for det in (-0.12, 0.0, 0.12):
            ph = rng.random() * 6.28
            ff = f * 2 ** (det / 12)
            # band-limited-ish saw via few harmonics
            y += sum(np.sin(2 * np.pi * ff * k * t + ph * k) / k for k in range(1, 9))
    y = lp(y, bright)
    e = np.minimum(1, t / att) * np.minimum(1, (d - t) / rel)
    return (vol * y * e / max(1, len(freqs))).astype(np.float32)

def drone(f, d, vol=0.2):
    t = tt(d)
    y = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.003 * t) + 0.3 * np.sin(2 * np.pi * f * 3.01 * t)
    y *= 0.7 + 0.3 * np.sin(2 * np.pi * 0.11 * t)
    e = np.minimum(1, t / 2) * np.minimum(1, (d - t) / 2)
    return (vol * y * e).astype(np.float32)

def kick(vol=0.9):
    t = tt(0.5); f = 50 + 90 * np.exp(-t * 30)
    return (vol * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)).astype(np.float32)

def tom(f=90, vol=0.5):
    t = tt(0.6); ff = f * (1 + 0.5 * np.exp(-t * 20))
    return (vol * np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.exp(-t * 6)).astype(np.float32)

def pluck(f, d=1.2, vol=0.25):
    t = tt(d)
    y = (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t) + 0.15 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 4.5)
    return (vol * y * np.minimum(1, t / 0.003)).astype(np.float32)

def add(buf, x, at):
    i = int(at * SR)
    if i >= len(buf) or i + len(x) <= 0: return
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), len(buf) - i)
    buf[i:i + n] += x[:n]


# ---------------- music per mood ----------------
Dm = [50, 53, 57]; Bb = [46, 50, 53]; F = [41, 45, 48, 53]; C = [48, 52, 55]; Gm = [43, 46, 50]
A = [45, 49, 52]; D = [50, 54, 57]; G = [43, 47, 50]; Bm = [47, 50, 54]; Em = [40, 43, 47]

def music_block(mood, d):
    out = np.zeros(int(d * SR) + SR, np.float32)
    if mood in ("none", None) or d <= 0: return out[: int(d * SR)]
    if mood == "dark":
        add(out, drone(midi(38), d + 1, 0.10), 0)
        add(out, pad([midi(n) for n in [50, 53, 57]], d + 1, 3, 2, 900, 0.07), 0)
        notes = [62, 65, 69, 67, 65, 62, 60, 62]
        for i, s in enumerate(np.arange(1.0, d, 2.6)):
            add(out, piano(midi(notes[i % len(notes)]), 4, 0.16), s)
    elif mood == "title":
        add(out, pad([midi(n) for n in [38, 50, 53, 57, 64]], d + 1, 2.5, 3, 2500, 0.16), 0)
        for i, n in enumerate([62, 69, 72, 74]):
            add(out, piano(midi(n), 5, 0.22), 2.2 + i * 0.9)
    elif mood == "calm":
        prog = [F, C, Dm, Bb]
        for i, s in enumerate(np.arange(0, d, 4.0)):
            ch = prog[i % 4]
            add(out, pad([midi(n) for n in ch], 4.6, 1.2, 1.2, 1400, 0.07), s)
            for j, n in enumerate(ch + [ch[0] + 12]):
                add(out, pluck(midi(n + 12), 1.5, 0.07), s + j * 0.5)
                add(out, pluck(midi(n + 12), 1.5, 0.05), s + 2 + j * 0.5)
    elif mood == "pulse":
        prog = [C, G, A[:1] + [48, 52], F]
        for i, s in enumerate(np.arange(0, d, 2.4)):
            ch = prog[i % 4]
            add(out, pad([midi(n) for n in ch], 2.8, 0.6, 0.8, 1600, 0.06), s)
            for j in range(8):
                add(out, pluck(midi(ch[j % 3] + 12), 0.5, 0.06), s + j * 0.3)
            for j in range(16):
                add(out, (hp(noise(int(0.04 * SR)), 6000) * np.exp(-np.arange(int(0.04 * SR)) / SR * 80) * 0.03).astype(np.float32), s + j * 0.15)
    elif mood == "tension":
        add(out, drone(midi(38), d + 1, 0.08), 0)
        for i, s in enumerate(np.arange(0, d, 0.333)):
            n = [38, 38, 41, 38, 39, 38, 41, 43][i % 8]
            add(out, (lp(pluck(midi(n), 0.4, 0.16), 900)).astype(np.float32), s)
        add(out, pad([midi(n) for n in [62, 63]], d + 1, 3, 2, 3000, 0.035), 0)
    elif mood == "dread":
        add(out, drone(midi(33), d + 1, 0.13), 0)
        add(out, pad([midi(n) for n in [69, 70, 75]], d + 1, 2, 2, 5000, 0.03), 0)
    elif mood == "hope":
        add(out, pad([midi(n) for n in [50, 54, 57, 62]], d + 1, 1.5, 2, 2200, 0.10), 0)
        for i, n in enumerate([66, 69, 74, 73, 71, 69]):
            add(out, piano(midi(n), 4, 0.2), 0.4 + i * 0.75)
    elif mood == "urgent":
        bpm = 120; b = 60 / bpm
        for i, s in enumerate(np.arange(0, d, b)):
            add(out, kick(0.5), s)
            if i % 2 == 1: add(out, tom(110, 0.25), s + b / 2)
        for i, s in enumerate(np.arange(0, d, b / 2)):
            n = [38, 38, 45, 38, 41, 38, 45, 43][i % 8]
            add(out, lp(pluck(midi(n), 0.3, 0.2), 1200).astype(np.float32), s)
        add(out, pad([midi(n) for n in [62, 65, 69]], d + 1, 2, 1, 2500, 0.06), 0)
    elif mood == "release":
        prog = [D, A, Bm, G]
        for i, s in enumerate(np.arange(0, d, 2.5)):
            ch = prog[i % 4]
            add(out, pad([midi(n) for n in ch + [ch[0] - 12]], 3.2, 0.8, 1.2, 2400, 0.12), s)
            add(out, piano(midi(ch[-1] + 12), 4, 0.22), s)
            add(out, piano(midi(ch[0] + 12), 4, 0.14), s + 1.25)
    elif mood in ("end", "end_tail"):
        prog = [D, A, Bm, G]; mel = [74, 73, 71, 69, 71, 73, 74, 76]
        for i, s in enumerate(np.arange(0, d, 3.0)):
            ch = prog[i % 4]
            add(out, pad([midi(n) for n in ch + [ch[0] - 12]], 3.6, 1.0, 1.5, 1800, 0.10), s)
            add(out, piano(midi(ch[0]), 4, 0.15), s); add(out, piano(midi(ch[1]), 4, 0.1), s + 0.75)
            add(out, piano(midi(mel[i % 8]), 4, 0.2), s + 1.5)
    return out[: int(d * SR)]


# ---------------- SFX ----------------
def sfx(name, extra=None):
    if name == "thunder":
        n = int(5 * SR); t = np.arange(n) / SR
        crack = hp(noise(n), 1500) * np.exp(-t * 18) * 0.6
        rum = lp(np.cumsum(noise(n)) * 0.02, 180) * (np.exp(-t * 0.8) * (1 + 0.6 * np.sin(2 * np.pi * 1.7 * t) * np.sin(2 * np.pi * 0.4 * t)))
        rum = rum / (np.max(np.abs(rum)) + 1e-6) * 0.8
        return (crack + rum * np.minimum(1, t / 0.15)).astype(np.float32)
    if name in ("ring", "ring1"):
        t = tt(0.4); burst = (np.sin(2 * np.pi * 400 * t) + np.sin(2 * np.pi * 450 * t)) * 0.18
        burst *= np.minimum(1, np.minimum(t, 0.4 - t) / 0.01)
        y = np.concatenate([burst, np.zeros(int(0.2 * SR)), burst]).astype(np.float32)
        if name == "ring1":
            click = (hp(noise(int(0.03 * SR)), 2000) * 0.3).astype(np.float32)
            y = np.concatenate([y, np.zeros(int(0.35 * SR)), click])
        return bp(y, 300, 3400).astype(np.float32)
    if name == "callend":
        parts = []
        for f in (620, 520, 420):
            t = tt(0.16); parts += [np.sin(2 * np.pi * f * t) * 0.2 * np.minimum(1, np.minimum(t, 0.16 - t) / 0.01), np.zeros(int(0.08 * SR))]
        return np.concatenate(parts).astype(np.float32)
    if name == "boom":
        t = tt(4); f = 30 + 50 * np.exp(-t * 3)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 0.9) * 0.9 + lp(noise(len(t)), 300) * np.exp(-t * 2) * 0.3
        return reverb(y.astype(np.float32), 3.5, 0.4).astype(np.float32)
    if name == "hit":
        t = tt(3); y = kick(0.8); y = np.pad(y, (0, len(t) - len(y)))
        y += np.sin(2 * np.pi * 220 * t) * np.exp(-t * 2.5) * 0.08 + np.sin(2 * np.pi * 331 * t) * np.exp(-t * 3) * 0.05
        return reverb(y.astype(np.float32), 3.0, 0.5).astype(np.float32)
    if name == "ping":
        t = tt(0.09); a = np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 40); b = np.sin(2 * np.pi * 1760 * t) * np.exp(-t * 40)
        return (np.concatenate([a, b]) * 0.12).astype(np.float32)
    if name == "bike":
        t = tt(3.0); rate = 28 - 14 * np.clip(t / 3, 0, 1); ph = np.cumsum(rate) / SR
        y = lp(noise(len(t)), 400) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * ph))) + 0.4 * np.sin(2 * np.pi * ph * 2)
        return (lp(y, 600) * 0.35 * np.minimum(1, t / 0.3) * np.minimum(1, (3 - t) / 1.0)).astype(np.float32)
    if name == "shutter":
        n = int(0.025 * SR); c = hp(noise(n), 1500) * np.exp(-np.arange(n) / SR * 200) * 0.3
        return np.concatenate([c, np.zeros(int(0.06 * SR)), c * 0.7]).astype(np.float32)
    if name == "vibrate":
        t = tt(0.45); return (np.sign(np.sin(2 * np.pi * 150 * t)) * 0.05 * lp(np.ones_like(t), 50)).astype(np.float32)
    if name == "liftdoor":
        t = tt(0.9); ding = (np.sin(2 * np.pi * 880 * t) + 0.6 * np.sin(2 * np.pi * 1318 * t)) * np.exp(-t * 3) * 0.12
        s = tt(1.4); slide = bp(noise(len(s)), 300, 2000) * np.sin(np.pi * s / 1.4) * 0.07
        return np.concatenate([ding, slide]).astype(np.float32)
    if name == "hum":
        t = tt(2.2); y = sum(np.sin(2 * np.pi * 100 * k * t) / k for k in range(1, 5)) * 0.05 * np.minimum(1, t / 0.5)
        return y.astype(np.float32)
    if name == "clunk":
        t = tt(1.5); y = lp(noise(len(t)), 200) * np.exp(-t * 10) * 0.9 + np.sin(2 * np.pi * 70 * t) * np.exp(-t * 6) * 0.6 + np.sin(2 * np.pi * 410 * t) * np.exp(-t * 4) * 0.06
        return y.astype(np.float32)
    if name == "heart":
        out = []
        for _ in range(7):
            t = tt(0.15); lub = np.sin(2 * np.pi * 55 * t) * np.exp(-t * 25) * 0.7
            out += [lub, np.zeros(int(0.12 * SR)), lub * 0.6, np.zeros(int(0.5 * SR))]
        return np.concatenate(out).astype(np.float32)
    if name == "steps":
        out = []
        for i in range(10):
            n = int(0.25 * SR); s = lp(noise(n), 500) * np.exp(-np.arange(n) / SR * 40) * 0.35
            out.append(s)
        return np.concatenate(out).astype(np.float32)
    if name == "beep":
        t = tt(0.12); return (np.sin(2 * np.pi * 2000 * t) * 0.1).astype(np.float32)
    if name == "tap":
        n = int(0.02 * SR); return (hp(noise(n), 2000) * np.exp(-np.arange(n) / SR * 300) * 0.2).astype(np.float32)
    if name == "stamp":
        t = tt(0.8); y = lp(noise(len(t)), 300) * np.exp(-t * 20) * 0.8 + np.sin(2 * np.pi * 80 * t) * np.exp(-t * 15) * 0.6
        return y.astype(np.float32)
    if name == "siren":
        d = extra or 4; t = tt(d); f = 700 + 500 * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 1.6 * t)))
        y = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.06
        return lp(y, 4000).astype(np.float32)
    return np.zeros(10, np.float32)


# ---------------- ambience ----------------
def amb_block(kind, d):
    n = int(d * SR)
    if kind in ("none", None) or n <= 0: return np.zeros(n, np.float32)
    t = np.arange(n) / SR
    if kind in ("rain", "rain_soft", "storm", "storm_in"):
        base = bp(noise(n), 400, 9000) * 0.06 + lp(noise(n), 500) * 0.05
        drops = np.zeros(n, np.float32); k = rng.integers(0, n, int(d * 120)); drops[k] = rng.random(len(k)) * 0.5
        drops = bp(drops, 1500, 7000)
        y = base + drops * 0.6
        if kind == "storm": y = y * 1.5 + lp(noise(n), 250) * 0.08 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * t))
        if kind == "rain_soft": y *= 0.5
        if kind == "storm_in": y = lp(y * 1.3, 700)
        return y.astype(np.float32)
    if kind == "wind":
        return (bp(noise(n), 150, 1200) * 0.05 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * t)) + lp(noise(n), 200) * 0.03).astype(np.float32)
    if kind == "office":
        y = lp(noise(n), 300) * 0.02
        cl = np.zeros(n, np.float32)
        for s in np.arange(0.5, d, 0.18):
            if rng.random() < 0.45: cl[int(s * SR)] = 0.25
        return (y + hp(cl, 2500) * 0.5).astype(np.float32)
    if kind == "night":
        y = lp(noise(n), 300) * 0.015
        for s in np.arange(0, d, 0.9):
            tc = tt(0.25); ch = np.sin(2 * np.pi * 4300 * tc) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 30 * tc))) * 0.012
            i = int(s * SR); m = min(len(ch), n - i)
            if m > 0: y[i:i + m] += ch[:m]
        return y.astype(np.float32)
    if kind == "home":
        return (lp(noise(n), 400) * 0.02).astype(np.float32)
    if kind == "evening":
        y = lp(noise(n), 400) * 0.025
        for s in np.arange(0.3, d, 1.3):
            if rng.random() < 0.6:
                tc = tt(0.18); f = 3000 + 1500 * np.sin(2 * np.pi * 6 * tc)
                ch = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tc / 0.18) * 0.02
                i = int(s * SR); m = min(len(ch), n - i)
                if m > 0: y[i:i + m] += ch[:m]
        return y.astype(np.float32)
    return np.zeros(n, np.float32)


def stitch(kind_key, builder, xf=1.2, gain=1.0):
    out = np.zeros(N, np.float32)
    segs = TL["segments"]; i = 0
    while i < len(segs):
        k = segs[i][kind_key]; j = i
        while j + 1 < len(segs) and segs[j + 1][kind_key] == k: j += 1
        st = segs[i]["start"]; en = segs[j]["start"] + segs[j]["dur"]
        blk = builder(k, en - st + xf)
        n = len(blk); e = np.ones(n, np.float32); f = int(xf * SR)
        if n > 2 * f: e[:f] = np.linspace(0, 1, f); e[-f:] = np.linspace(1, 0, f)
        add(out, blk * e * gain, st - (xf / 2 if i else 0))
        i = j + 1
    return out


print("music…")
music = stitch("music", music_block, 1.6)
music = reverb(music, 2.8, 0.3)
print("ambience…")
amb = stitch("amb", amb_block, 1.0)

print("voice + sfx…")
voice = np.zeros(N, np.float32); fx = np.zeros(N, np.float32)
for s in TL["segments"]:
    for l in s["lines"]:
        sr, x = wavfile.read(l["wav"]); add(voice, x.astype(np.float32) / 32768, l["start"])
    for e in s["sfx"]:
        extra = None
        if e["name"] == "siren" and len(s["lines"]) > 1:
            extra = s["lines"][1]["start"] - 0.4 - e["t"]
        add(fx, sfx(e["name"], extra), e["t"])
voice = reverb(voice, 0.9, 0.08)
fx = reverb(fx, 1.8, 0.2)

# sidechain duck music/amb under voice
envv = np.abs(voice); envv = lp(envv, 4)
envv = np.clip(envv / 0.04, 0, 1)
duck = 1 - 0.55 * envv
mixL = voice * 1.0 + music * duck * 0.9 + amb * (1 - 0.3 * envv) * 0.9 + fx * 0.9
# stereo width: music/amb slightly decorrelated
d = int(0.012 * SR)
music_r = np.concatenate([np.zeros(d, np.float32), music[:-d]])
amb_r = np.concatenate([amb[d // 2:], np.zeros(d // 2, np.float32)])
mixR = voice * 1.0 + music_r * duck * 0.9 + amb_r * (1 - 0.3 * envv) * 0.9 + fx * 0.9
st = np.stack([mixL, mixR], 1)
st = st[: int(TL["total"] * SR)]
fade = int(2 * SR); st[-fade:] *= np.linspace(1, 0, fade)[:, None]
st /= max(1e-6, np.max(np.abs(st))) / 0.95
wavfile.write(os.path.join(HERE, "build", "mix.wav"), SR, (st * 32767).astype(np.int16))
print("done", st.shape[0] / SR)
