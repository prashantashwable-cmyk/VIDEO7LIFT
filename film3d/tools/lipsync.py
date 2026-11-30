# -*- coding: utf-8 -*-
"""Marathi lip-sync: viseme keyframes from the line's text and its voice recording.

usage: python3 film3d/tools/lipsync.py VOICE_DIR OUT.json
  VOICE_DIR is a marathi-voice batch folder (manifest.json + lines/<id>.wav).
Writes {line_id: [[t_seconds, {viseme: weight}], ...]} at 24 fps, using the Microsoft viseme names
of MPFB's visemes01 pack (sil_00, aa_02, p_b_m_21, ...).

How: the text is split into aksharas (consonant cluster + vowel), each mapped to a consonant viseme and a
vowel viseme. The voice's energy envelope finds where speech is; aksharas are spread over the voiced
time in proportion to their length, so pauses stay closed, and mouth opening follows loudness.
Rhubarb Lip Sync is English-trained; this knows Devanagari, so Marathi lines get the right shapes.
"""
import json
import sys
import unicodedata
import wave
from pathlib import Path

import numpy as np

FPS = 24
VIRAMA = "्"
ANUSVARA, CHANDRABINDU, VISARGA, NUKTA = "ं", "ँ", "ः", "़"

# consonant -> viseme (Microsoft visemes as named in MPFB visemes01)
CONS = {}
for chars, vis in [
    ("पफबभम", "p_b_m_21"), ("फवव़", "f_v_18"), ("तथदधनटठडढणळ", "d_t_n_19"), ("कखगघङ", "k_g_ng_20"),
    ("चछजझञशषय", "sh_ch_jh_zh_16"), ("स", "s_z_15"), ("र", "r_13"), ("ल", "l_14"), ("ह", "h_12"),
]:
    for ch in chars:
        CONS.setdefault(ch, vis)
CONS["फ"] = "f_v_18"
CONS["व"] = "w_uw_07"     # Marathi व sits between w and v; rounded lips read best
CONS["य"] = "y_iy_ih_ix_06"
# vowel signs (matras) and independent vowels -> viseme
VOW = {
    "": "aa_ah_ax_01", "ा": "aa_02", "ि": "y_iy_ih_ix_06", "ी": "y_iy_ih_ix_06", "ु": "w_uw_07", "ू": "w_uw_07",
    "ृ": "er_05", "े": "ey_eh_uh_04", "ै": "ay_11", "ो": "ow_08", "ौ": "aw_09", "ॅ": "ey_eh_uh_04", "ॉ": "ao_03",
    "अ": "aa_ah_ax_01", "आ": "aa_02", "इ": "y_iy_ih_ix_06", "ई": "y_iy_ih_ix_06", "उ": "w_uw_07", "ऊ": "w_uw_07",
    "ऋ": "er_05", "ए": "ey_eh_uh_04", "ऐ": "ay_11", "ओ": "ow_08", "औ": "aw_09", "ऑ": "ao_03", "ॲ": "ey_eh_uh_04",
}
LATIN = {"a": "aa_02", "e": "ey_eh_uh_04", "i": "y_iy_ih_ix_06", "o": "ow_08", "u": "w_uw_07", "b": "p_b_m_21",
         "p": "p_b_m_21", "m": "p_b_m_21", "f": "f_v_18", "v": "f_v_18", "w": "w_uw_07", "s": "s_z_15", "c": "k_g_ng_20",
         "k": "k_g_ng_20", "g": "k_g_ng_20", "t": "d_t_n_19", "d": "d_t_n_19", "n": "d_t_n_19", "l": "l_14",
         "r": "r_13", "h": "h_12", "j": "sh_ch_jh_zh_16", "y": "y_iy_ih_ix_06", "q": "k_g_ng_20", "x": "k_g_ng_20", "z": "s_z_15"}


def aksharas(text):
    """[(consonant_viseme or None, vowel_viseme, weight)], with None entries for pauses."""
    out = []
    t = unicodedata.normalize("NFC", text)
    i = 0
    while i < len(t):
        ch = t[i]
        if ch in "।.,?!;:—–…\n" or ch == "-":
            out.append(None)
            i += 1
            continue
        if ch.isspace():
            i += 1
            continue
        if ch.isascii():
            if ch.isalpha():
                v = LATIN.get(ch.lower(), "aa_ah_ax_01")
                out.append((None, v, 0.5))
            i += 1
            continue
        if ch in VOW:                                # independent vowel
            out.append((None, VOW[ch], 1.0))
            i += 1
            continue
        if ch in CONS:                               # consonant cluster up to its vowel
            first = CONS[ch]
            i += 1
            while i < len(t) and t[i] == NUKTA:
                i += 1
            weight = 1.0
            while i + 1 < len(t) and t[i] == VIRAMA and t[i + 1] in CONS:   # conjunct: ignore later members' shapes
                i += 2
                weight += 0.35
            if i < len(t) and t[i] == VIRAMA:        # dead consonant at word end
                out.append((first, "sil_00", 0.6))
                i += 1
                continue
            matra = ""
            if i < len(t) and t[i] in VOW and not t[i] in "अआइईउऊऋएऐओऔऑॲ":
                matra = t[i]
                i += 1
            vow = VOW.get(matra, "aa_ah_ax_01")
            out.append((first, vow, weight + (0.25 if matra in "ाीूैौ" else 0)))
            while i < len(t) and t[i] in (ANUSVARA, CHANDRABINDU, VISARGA):
                i += 1
            continue
        i += 1
    return out


def envelope(path):
    with wave.open(str(path), "rb") as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    hop = sr // FPS
    n = len(x) // hop
    rms = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n)])
    db = 20 * np.log10(rms + 1e-9)
    peak = np.percentile(db, 95) if n else -20
    voiced = db > peak - 28
    loud = np.clip((db - (peak - 30)) / 30, 0, 1)
    return voiced, loud


def plan(text, wav):
    units = aksharas(text)
    voiced, loud = envelope(wav)
    n = len(voiced)
    frames = [dict() for _ in range(n)]
    # voiced runs
    runs, i = [], 0
    while i < n:
        if voiced[i]:
            j = i
            while j < n and voiced[j]:
                j += 1
            if j - i >= 2:
                runs.append((i, j))
            i = j
        else:
            i += 1
    # split units into phrases at pauses and give phrases to runs in order, longest phrases to longest runs
    phrases, cur = [], []
    for u in units:
        if u is None:
            if cur:
                phrases.append(cur)
                cur = []
        else:
            cur.append(u)
    if cur:
        phrases.append(cur)
    if not runs or not phrases:
        return [[k / FPS, {"sil_00": 1.0}] for k in range(n)]
    # merge runs or phrases so the counts match
    while len(runs) > len(phrases):
        gaps = [runs[k + 1][0] - runs[k][1] for k in range(len(runs) - 1)]
        k = int(np.argmin(gaps))
        runs[k:k + 2] = [(runs[k][0], runs[k + 1][1])]
    while len(phrases) > len(runs):
        lens = [len(phrases[k]) + len(phrases[k + 1]) for k in range(len(phrases) - 1)]
        k = int(np.argmin(lens))
        phrases[k:k + 2] = [phrases[k] + phrases[k + 1]]
    for (a, b), ph in zip(runs, phrases):
        total = sum(u[2] for u in ph)
        t = float(a)
        for cons, vow, wgt in ph:
            dur = (b - a) * wgt / total
            mid_c, mid_v = t + dur * 0.22, t + dur * 0.62
            for f in range(int(t), min(n, int(t + dur) + 2)):
                if cons:
                    w = max(0.0, 1 - abs(f - mid_c) / max(dur * 0.45, 1.0)) * 0.85
                    frames[f][cons] = max(frames[f].get(cons, 0), w)
                if vow != "sil_00":
                    w = max(0.0, 1 - abs(f - mid_v) / max(dur * 0.55, 1.0)) * (0.35 + 0.65 * loud[min(f, n - 1)])
                    frames[f][vow] = max(frames[f].get(vow, 0), w)
            t += dur
    out = []
    for k, d in enumerate(frames):
        d = {v: round(float(w), 3) for v, w in sorted(d.items(), key=lambda kv: -kv[1])[:2] if w > 0.04}
        out.append([round(k / FPS, 4), d or {"sil_00": 1.0}])
    return out


def main():
    vdir, outp = Path(sys.argv[1]), Path(sys.argv[2])
    man = json.loads((vdir / "manifest.json").read_text(encoding="utf-8"))
    res = {ln["id"]: plan(ln["text"], vdir / ln["file"]) for ln in man["lines"]}
    outp.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
    for k, v in res.items():
        active = sum(1 for _, d in v if "sil_00" not in d)
        print(f"{k}: {len(v)} frames, {active} with mouth shapes")


if __name__ == "__main__":
    main()
