# -*- coding: utf-8 -*-
"""Offline Marathi lip-sync for MakeHuman characters (no cloud, no ML model).

    curves = line_curves(wav, text, fps=24)          # {shape key: per-frame values}
    bake(character_objects, start_frame, curves)     # keys on body + face proxies

How it works
  1. Devanagari text -> syllables (onset consonants + vowel). The vowel picks the
     mouth shape: अ/आ open, इ/ई/ए/ऐ wide, उ/ऊ/ओ/औ round, ऑ open-round; प फ ब भ म
     close the lips (व half), word-final consonants (Marathi schwa deletion) become codas.
  2. The voice envelope places the syllables in time: syllable k sits at the
     (k+.5)/N quantile of the line's cumulative speech energy, so pauses stay closed
     and the mouth only moves when there is sound.
  3. Gaussian co-articulation between neighbours, opening scaled by loudness,
     lip closures sampled with max() so short p/b/m still reach a frame.
  4. blinks() and nods() add life between and on stressed syllables.
Good for medium/close shots of TTS dialogue; for hero close-ups a phoneme
aligner (e.g. a forced aligner on the final voice track) can replace step 2.
"""
import json, math, random, wave
import numpy as np

# mouth shapes: weights of MakeHuman expression units (calibrated on CHAR_RAJESH)
SHAPES = {
    "AA": {"mouth-open": 0.36, "mouth-depression": 0.12},
    "AO": {"mouth-open": 0.30, "mouth-pursing": 0.25, "mouth-protusion": 0.15},
    "EE": {"mouth-open": 0.14, "mouth-retraction": 0.42, "mouth-corner-puller": 0.12},
    "OO": {"mouth-open": 0.16, "mouth-pursing": 0.55, "mouth-protusion": 0.35},
    "SCH": {"mouth-open": 0.18},                     # reduced vowel / coda
}
CLOSE = {"mouth-compression": 0.45}
KEYS = sorted({k for s in SHAPES.values() for k in s} | set(CLOSE))

VOWEL_SIGN = {"ा": "AA", "ि": "EE", "ी": "EE", "ु": "OO", "ू": "OO",
              "ृ": "EE", "ॅ": "AA", "े": "EE", "ै": "EE", "ॉ": "AO",
              "ो": "OO", "ौ": "OO"}
VOWEL_IND = {"अ": "AA", "आ": "AA", "इ": "EE", "ई": "EE", "उ": "OO", "ऊ": "OO",
             "ऋ": "EE", "ऍ": "AA", "ए": "EE", "ऐ": "EE", "ऑ": "AO", "ओ": "OO",
             "औ": "OO", "ॲ": "AA"}
LABIAL = set("पफबभम")
HALF_LABIAL = set("व")
HALANT, NUKTA = "्", "़"
NASAL = set("ँंः")
LATIN_VOWEL = {"a": "AA", "e": "EE", "i": "EE", "o": "OO", "u": "OO", "y": "EE"}


def is_consonant(ch):
    return "क" <= ch <= "ह" or "क़" <= ch <= "य़" or ch == "ळ"


def syllables(text):
    """-> list of dicts: vowel class, onset_labial (0/0.5/1), coda_labial."""
    out = []
    for word in text.replace("—", " ").replace("…", " ").split():
        syl, onset, i = [], [], 0
        while i < len(word):
            ch = word[i]
            if is_consonant(ch):
                onset.append(ch)
                j = i + 1
                if j < len(word) and word[j] == NUKTA:
                    j += 1
                if j < len(word) and word[j] == HALANT:
                    i = j + 1
                    if i >= len(word) and syl:            # word-final half consonant -> coda
                        syl[-1]["coda"] = max(syl[-1]["coda"], lab(onset))
                        onset = []
                    continue
                v = VOWEL_SIGN.get(word[j]) if j < len(word) else None
                syl.append({"v": v or "AA", "onset": lab(onset), "coda": 0.0, "inherent": v is None})
                onset = []
                i = j + (1 if v else 0)
                continue
            if ch in VOWEL_IND:
                syl.append({"v": VOWEL_IND[ch], "onset": lab(onset), "coda": 0.0, "inherent": False})
                onset = []
            elif ch in NASAL and syl:
                syl[-1]["coda"] = max(syl[-1]["coda"], 0.3)
            elif ch.lower() in LATIN_VOWEL:
                syl.append({"v": LATIN_VOWEL[ch.lower()], "onset": 0.0, "coda": 0.0, "inherent": False})
            i += 1
        # Marathi schwa deletion: word-final bare consonant is a coda, not a syllable
        if len(syl) > 1 and syl[-1]["inherent"]:
            last = syl.pop()
            syl[-1]["coda"] = max(syl[-1]["coda"], last["onset"], 0.15)
        out.extend(syl)
    return out


def lab(cluster):
    if any(c in LABIAL for c in cluster):
        return 1.0
    if any(c in HALF_LABIAL for c in cluster):
        return 0.5
    return 0.0


def read_wav(path):
    with wave.open(path) as w:
        sr, n, ch = w.getframerate(), w.getnframes(), w.getnchannels()
        a = np.frombuffer(w.readframes(n), np.int16).astype(np.float32) / 32768
    if ch > 1:
        a = a.reshape(-1, ch).mean(1)
    return a, sr


def envelope(a, sr, rate=240):
    hop = sr // rate
    n = len(a) // hop
    rms = np.sqrt((a[: n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)
    k = np.ones(9) / 9  # ~37 ms smoothing
    rms = np.convolve(rms, k, "same")
    ref = np.percentile(rms, 95) + 1e-9
    return np.clip(rms / ref, 0, 1.2), rate


def line_curves(wav, text, fps=24, rate=240):
    """Per-frame shape-key values for one spoken line (frame 0 = audio start)."""
    a, sr = read_wav(wav)
    env, rate = envelope(a, sr, rate)
    t = np.arange(len(env)) / rate
    syl = syllables(text) or [{"v": "SCH", "onset": 0, "coda": 0}]
    voiced = np.where(env > 0.12, env, 0)
    cum = np.cumsum(voiced)
    cum /= cum[-1] + 1e-9
    centers = np.interp([(k + 0.5) / len(syl) for k in range(len(syl))], cum, t)
    gaps = np.diff(np.concatenate([[centers[0] - 0.12], centers, [centers[-1] + 0.12]]))
    half = np.clip(0.5 * (gaps[:-1] + gaps[1:]) / 2, 0.035, 0.2)
    vals = {k: np.zeros_like(t) for k in KEYS}
    wsum = np.zeros_like(t)
    close = np.zeros_like(t)
    for c, h, s in zip(centers, half, syl):
        w = np.exp(-0.5 * ((t - c) / (0.6 * h)) ** 2)
        wsum += w
        for k, v in SHAPES[s["v"]].items():
            vals[k] += w * v
        if s["onset"]:
            close = np.maximum(close, s["onset"] * np.exp(-0.5 * ((t - (c - 0.55 * h)) / (0.22 * h)) ** 2))
        if s["coda"]:
            close = np.maximum(close, s["coda"] * np.exp(-0.5 * ((t - (c + 0.6 * h)) / (0.25 * h)) ** 2))
    loud = np.clip(env, 0, 1) ** 0.6
    norm = np.minimum(1, wsum) / (wsum + 1e-6)
    for k in vals:
        vals[k] *= norm * loud
    vals["mouth-open"] *= 1 - 0.95 * close
    for k in ("mouth-pursing", "mouth-retraction", "mouth-depression"):
        if k in vals:
            vals[k] *= 1 - 0.5 * close
    vals["mouth-compression"] = CLOSE["mouth-compression"] * close
    # resample to frames: mean for shapes, max for closures (short p/b/m must show)
    nf = int(math.ceil(len(t) / rate * fps))
    edges = np.linspace(0, len(t), nf + 1).astype(int)
    out = {}
    for k, v in vals.items():
        out[k] = np.array([(v[a:b].max() if k == "mouth-compression" else v[a:b].mean()) if b > a else 0.0
                           for a, b in zip(edges[:-1], edges[1:])])
    out["_env"] = np.array([env[a:b].mean() if b > a else 0 for a, b in zip(edges[:-1], edges[1:])])
    return out


def blinks(n_frames, fps=24, seed=1, every=(2.2, 4.8)):
    rng = random.Random(seed)
    v = np.zeros(n_frames)
    f = rng.uniform(0.6, 2.0) * fps
    shape = [0.45, 1.0, 1.0, 0.6, 0.25]
    while f < n_frames:
        for i, s in enumerate(shape):
            if int(f) + i < n_frames:
                v[int(f) + i] = max(v[int(f) + i], s)
        f += rng.uniform(*every) * fps
    return {"eye-left-closure": v * 0.95, "eye-right-closure": v * 0.95}


def brows(env, gain=0.22):
    """Inner brows lift a little on loud syllables (emphasis)."""
    e = np.convolve(env, np.ones(5) / 5, "same")
    lift = np.clip((e - 0.55) * 2, 0, 1) * gain
    return {"eyebrows-left-inner-up": lift, "eyebrows-right-inner-up": lift}


def _fcurve(idblock, path):
    ad = idblock.animation_data or idblock.animation_data_create()
    if ad.action is None:
        import bpy
        ad.action = bpy.data.actions.new(f"{idblock.name}_anim")
    act = ad.action
    if hasattr(act, "fcurve_ensure_for_datablock"):
        return act.fcurve_ensure_for_datablock(idblock, path)
    fc = act.fcurves.find(path)
    return fc or act.fcurves.new(path)


def bake_values(idblock, path, start, values):
    fc = _fcurve(idblock, path)
    n0 = len(fc.keyframe_points)
    fc.keyframe_points.add(len(values))
    co = np.empty(2 * len(values), np.float32)
    co[0::2] = start + np.arange(len(values))
    co[1::2] = values
    pts = fc.keyframe_points
    for i, kp in enumerate(list(pts)[n0:]):
        kp.co = (co[2 * i], co[2 * i + 1])
        kp.interpolation = "LINEAR"
    fc.update()


def bake(objects, start_frame, curves):
    """Key every object that has the shape key (body + brows/lashes/teeth/tongue)."""
    for ob in objects:
        sk = ob.data.shape_keys if ob.type == "MESH" else None
        if sk is None:
            continue
        for k, v in curves.items():
            if k in sk.key_blocks:
                bake_values(sk, f'key_blocks["{k}"].value', start_frame, np.asarray(v, float))


def nods(arm, start_frame, env, amp_deg=2.2, seed=3, pitch_offset=0.0, yaw_offset=0.0):
    """Small head/neck motion that follows speech emphasis + slow drift (+ a held look offset)."""
    import bpy  # noqa: F401
    from mathutils import Euler
    rng = np.random.default_rng(seed)
    n = len(env)
    drift = np.convolve(rng.normal(0, 1, n + 48), np.ones(48) / 48, "valid")[:n]
    e = np.convolve(env, np.ones(6) / 6, "same")
    pitch = (np.clip(e - 0.4, 0, 1) * amp_deg + drift * 1.5)
    yaw = np.convolve(rng.normal(0, 1, n + 72), np.ones(72) / 72, "valid")[:n] * 6
    for bone, share in (("head", 0.6), ("neck_01", 0.4)):
        pb = arm.pose.bones.get(bone)
        if pb is None:
            continue
        pb.rotation_mode = "XYZ"
        for f in range(n):
            pb.rotation_euler = Euler((math.radians((pitch[f] + pitch_offset) * share),
                                       math.radians((yaw[f] + yaw_offset) * share), 0))
            pb.keyframe_insert("rotation_euler", frame=start_frame + f)
