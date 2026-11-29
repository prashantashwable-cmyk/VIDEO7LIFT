#!/usr/bin/env python3
"""Original procedural score + sound design for the film, timed to the timeline.

Musical idea: a Bhupali (D E F# A B, pentatonic) "trust" theme on piano over a
tanpura drone and soft string pads. Each act has its own cue; key story beats
(title hit, inspection failure, first lift ride, final word) get accents.

If any audio file exists in assets/music/ it is used instead of the generated
score (so a licensed track can be dropped in).

Writes build/audio/music.wav, build/audio/sfx.wav (48 kHz stereo float WAV).
"""
import json, sys
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile

sys.path.insert(0, str(Path(__file__).parent))
import timeline  # noqa: E402

SR = 48000
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build/audio"
rng = np.random.default_rng(7)


def hz(note):
    names = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
    n, o = note[:-1], int(note[-1])
    return 440.0 * 2 ** ((names[n] + 12 * (o + 1) - 69) / 12)


def env_adsr(n, a, d, s, r, sr=SR):
    a, d, r = int(a * sr), int(d * sr), int(r * sr)
    sus = max(n - a - d - r, 0)
    e = np.concatenate([np.linspace(0, 1, max(a, 1)), np.linspace(1, s, max(d, 1)),
                        np.full(sus, s), np.linspace(s, 0, max(r, 1))])
    return e[:n] if len(e) >= n else np.pad(e, (0, n - len(e)))


def add(buf, x, t, gain=1.0, pan=0.0):
    """Mix mono or stereo x into stereo buf at time t (seconds)."""
    i = int(t * SR)
    if i >= len(buf) or i + len(x) <= 0:
        return
    if x.ndim == 1:
        l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        x = np.stack([x * l * 1.414, x * r * 1.414], 1)
    if i < 0:
        x, i = x[-i:], 0
    n = min(len(x), len(buf) - i)
    buf[i:i + n] += x[:n] * gain


# ---------------------------------------------------------------- instruments
def piano(f, dur, vel=0.7):
    n = int((dur + 2.5) * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    B = 0.00035
    for k in range(1, 14):
        fk = k * f * np.sqrt(1 + B * k * k)
        if fk > 16000:
            break
        amp = (1 / k ** 1.25) * (0.6 + 0.4 * vel) * np.exp(-(k - 1) * (1 - vel) * 0.25)
        dec = np.exp(-t * (0.9 + 0.35 * k) * (220 / max(f, 110)) ** 0.25) * 0.65 + np.exp(-t * 7 * k ** 0.5) * 0.35
        out += amp * np.sin(2 * np.pi * fk * t + rng.uniform(0, 6.28)) * dec
    hammer = rng.normal(0, 1, int(0.012 * SR)) * np.linspace(1, 0, int(0.012 * SR)) * 0.08 * vel
    out[:len(hammer)] += signal.lfilter(*signal.butter(2, 3000 / (SR / 2)), hammer)
    rel = np.ones(n)
    k0 = int(dur * SR)
    rel[k0:] = np.exp(-np.arange(n - k0) / SR * 3.5)
    out *= rel * np.minimum(1, t / 0.004)
    return out * 0.35


def bell(f, dur=4.0, amp=0.25):
    n = int(dur * SR); t = np.arange(n) / SR
    parts = [(1, 1.0, 1.2), (2.0, 0.5, 1.8), (2.76, 0.35, 2.5), (5.4, 0.18, 4.0), (8.93, 0.08, 6.0)]
    out = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in parts)
    return out * amp * np.minimum(1, t / 0.002)


def pad(freqs, dur, amp=0.12, bright=0.5, attack=1.6, release=2.2):
    n = int((dur + release) * SR); t = np.arange(n) / SR
    out = np.zeros((n, 2))
    for f in freqs:
        for det, pan in ((-7, -0.6), (0, 0.0), (7, 0.6)):
            fd = f * 2 ** (det / 1200)
            vib = 1 + 0.0025 * np.sin(2 * np.pi * (4.6 + rng.uniform(-.4, .4)) * t + rng.uniform(0, 6))
            ph = 2 * np.pi * fd * np.cumsum(vib) / SR
            w = np.zeros(n)
            for k in range(1, 9):
                if fd * k > 9000:
                    break
                w += np.sin(k * ph) / k ** (1.6 - bright * 0.6)
            l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
            out[:, 0] += w * l; out[:, 1] += w * r
    e = env_adsr(n, attack, 0.5, 0.85, release)
    out *= e[:, None] * amp / (len(freqs) * 2.2)
    b, a = signal.butter(2, (900 + 2600 * bright) / (SR / 2))
    return signal.lfilter(b, a, out, axis=0)


def tanpura_note(f, dur=4.2):
    n = int(dur * SR); t = np.arange(n) / SR
    out = np.zeros(n)
    nc = 2 + 16 * (1 - np.exp(-t / 1.2))  # jawari: formant sweeps up the harmonics
    for k in range(1, 26):
        if f * k > 12000:
            break
        g = np.exp(-((k - nc) ** 2) / 10.0)
        a = (1 / k ** 0.9) * (0.35 + 0.9 * g)
        out += a * np.sin(2 * np.pi * f * k * t + rng.uniform(0, 6.28)) * np.exp(-t * (0.55 + 0.03 * k))
    return out * np.minimum(1, t / 0.01) * 0.09


def thump(f=52, dur=0.7, amp=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    fr = f * (1 + 1.5 * np.exp(-t * 30))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 7) * amp


def tabla(kind, amp=0.2):
    n = int(0.5 * SR); t = np.arange(n) / SR
    if kind == "ge":   # bayan, gliding bass
        fr = 95 * (1 - 0.25 * (1 - np.exp(-t * 6)))
        x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 6)
    elif kind == "na":
        x = sum(a * np.sin(2 * np.pi * 560 * r * t) for r, a in ((1, 1), (2.03, .5), (2.98, .3))) * np.exp(-t * 18)
        x += rng.normal(0, 1, n) * np.exp(-t * 120) * 0.2
    else:              # tin / ti
        x = np.sin(2 * np.pi * 760 * t) * np.exp(-t * 30) + rng.normal(0, 1, n) * np.exp(-t * 200) * 0.15
    return x * amp


def noise(n, color="white"):
    w = rng.normal(0, 1, n)
    if color == "pink":
        b = [0.049922035, -0.095993537, 0.050612699, -0.004408786]
        a = [1, -2.494956002, 2.017265875, -0.522189400]
        w = signal.lfilter(b, a, w) * 4
    elif color == "brown":
        w = np.cumsum(w); w = signal.lfilter([1, -1], [1, -0.995], w) * 0.05
    return w


def bandpass(x, lo, hi, order=2):
    b, a = signal.butter(order, [lo / (SR / 2), min(hi, SR / 2 - 100) / (SR / 2)], btype="band")
    return signal.lfilter(b, a, x, axis=0)


def reverb_ir(rt=2.6, sr=SR):
    n = int(rt * sr)
    t = np.arange(n) / sr
    ir = np.zeros((n, 2))
    for c in range(2):
        x = rng.normal(0, 1, n) * np.exp(-6.9 * t / rt)
        # darker tail
        x = signal.lfilter(*signal.butter(1, 6000 / (sr / 2)), x)
        ir[:, c] = x
    ir[:int(0.012 * sr)] *= 0.2
    return ir / np.sqrt((ir ** 2).sum(0))


def apply_reverb(dry, wet=0.28, rt=2.6):
    ir = reverb_ir(rt)
    w = np.stack([signal.oaconvolve(dry[:, c], ir[:, c])[:len(dry)] for c in range(2)], 1)
    return dry * (1 - wet) + w * wet * 1.6


# ---------------------------------------------------------------- composition
BPM = 72
BEAT = 60 / BPM
CH = {  # chord voicings (pad) — D major palette
    "D": ["D3", "A3", "D4", "F#4", "A4"], "Dadd9": ["D3", "A3", "E4", "F#4", "A4"],
    "Bm": ["B2", "F#3", "B3", "D4", "F#4"], "Bm7": ["B2", "F#3", "A3", "D4", "F#4"],
    "G": ["G2", "D3", "B3", "D4", "G4"], "Gmaj7": ["G2", "D3", "B3", "F#4", "A4"],
    "A": ["A2", "E3", "A3", "C#4", "E4"], "Asus": ["A2", "E3", "A3", "D4", "E4"],
    "Em": ["E2", "B2", "G3", "B3", "E4"], "F#sus": ["F#2", "C#3", "F#3", "B3", "C#4"],
    "F#m": ["F#2", "C#3", "A3", "C#4", "F#4"], "D/F#": ["F#2", "D3", "A3", "D4", "F#4"],
}
PROG = {
    "hope": ["D", "Bm7", "Gmaj7", "Asus"],
    "hope2": ["D/F#", "G", "Bm", "A"],
    "ten": ["Dadd9", "Bm7", "G", "A"],
    "ten2": ["Gmaj7", "D/F#", "Em", "Asus"],
    "tension": ["Bm", "G", "Em", "F#sus"],
    "fresh": ["D", "Asus", "Bm7", "G"],
    "rise": ["G", "A", "Bm", "D/F#"],
    "home": ["D", "Bm7", "G", "A"],
}
THEME_A = [("F#4", 1), ("A4", 1), ("B4", 2), ("A4", 1), ("F#4", 1), ("E4", 2), ("D4", 1), ("E4", 1), ("F#4", 1), ("A4", 1), ("F#4", 4)]
THEME_B = [("A4", 1), ("B4", 1), ("D5", 2), ("B4", 1), ("A4", 1), ("F#4", 2), ("E4", 1), ("F#4", 1), ("E4", 1), ("D4", 1), ("D4", 4)]

CUES = {  # seq -> (progression, layers, level)
    "cold": ("hope", {"drone", "pad_soft", "sparse"}, 0.8),
    "title": ("hope", {"drone", "pad", "theme"}, 1.0),
    "act1": ("hope2", {"drone", "pad_soft", "arp"}, 0.8),
    "ten": ("ten", {"drone", "pad_soft", "arp", "tabla"}, 0.78),
    "act2": ("tension", {"pulse", "pad_dark"}, 0.85),
    "act3": ("rise", {"drone", "pad", "arp"}, 0.85),
    "epi": ("home", {"drone", "pad_soft", "theme_soft"}, 0.8),
    "end": ("home", {"pad_soft"}, 0.7),
}


def render_cue(buf, t0, t1, prog, layers, level, fade_in=1.5, fade_out=2.0, seed=0):
    loc = np.zeros_like(buf[int(t0 * SR):int(min(len(buf) / SR, t1 + 3) * SR)])
    bar = BEAT * 4
    nbars = int(np.ceil((t1 - t0) / bar)) + 1
    chords = PROG[prog]
    alt = PROG.get(prog + "2")
    for b in range(nbars):
        tb = b * bar
        if tb > t1 - t0:
            break
        cname = (alt if (alt and (b // 8) % 2 == 1) else chords)[b % 4]
        fr = [hz(n) for n in CH[cname]]
        if "pad" in layers or "pad_soft" in layers or "pad_dark" in layers:
            amp = {"pad": 0.16, "pad_soft": 0.11, "pad_dark": 0.12}[next(l for l in layers if l.startswith("pad"))]
            bright = 0.25 if "pad_dark" in layers else 0.5
            add(loc, pad(fr, bar + 0.3, amp=amp, bright=bright, attack=1.2, release=1.8), tb)
        if "arp" in layers:
            pat = [0, 2, 3, 4, 3, 2, 1, 2]
            notes = [n for n in CH[cname][1:]]
            for k in range(8):
                nn = notes[pat[k] % len(notes)]
                f = hz(nn) * 2
                vel = 0.45 + 0.15 * (k % 4 == 0)
                add(loc, piano(f, BEAT * 0.5, vel), tb + k * BEAT / 2, gain=0.55, pan=-0.3 + 0.6 * (k / 7))
        if "sparse" in layers and b % 2 == 0:
            for k, nn in enumerate(["F#4", "A4", "B4"][: 1 + (b // 2) % 3]):
                add(loc, piano(hz(nn), BEAT * 1.5, 0.5), tb + k * BEAT * 1.4, gain=0.6, pan=0.2)
        if "tabla" in layers:
            pat = ["ge", "na", "ti", "na", "ge", "na", "tin", "na"]
            for k, kind in enumerate(pat):
                add(loc, tabla(kind, 0.12 if kind == "ge" else 0.07), tb + k * BEAT / 2, pan=0.1)
        if "pulse" in layers:
            for k in range(4):
                add(loc, thump(52, 0.6, 0.28), tb + k * BEAT)
                add(loc, thump(48, 0.5, 0.16), tb + k * BEAT + 0.28)
            if b % 2 == 0:
                add(loc, piano(hz("F#3"), BEAT * 2, 0.4), tb + BEAT * 2, gain=0.5)
    if "drone" in layers:
        cyc = 1.3
        strings = [hz("A2"), hz("D3"), hz("D3"), hz("D2")]
        tt, k = 0.0, 0
        while tt < (t1 - t0):
            add(loc, tanpura_note(strings[k % 4]), tt, pan=(-0.4, 0.2, 0.4, -0.1)[k % 4])
            tt += cyc; k += 1
    if "theme" in layers or "theme_soft" in layers:
        g = 0.8 if "theme" in layers else 0.55
        tb = 0.0
        for phrase in (THEME_A, THEME_B) * 4:
            for nn, beats in phrase:
                if tb > (t1 - t0) - 1:
                    break
                add(loc, piano(hz(nn), beats * BEAT * 0.95, 0.65), tb, gain=g, pan=0.15)
                tb += beats * BEAT
    n = len(loc)
    e = np.ones(n)
    fi, fo = int(fade_in * SR), int(fade_out * SR)
    e[:fi] = np.linspace(0, 1, fi)
    end = int((t1 - t0) * SR)
    if end < n:
        e[end:] = 0
        s = max(end - fo, 0)
        e[s:end] = np.linspace(1, 0, end - s)
    loc *= e[:, None] * level
    add(buf, loc, t0)


def compose(tl):
    total = tl["total"] + 4
    buf = np.zeros((int(total * SR), 2))
    ids = {s["id"]: s for s in tl["shots"]}
    segs = []
    for s in tl["shots"]:
        if segs and segs[-1][0] == s["seq"]:
            segs[-1][2] = s["end"]
        else:
            segs.append([s["seq"], s["start"], s["end"]])
    for seq, a, b in segs:
        prog, layers, level = CUES[seq]
        if seq == "act2":  # the morning after the rain lifts into the fresh cue
            mid = ids["s060"]["start"]
            render_cue(buf, a, mid + 1.5, prog, layers, level)
            render_cue(buf, mid, b, "fresh", {"drone", "pad_soft", "sparse"}, 0.7)
            continue
        if seq == "act3":  # failure drop, rebuild, then the first-ride swell
            fail, fix, ride, epi_end = ids["s071"]["start"], ids["s074"]["start"], ids["s077"]["start"], b
            render_cue(buf, a, fail + 0.5, prog, layers, level)
            render_cue(buf, fail, fix + 0.8, "tension", {"pad_dark", "pulse"}, 0.6, fade_in=0.4)
            render_cue(buf, fix, ride + 1.0, "rise", {"drone", "pad", "arp"}, 0.8)
            render_cue(buf, ride, epi_end, "home", {"drone", "pad", "theme"}, 1.0, fade_in=2.5)
            continue
        render_cue(buf, a, b + 0.8, prog, layers, level)
    # accents
    t = ids["s005"]["start"]
    add(buf, thump(40, 2.5, 0.9), t); add(buf, bell(hz("D5"), 6, 0.22), t + 0.05, pan=-0.2)
    add(buf, bell(hz("A5"), 6, 0.12), t + 0.6, pan=0.3)
    for s in tl["shots"]:
        if s.get("card", {}).get("type") in ("chapter", "act"):
            add(buf, bell(hz("A5"), 3.5, 0.10), s["start"] + 0.15, pan=0.25)
    t = ids["s080"]["start"]
    add(buf, bell(hz("F#5"), 6, 0.12), t, pan=-0.3); add(buf, bell(hz("D6"), 6, 0.07), t + 0.4, pan=0.3)
    t = ids["s089"]["start"]
    add(buf, pad([hz(n) for n in CH["D"]] + [hz("D5")], 8, amp=0.22, attack=0.8, release=4), t)
    add(buf, bell(hz("D5"), 8, 0.22), t + 0.1); add(buf, bell(hz("A5"), 8, 0.12), t + 0.5, pan=0.3)
    add(buf, thump(38, 3, 0.6), t + 0.05)
    buf = apply_reverb(buf, wet=0.32, rt=2.8)
    return buf


# ---------------------------------------------------------------- sound design
def sfx_bank():
    def amb(color, lo, hi, dur, mod=0.0):
        n = int(dur * SR)
        x = np.stack([bandpass(noise(n, color), lo, hi), bandpass(noise(n, color), lo, hi)], 1)
        if mod:
            t = np.arange(n) / SR
            x *= (1 + mod * np.sin(2 * np.pi * 0.13 * t))[:, None]
        return x

    def chirps(dur, rate=1.2):
        n = int(dur * SR); out = np.zeros((n, 2))
        for _ in range(int(dur * rate)):
            t0 = rng.uniform(0, dur - 0.5); f0 = rng.uniform(2800, 5200); m = int(0.09 * SR)
            tt = np.arange(m) / SR
            for rep in range(rng.integers(2, 5)):
                fr = f0 * (1 + 0.35 * np.sin(2 * np.pi * 18 * tt)) * (1 + rng.uniform(-.1, .1))
                x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.hanning(m) * 0.07
                add(out, x, t0 + rep * 0.12, pan=rng.uniform(-.8, .8))
        return out

    def ring(dur=3.0):  # marimba-like mobile ringtone
        out = np.zeros((int(dur * SR), 2))
        seq = ["E6", "C#6", "A5", "C#6", "E6", "A6"]
        for rep in range(int(dur // 1.4)):
            for k, nn in enumerate(seq):
                n = int(0.25 * SR); t = np.arange(n) / SR
                x = (np.sin(2 * np.pi * hz(nn) * t) + 0.3 * np.sin(2 * np.pi * hz(nn) * 3.9 * t)) * np.exp(-t * 14) * 0.18
                add(out, x, rep * 1.4 + k * 0.11, pan=0.35)
        return out

    def onef(f, dur, decay, amp, harm=((1, 1),)):
        n = int(dur * SR); t = np.arange(n) / SR
        return sum(a * np.sin(2 * np.pi * f * r * t) for r, a in harm) * np.exp(-t * decay) * amp

    B = {}
    B["birds"] = lambda d: chirps(d, 0.9) + amb("pink", 200, 1200, d) * 0.012
    B["city"] = lambda d: amb("brown", 60, 900, d, 0.3) * 0.5 + amb("pink", 300, 3000, d) * 0.01
    B["rain"] = lambda d: amb("white", 900, 9000, d, 0.15) * 0.06 + amb("pink", 150, 1200, d) * 0.03
    B["rain_light"] = lambda d: amb("white", 1500, 9000, d, 0.2) * 0.025
    B["office"] = lambda d: amb("pink", 200, 3000, d) * 0.012
    B["office_quiet"] = lambda d: amb("pink", 150, 2000, d) * 0.007
    B["warehouse"] = lambda d: amb("brown", 50, 600, d, 0.2) * 0.4
    B["site"] = lambda d: amb("brown", 60, 800, d, 0.3) * 0.45
    one = {}
    one["boom"] = lambda: np.stack([thump(36, 3.0, 0.7)] * 2, 1)
    one["whoosh"] = lambda: (lambda n: np.stack([bandpass(noise(n), 300, 5000) * np.hanning(n) * 0.25] * 2, 1))(int(1.6 * SR))
    one["phone_ring"] = lambda: ring(3.0)
    one["dial"] = lambda: np.stack([np.concatenate([onef(425, 1.0, 0.1, 0.08), np.zeros(int(2.0 * SR)), onef(425, 1.0, 0.1, 0.08)])] * 2, 1)
    one["shutter"] = lambda: np.stack([np.concatenate([rng.normal(0, 1, 600) * np.exp(-np.arange(600) / 90), np.zeros(4000), rng.normal(0, 1, 900) * np.exp(-np.arange(900) / 140)]) * 0.25] * 2, 1)
    one["whistle"] = lambda: (lambda t: np.stack([np.sin(2 * np.pi * (2900 + 60 * np.sin(2 * np.pi * 30 * t)) * t) * np.minimum(1, t * 20) * np.exp(-t * 1.2) * 0.07] * 2, 1))(np.arange(int(1.3 * SR)) / SR)
    one["scooter"] = lambda: (lambda t: np.stack([bandpass(np.sign(np.sin(2 * np.pi * (38 + 6 * t) * t)) * 0.2 + noise(len(t), "brown") * 0.3, 60, 900) * np.hanning(len(t)) * 0.35] * 2, 1))(np.arange(int(4 * SR)) / SR)
    one["tape"] = lambda: np.stack([bandpass(noise(int(0.8 * SR)), 2000, 8000) * np.linspace(0.12, 0, int(0.8 * SR))] * 2, 1)
    one["thunder"] = lambda: (lambda n: np.stack([bandpass(noise(n, "brown"), 30, 400) * np.exp(-np.arange(n) / SR * 0.9) * (1 - np.exp(-np.arange(n) / SR * 8)) * 1.6] * 2, 1))(int(5 * SR))
    one["truck"] = lambda: (lambda t: np.stack([bandpass(noise(len(t), "brown") * 0.6 + np.sin(2 * np.pi * 42 * t) * 0.15, 30, 500) * np.hanning(len(t)) * 0.9] * 2, 1))(np.arange(int(5 * SR)) / SR)
    one["weld"] = lambda: (lambda n: np.stack([bandpass(noise(n), 2500, 9000) * (rng.random(n) > 0.6) * 0.05 * np.hanning(n)] * 2, 1))(int(2.5 * SR))
    one["tools"] = lambda: np.stack([np.concatenate([np.pad(onef(2400 + 300 * k, 0.15, 40, 0.06, ((1, 1), (2.7, .4))), (0, int(0.3 * SR))) for k in range(4)])] * 2, 1)
    one["alert"] = lambda: np.stack([np.concatenate([onef(330, 0.35, 6, 0.10, ((1, 1), (2, .3))), onef(262, 0.5, 5, 0.10, ((1, 1), (2, .3)))])] * 2, 1)
    one["success"] = lambda: np.stack([np.concatenate([onef(hz("A5"), 0.18, 10, 0.08), onef(hz("D6"), 0.6, 5, 0.08)])] * 2, 1)
    def ding():
        x = bell(hz("E6"), 2.0, 0.12)
        y = np.pad(bell(hz("C6"), 1.65, 0.12), (int(0.35 * SR), 0))
        return np.stack([x + y[:len(x)]] * 2, 1)
    one["ding"] = ding
    one["door"] = lambda: (lambda n: np.stack([bandpass(noise(n), 200, 2500) * np.hanning(n) * 0.06 + np.sin(2 * np.pi * 95 * np.arange(n) / SR) * np.hanning(n) * 0.05] * 2, 1))(int(1.8 * SR))
    one["click"] = lambda: np.stack([rng.normal(0, 1, 500) * np.exp(-np.arange(500) / 60) * 0.25] * 2, 1)
    one["hum"] = lambda: (lambda t: np.stack([(np.sin(2 * np.pi * 100 * t) * 0.6 + np.sin(2 * np.pi * 200 * t) * 0.2) * np.minimum(1, t / 1.5) * np.minimum(1, (len(t) / SR - t) / 1.5) * 0.05] * 2, 1))(np.arange(int(6 * SR)) / SR)
    one["beep"] = lambda: np.stack([onef(1760, 0.12, 20, 0.06)] * 2, 1)
    one["laugh"] = lambda: np.zeros((10, 2))
    return B, one


def sound_design(tl):
    total = tl["total"] + 4
    buf = np.zeros((int(total * SR), 2))
    amb, one = sfx_bank()
    delays = {"phone_ring": 0.5, "thunder": 1.2, "ding": 0.1, "door": 0.6, "click": 0.9, "hum": 1.0,
              "shutter": 1.4, "whistle": 0.3, "alert": 0.5, "success": 0.4, "beep": 0.8, "dial": 0.6}
    gains = {"phone_ring": 0.8, "boom": 0.8}
    for s in tl["shots"]:
        for name in s.get("sfx", []):
            if name in amb:
                d = s["dur"] + 1.2
                x = amb[name](d)
                n = len(x); f = int(0.6 * SR)
                e = np.ones(n); e[:f] = np.linspace(0, 1, f); e[-f:] = np.linspace(1, 0, f)
                add(buf, x * e[:, None], s["start"] - 0.4)
            elif name in one:
                add(buf, one[name](), s["start"] + delays.get(name, 0.2), gain=gains.get(name, 1.0))
    return apply_reverb(buf, wet=0.15, rt=1.4)


def write(path, x):
    path.parent.mkdir(parents=True, exist_ok=True)
    wavfile.write(str(path), SR, x.astype(np.float32))


def main():
    tl = timeline.build()
    custom = sorted((ROOT / "assets/music").glob("*.*")) if (ROOT / "assets/music").exists() else []
    if "--sfx-only" in sys.argv:
        pass
    elif not custom:
        m = compose(tl)
        m *= 0.5 / max(1e-9, np.percentile(np.abs(m), 99.9))
        write(OUT / "music.wav", m)
        print("music.wav", m.shape[0] / SR, "s")
    else:
        print("using custom music:", custom[0])
    s = sound_design(tl)
    s *= 0.35 / max(1e-9, np.abs(s).max())
    write(OUT / "sfx.wav", s)
    print("sfx.wav", s.shape[0] / SR, "s")


if __name__ == "__main__":
    main()
