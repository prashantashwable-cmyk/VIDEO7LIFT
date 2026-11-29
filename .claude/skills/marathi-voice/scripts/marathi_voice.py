#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Marathi voice-over for videos.

Engines:
  edge    Microsoft Edge neural voices through edge-tts (mr-IN-ManoharNeural, mr-IN-AarohiNeural).
          Free, needs network, no key. Default.
  parler  AI4Bharat Indic Parler-TTS (optional, local model, Apache-2.0, gated on Hugging Face).

Commands:
  voices    list Marathi voices for both engines
  check     validate a lines file against a cast, show spoken text and pronunciation risks (offline)
  say       synthesize one line to a WAV
  batch     synthesize every line: lines/<id>.wav, manifest.json, voiceover.wav, voiceover.srt
  audition  one sample per cast member plus an audition reel, to compare voices

Needs Python 3.10+, ffmpeg on PATH, and `pip install edge-tts` for the edge engine.
"""
from __future__ import annotations

import argparse
import array
import asyncio
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_LEXICON = SKILL_DIR / "assets" / "lexicon.json"
SR = 48000
CACHE_VERSION = 2

EDGE_VOICES = ["mr-IN-ManoharNeural", "mr-IN-AarohiNeural"]
PARLER_MODEL = "ai4bharat/indic-parler-tts"
PARLER_SPEAKERS = ["Sanjay", "Sunita", "Nikhil", "Radha", "Varun", "Isha"]  # Sanjay, Sunita recommended
PARLER_EMOTIONS = ["Command", "Anger", "Narration", "Conversation", "Disgust", "Fear", "Happy",
                   "Neutral", "Proper Noun", "News", "Sad", "Surprise"]

TRIM = ("silenceremove=start_periods=1:start_duration=0:start_threshold=-50dB:start_silence=0.03,"
        "areverse,silenceremove=start_periods=1:start_duration=0:start_threshold=-50dB:start_silence=0.12,"
        "areverse")
FX = {
    None: "",
    "none": "",
    "phone": ("highpass=f=300,highpass=f=300,lowpass=f=3400,lowpass=f=3400,lowpass=f=3400,"
              "acompressor=threshold=-20dB:ratio=4:attack=5:release=60"),
    "app": "apad=pad_dur=0.08,highpass=f=260,lowpass=f=6500,aecho=0.8:0.7:45:0.22",
    "room": "apad=pad_dur=0.15,aecho=0.8:0.55:60|115:0.20|0.11",
    "radio": ("highpass=f=500,highpass=f=500,lowpass=f=2800,lowpass=f=2800,lowpass=f=2800,"
              "acompressor=threshold=-22dB:ratio=6"),
}
LOUDNORM = "loudnorm=I=-19:TP=-2:LRA=11"
RATE_RE = re.compile(r"^[+-]\d{1,3}%$")
PITCH_RE = re.compile(r"^[+-]\d{1,3}Hz$")
LATIN_RE = re.compile(r"[A-Za-z][A-Za-z0-9.&+'-]*")


class Fail(Exception):
    pass


# ---------------------------------------------------------------- inputs

def load_json(path: Path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise Fail(f"file not found: {path}")
    except json.JSONDecodeError as e:
        raise Fail(f"{path}: invalid JSON ({e})")


def load_cast(path: Path | None) -> dict:
    if path is None:
        return {}
    data = load_json(path)
    cast = data.get("cast", data) if isinstance(data, dict) else None
    if not isinstance(cast, dict):
        raise Fail(f"{path}: expected an object of WHO -> voice settings")
    return {k: v for k, v in cast.items() if not k.startswith("_")}


def load_lines(path: Path) -> list[dict]:
    """JSON list / {"lines": [...]} or a text file of `WHO: text` lines (# comments)."""
    path = Path(path)
    if path.suffix.lower() == ".json":
        data = load_json(path)
        lines = data.get("lines") if isinstance(data, dict) else data
        if not isinstance(lines, list):
            raise Fail(f"{path}: expected a list of lines or {{\"lines\": [...]}}")
    else:
        lines = []
        for n, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            s = raw.strip()
            if not s or s.startswith("#"):
                continue
            if ":" not in s:
                raise Fail(f"{path}:{n}: expected `WHO: text`")
            who, text = s.split(":", 1)
            lines.append({"who": who.strip(), "text": text.strip()})
    out = []
    for i, ln in enumerate(lines):
        if not isinstance(ln, dict) or not str(ln.get("text", "")).strip():
            raise Fail(f"line {i + 1}: needs a non-empty `text`")
        ln = dict(ln)
        ln.setdefault("id", f"{i + 1:04d}")
        ln["id"] = re.sub(r"[^\w.-]+", "_", str(ln["id"]), flags=re.UNICODE)
        out.append(ln)
    ids = [ln["id"] for ln in out]
    dup = sorted({x for x in ids if ids.count(x) > 1})
    if dup:
        raise Fail(f"duplicate line ids: {', '.join(dup)}")
    return out


def load_lexicon(paths: list[Path]) -> list[tuple[re.Pattern, str]]:
    entries: dict[str, str] = {}
    for p in paths:
        data = load_json(p)
        items = data.get("entries", data) if isinstance(data, dict) else data
        if isinstance(items, dict):
            items = list(items.items())
        for src, dst in items:
            if not str(src).startswith("_"):
                entries[str(src)] = str(dst)
    rules = []
    for src in sorted(entries, key=len, reverse=True):
        pat = re.compile(r"(?<![A-Za-z0-9])" + re.escape(src) + r"(?![A-Za-z0-9])")
        rules.append((pat, entries[src]))
    return rules


def spoken_text(text: str, rules) -> str:
    s = text
    for pat, dst in rules:
        s = pat.sub(dst, s)
    s = re.sub(r"\s*[—–]\s*", ", ", s)
    s = re.sub(r"[“”\"«»]", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def voice_for(ln: dict, cast: dict, default_voice: str | None = None) -> dict:
    who = ln.get("who")
    base = dict(cast.get(who, {})) if who in cast else None
    if base is None:
        if ln.get("voice") or default_voice:
            base = {}
        else:
            raise Fail(f"line {ln['id']}: speaker {who!r} is not in the cast")
    for k in ("engine", "voice", "rate", "pitch", "volume", "fx", "speaker", "description", "emotion"):
        if k in ln:
            base[k] = ln[k]
    base.setdefault("engine", "edge")
    if base["engine"] == "edge":
        base.setdefault("voice", default_voice or EDGE_VOICES[0])
        base.setdefault("rate", "+0%")
        base.setdefault("pitch", "+0Hz")
        base.setdefault("volume", "+0%")
    return base


def validate_voice(v: dict, where: str) -> list[str]:
    errs = []
    eng = v.get("engine")
    if eng == "edge":
        if v["voice"] not in EDGE_VOICES:
            errs.append(f"{where}: voice {v['voice']!r} is not a Marathi edge voice ({', '.join(EDGE_VOICES)})")
        if not RATE_RE.match(str(v["rate"])):
            errs.append(f"{where}: rate {v['rate']!r} should look like +8% or -6%")
        if not RATE_RE.match(str(v["volume"])):
            errs.append(f"{where}: volume {v['volume']!r} should look like +0% or -10%")
        if not PITCH_RE.match(str(v["pitch"])):
            errs.append(f"{where}: pitch {v['pitch']!r} should look like +5Hz or -12Hz")
    elif eng == "parler":
        if not v.get("speaker") and not v.get("description"):
            errs.append(f"{where}: parler voice needs `speaker` (e.g. Sanjay) or a `description`")
        if v.get("speaker") and v["speaker"] not in PARLER_SPEAKERS:
            errs.append(f"{where}: speaker {v['speaker']!r} is not a Marathi Parler speaker ({', '.join(PARLER_SPEAKERS)})")
    else:
        errs.append(f"{where}: unknown engine {eng!r} (edge or parler)")
    if v.get("fx") not in FX:
        errs.append(f"{where}: unknown fx {v.get('fx')!r} ({', '.join(k for k in FX if k)})")
    return errs


def parler_description(v: dict) -> str:
    if v.get("description"):
        return v["description"]
    sp = v.get("speaker", "Sanjay")
    emo = v.get("emotion")
    feel = f" in a {emo.lower()} tone" if emo else ""
    return f"{sp} speaks{feel} at a moderate pace with very clear audio, close-sounding recording."


def cache_key(v: dict, text: str, normalize: bool, max_pause: float = 0.0) -> str:
    keep = {k: v.get(k) for k in ("engine", "voice", "rate", "pitch", "volume", "fx")}
    if v.get("engine") == "parler":
        keep["description"] = parler_description(v)
    blob = json.dumps({"v": CACHE_VERSION, "voice": keep, "text": text, "norm": normalize, "pause": max_pause},
                      ensure_ascii=False, sort_keys=True)
    return hashlib.sha1(blob.encode("utf-8")).hexdigest()[:16]


# ---------------------------------------------------------------- audio

def need_ffmpeg():
    if not shutil.which("ffmpeg"):
        raise Fail("ffmpeg not found on PATH")


def _ffmpeg(src: Path, dst: Path, af: str):
    tmp = dst.with_suffix(".part.wav")
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(src)]
    if af:
        cmd += ["-af", af]
    cmd += ["-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", str(tmp)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not tmp.exists():
        raise Fail(f"ffmpeg failed on {src.name}: {r.stderr.strip()[:400]}")
    os.replace(tmp, dst)


def shorten_pauses(path: Path, max_pause: float, threshold_db: float = -50.0, block: float = 0.01):
    """Cut every pause inside a line longer than max_pause down to max_pause (48 kHz mono s16)."""
    with wave.open(str(path), "rb") as w:
        rate = w.getframerate()
        pcm = array.array("h", w.readframes(w.getnframes()))
    if sys.byteorder == "big":
        pcm.byteswap()
    n = max(1, int(rate * block))
    limit = int(32767 * 10 ** (threshold_db / 20.0))
    silent = []
    for i in range(0, len(pcm), n):
        chunk = pcm[i:i + n]
        silent.append(max(chunk) <= limit and -min(chunk) <= limit)
    keep_blocks = max(1, int(round(max_pause / block)))
    out = array.array("h")
    i = 0
    while i < len(silent):
        j = i
        while j < len(silent) and silent[j] == silent[i]:
            j += 1
        if silent[i] and (j - i) > keep_blocks:
            head = keep_blocks // 2
            tail = keep_blocks - head
            out.extend(pcm[i * n:(i + head) * n])
            out.extend(pcm[(j - tail) * n:j * n])
        else:
            out.extend(pcm[i * n:j * n])
        i = j
    if sys.byteorder == "big":
        out.byteswap()
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(out.tobytes())


def finish_audio(src: Path, dst: Path, fx: str | None, normalize: bool, max_pause: float = 0.0):
    """trim ends -> shorten long pauses -> effect -> loudness, written as 48 kHz mono 16-bit WAV."""
    stage = dst.with_suffix(".trim.wav")
    _ffmpeg(src, stage, TRIM)
    if max_pause > 0:  # edge voices pause about 1.2 s at "…"
        shorten_pauses(stage, max_pause)
    chain = [c for c in (FX.get(fx), LOUDNORM if normalize else "") if c]
    if chain:
        _ffmpeg(stage, dst, ",".join(chain))
        stage.unlink()
    else:
        os.replace(stage, dst)


def wav_seconds(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def concat_wavs(items: list[tuple[Path, float]], out: Path, lead: float):
    """items: (wav, silence_after). All inputs are 48 kHz mono s16."""
    with wave.open(str(out), "wb") as o:
        o.setnchannels(1)
        o.setsampwidth(2)
        o.setframerate(SR)
        o.writeframes(b"\x00\x00" * int(round(lead * SR)))
        for path, gap in items:
            with wave.open(str(path), "rb") as w:
                o.writeframes(w.readframes(w.getnframes()))
            o.writeframes(b"\x00\x00" * int(round(gap * SR)))


def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def wrap(text: str, width: int = 42) -> str:
    words, rows, cur = text.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > width:
            rows.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        rows.append(cur)
    if len(rows) > 2:  # keep cues to two rows: rebalance
        half = len(words) // 2
        rows = [" ".join(words[:half]), " ".join(words[half:])]
    return "\n".join(rows)


def write_srt(entries: list[dict], out: Path):
    parts = []
    for i, e in enumerate(entries, 1):
        parts.append(f"{i}\n{srt_time(e['start'])} --> {srt_time(e['end'])}\n{wrap(e['text'])}\n")
    out.write_text("\n".join(parts), encoding="utf-8")


# ---------------------------------------------------------------- engines

def _proxy():
    return os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") or None


async def edge_synth(text: str, v: dict, mp3: Path, tries: int = 5):
    try:
        import edge_tts  # noqa: WPS433
    except ImportError:
        raise Fail("edge engine needs `pip install edge-tts`")
    last = None
    for attempt in range(tries):
        try:
            c = edge_tts.Communicate(text, v["voice"], rate=v["rate"], pitch=v["pitch"],
                                     volume=v["volume"], proxy=_proxy())
            await c.save(str(mp3))
            if mp3.exists() and mp3.stat().st_size > 800:
                return
            last = "empty audio"
        except Exception as e:  # network errors, service throttling
            last = f"{type(e).__name__}: {e}"
        await asyncio.sleep(1.5 * (attempt + 1))
    raise Fail(f"edge-tts failed after {tries} tries ({last}) for: {text[:60]}")


class Parler:
    """Lazy-loaded Indic Parler-TTS. Untested in environments without a Hugging Face token."""

    def __init__(self):
        try:
            import torch  # noqa: F401
            from parler_tts import ParlerTTSForConditionalGeneration
            from transformers import AutoTokenizer
            import soundfile  # noqa: F401
        except ImportError:
            raise Fail("parler engine needs: pip install torch soundfile transformers "
                       "git+https://github.com/huggingface/parler-tts.git")
        import torch
        self.torch = torch
        self.device = "cuda:0" if torch.cuda.is_available() else "cpu"
        try:
            self.model = ParlerTTSForConditionalGeneration.from_pretrained(PARLER_MODEL).to(self.device)
            self.tok = AutoTokenizer.from_pretrained(PARLER_MODEL)
            self.desc_tok = AutoTokenizer.from_pretrained(self.model.config.text_encoder._name_or_path)
        except Exception as e:
            raise Fail(f"could not load {PARLER_MODEL}: {e}. The model is gated: accept its terms on "
                       "huggingface.co and set HF_TOKEN.")

    def synth(self, text: str, v: dict, out_wav: Path):
        import soundfile as sf
        d = self.desc_tok(parler_description(v), return_tensors="pt").to(self.device)
        p = self.tok(text, return_tensors="pt").to(self.device)
        with self.torch.no_grad():
            gen = self.model.generate(input_ids=d.input_ids, attention_mask=d.attention_mask,
                                      prompt_input_ids=p.input_ids, prompt_attention_mask=p.attention_mask)
        sf.write(str(out_wav), gen.cpu().numpy().squeeze(), self.model.config.sampling_rate)


# ---------------------------------------------------------------- render

def render(jobs: list[dict], cache: Path, jobs_n: int, normalize: bool, quiet: bool = False,
           max_pause: float = 0.0):
    """jobs: dicts with voice, spoken, out (final wav). Uses cache/<key>.wav."""
    need_ffmpeg()
    cache.mkdir(parents=True, exist_ok=True)
    todo = []
    for j in jobs:
        j["key"] = cache_key(j["voice"], j["spoken"], normalize, max_pause)
        j["cached"] = cache / f"{j['key']}.wav"
        if not j["cached"].exists():
            todo.append(j)
    if not quiet:
        print(f"{len(jobs)} lines, {len(jobs) - len(todo)} cached, {len(todo)} to synthesize", flush=True)

    tmpdir = Path(tempfile.mkdtemp(prefix="mrvoice-", dir=str(cache)))
    try:
        edge_jobs = [j for j in todo if j["voice"]["engine"] == "edge"]
        parler_jobs = [j for j in todo if j["voice"]["engine"] == "parler"]

        async def run_edge():
            sem = asyncio.Semaphore(max(1, jobs_n))
            done = 0

            async def one(j):
                nonlocal done
                async with sem:
                    raw = tmpdir / f"{j['key']}.mp3"
                    await edge_synth(j["spoken"], j["voice"], raw)
                    finish_audio(raw, j["cached"], j["voice"].get("fx"), normalize, max_pause)
                    done += 1
                    if not quiet:
                        print(f"  [{done}/{len(edge_jobs)}] {j.get('label', j['key'])}", flush=True)
            await asyncio.gather(*(one(j) for j in edge_jobs))

        if edge_jobs:
            asyncio.run(run_edge())
        if parler_jobs:
            eng = Parler()
            for i, j in enumerate(parler_jobs, 1):
                raw = tmpdir / f"{j['key']}.raw.wav"
                eng.synth(j["spoken"], j["voice"], raw)
                finish_audio(raw, j["cached"], j["voice"].get("fx"), normalize, max_pause)
                if not quiet:
                    print(f"  [parler {i}/{len(parler_jobs)}] {j.get('label', j['key'])}", flush=True)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)

    for j in jobs:
        j["out"].parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(j["cached"], j["out"])
        j["duration"] = round(wav_seconds(j["out"]), 3)


def assemble(jobs: list[dict], outdir: Path, lead: float, default_gap: float, title: str = "voiceover"):
    t = lead
    entries = []
    items = []
    for j in jobs:
        gap = float(j.get("gap", default_gap))
        start, end = t, t + j["duration"]
        entries.append({"id": j["id"], "who": j.get("who"), "text": j["text"], "spoken": j["spoken"],
                        "voice": {k: j["voice"].get(k) for k in ("engine", "voice", "rate", "pitch", "volume",
                                                                    "fx", "speaker", "description") if j["voice"].get(k) is not None},
                        "file": str(j["out"].relative_to(outdir)), "duration": j["duration"],
                        "start": round(start, 3), "end": round(end, 3), "gap": gap})
        items.append((j["out"], gap))
        t = end + gap
    total = round(t, 3)
    concat_wavs(items, outdir / f"{title}.wav", lead)
    write_srt(entries, outdir / f"{title}.srt")
    manifest = {"version": 1, "sample_rate": SR, "lead": lead, "total": total,
                "audio": f"{title}.wav", "subtitles": f"{title}.srt", "lines": entries}
    (outdir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    return manifest


# ---------------------------------------------------------------- commands

def lexicon_paths(args) -> list[Path]:
    paths = [] if args.no_default_lexicon else [DEFAULT_LEXICON]
    return paths + [Path(p) for p in (args.lexicon or [])]


def cmd_voices(args):
    print("edge (free, online):")
    names = EDGE_VOICES
    try:
        import edge_tts
        vs = asyncio.run(edge_tts.list_voices(proxy=_proxy()))
        live = [v for v in vs if v.get("Locale", "").startswith("mr")]
        if live:
            names = [v["ShortName"] for v in live]
            for v in live:
                print(f"  {v['ShortName']:<22} {v.get('Gender', '')}")
        else:
            raise RuntimeError
    except Exception:
        for n in names:
            print(f"  {n}  (offline list)")
    print("parler (local model, gated):")
    print("  speakers:", ", ".join(PARLER_SPEAKERS), " (recommended: Sanjay, Sunita)")
    print("  emotions:", ", ".join(PARLER_EMOTIONS))
    print("fx:", ", ".join(k for k in FX if k and k != "none"))


def cmd_check(args):
    cast = load_cast(args.cast)
    lines = load_lines(args.lines)
    rules = load_lexicon(lexicon_paths(args))
    errs, risks, by_who, chars = [], {}, {}, 0
    for who, v in cast.items():
        v = voice_for({"id": f"cast:{who}", "who": who}, cast)
        errs += validate_voice(v, f"cast {who}")
    for ln in lines:
        try:
            v = voice_for(ln, cast, args.voice)
            errs += validate_voice(v, f"line {ln['id']}")
        except Fail as e:
            errs.append(str(e))
        sp = spoken_text(ln["text"], rules)
        for w in LATIN_RE.findall(sp):
            risks.setdefault(w, []).append(ln["id"])
        by_who[ln.get("who")] = by_who.get(ln.get("who"), 0) + 1
        chars += len(sp)
        if len(sp) > 220:
            errs.append(f"line {ln['id']}: {len(sp)} characters; split it so timing and subtitles stay readable")
        if args.show:
            print(f"{ln['id']} [{ln.get('who')}] {sp}")
    est = chars / 10.0  # measured: Marathi edge voices speak about 8-14 characters per second
    print(f"{len(lines)} lines, {len(by_who)} speakers, about {est / 60:.1f} min of speech")
    for who, n in sorted(by_who.items(), key=lambda x: -x[1]):
        print(f"  {who}: {n}")
    unused = sorted(set(cast) - set(by_who))
    if unused:
        print("cast not used:", ", ".join(unused))
    if risks:
        print("Latin-script words left after the lexicon (may be mispronounced; add them to a lexicon):")
        for w, ids in sorted(risks.items()):
            print(f"  {w}  ({len(ids)}x, e.g. line {ids[0]})")
    if errs:
        print("problems:")
        for e in errs:
            print("  " + e)
        return 1
    print("ok")
    return 0


def cmd_say(args):
    cast = load_cast(args.cast)
    rules = load_lexicon(lexicon_paths(args))
    ln = {"id": "say", "who": args.who, "text": args.text}
    for k in ("voice", "rate", "pitch", "volume", "fx", "engine", "speaker", "description", "emotion"):
        if getattr(args, k, None) is not None:
            ln[k] = getattr(args, k)
    v = voice_for(ln, cast, args.voice or EDGE_VOICES[0])
    errs = validate_voice(v, "say")
    if errs:
        raise Fail("; ".join(errs))
    out = Path(args.output)
    cache = Path(args.cache) if args.cache else out.parent / ".marathi-voice-cache"
    job = {"id": "say", "text": args.text, "spoken": spoken_text(args.text, rules), "voice": v, "out": out}
    render([job], cache, 1, not args.no_normalize, quiet=True, max_pause=args.max_pause)
    print(f"wrote {out} ({job['duration']:.2f} s)")
    return 0


def cmd_batch(args):
    cast = load_cast(args.cast)
    lines = load_lines(args.lines)
    if args.only:
        keep = set(args.only.split(","))
        lines = [ln for ln in lines if ln["id"] in keep]
    rules = load_lexicon(lexicon_paths(args))
    outdir = Path(args.output)
    jobs, errs = [], []
    for ln in lines:
        v = voice_for(ln, cast, args.voice)
        errs += validate_voice(v, f"line {ln['id']}")
        jobs.append({"id": ln["id"], "who": ln.get("who"), "text": ln["text"], "gap": ln.get("gap", args.gap),
                     "spoken": spoken_text(ln["text"], rules), "voice": v,
                     "out": outdir / "lines" / f"{ln['id']}.wav", "label": f"{ln['id']} {ln.get('who')}"})
    if errs:
        raise Fail("fix these first (run `check`):\n  " + "\n  ".join(errs))
    if args.dry_run:
        for j in jobs:
            print(f"{j['id']} [{j['who']}] {j['voice'].get('voice') or j['voice'].get('speaker')} "
                  f"{j['voice'].get('rate', '')} {j['voice'].get('pitch', '')} fx={j['voice'].get('fx')}: {j['spoken']}")
        return 0
    t0 = time.time()
    cache = Path(args.cache) if args.cache else outdir / ".cache"
    render(jobs, cache, args.jobs, not args.no_normalize, max_pause=args.max_pause)
    m = assemble(jobs, outdir, args.lead, args.gap)
    print(f"wrote {outdir}/manifest.json, voiceover.wav ({m['total']:.1f} s), voiceover.srt, "
          f"{len(jobs)} line files in {time.time() - t0:.0f} s")
    return 0


def cmd_audition(args):
    cast = load_cast(args.cast)
    if not cast:
        raise Fail("audition needs --cast")
    rules = load_lexicon(lexicon_paths(args))
    outdir = Path(args.output)
    jobs, errs = [], []
    for who, raw in cast.items():
        v = voice_for({"id": who, "who": who}, cast)
        errs += validate_voice(v, f"cast {who}")
        text = raw.get("sample") or args.text
        name = raw.get("name", who)
        jobs.append({"id": re.sub(r"[^\w.-]+", "_", who), "who": who, "text": f"{name}: {text}",
                     "spoken": spoken_text(text, rules), "voice": v,
                     "out": outdir / "lines" / f"{re.sub(r'[^\w.-]+', '_', who)}.wav", "label": who})
    if errs:
        raise Fail("; ".join(errs))
    render(jobs, Path(args.cache) if args.cache else outdir / ".cache", args.jobs, not args.no_normalize,
           max_pause=args.max_pause)
    m = assemble(jobs, outdir, 0.3, 0.8, title="audition")
    print(f"wrote {outdir}/audition.wav ({m['total']:.1f} s) with {len(jobs)} voices; "
          f"audition.srt names who speaks when")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p, lines=False):
        p.add_argument("--cast", type=Path, help="cast JSON: WHO -> voice settings")
        p.add_argument("--lexicon", action="append", help="extra pronunciation lexicon JSON (repeatable)")
        p.add_argument("--no-default-lexicon", action="store_true", help="skip assets/lexicon.json")
        if lines:
            p.add_argument("lines", type=Path, help="lines file (.json, or .txt with `WHO: text`)")

    def synth_opts(p):
        p.add_argument("--jobs", type=int, default=4, help="parallel edge-tts requests (default 4)")
        p.add_argument("--cache", help="cache folder (default <output>/.cache)")
        p.add_argument("--no-normalize", action="store_true", help="skip loudness normalisation (-19 LUFS)")
        p.add_argument("--max-pause", type=float, default=0.7,
                       help="shorten pauses inside a line to this many seconds (0 keeps them; default 0.7)")

    sub.add_parser("voices", help="list Marathi voices")

    p = sub.add_parser("check", help="validate lines and cast, offline")
    common(p, lines=True)
    p.add_argument("--voice", help="voice for speakers missing from the cast")
    p.add_argument("--show", action="store_true", help="print the spoken text of every line")

    p = sub.add_parser("say", help="synthesize one line")
    common(p)
    p.add_argument("text")
    p.add_argument("-o", "--output", required=True)
    p.add_argument("--who", help="cast member to use")
    p.add_argument("--voice", choices=EDGE_VOICES)
    p.add_argument("--rate")
    p.add_argument("--pitch")
    p.add_argument("--volume")
    p.add_argument("--fx", choices=[k for k in FX if k])
    p.add_argument("--engine", choices=["edge", "parler"])
    p.add_argument("--speaker", choices=PARLER_SPEAKERS)
    p.add_argument("--description")
    p.add_argument("--emotion", choices=PARLER_EMOTIONS)
    p.add_argument("--cache")
    p.add_argument("--no-normalize", action="store_true")
    p.add_argument("--max-pause", type=float, default=0.7)

    p = sub.add_parser("batch", help="synthesize all lines + manifest, voiceover.wav, voiceover.srt")
    common(p, lines=True)
    synth_opts(p)
    p.add_argument("-o", "--output", required=True, help="output folder")
    p.add_argument("--voice", help="voice for speakers missing from the cast")
    p.add_argument("--gap", type=float, default=0.35, help="silence after each line in voiceover.wav (s)")
    p.add_argument("--lead", type=float, default=0.3, help="silence before the first line (s)")
    p.add_argument("--only", help="comma-separated line ids to (re)render")
    p.add_argument("--dry-run", action="store_true", help="show what would be spoken, synthesize nothing")

    p = sub.add_parser("audition", help="one sample per cast member + audition reel")
    common(p)
    synth_opts(p)
    p.add_argument("-o", "--output", required=True)
    p.add_argument("--text", default="नमस्कार. आज आपण इमारतीच्या लिफ्टचं काम कुठपर्यंत आलं ते पाहूया.",
                   help="sample sentence when a cast member has no `sample`")

    args = ap.parse_args(argv)
    try:
        return {"voices": cmd_voices, "check": cmd_check, "say": cmd_say,
                "batch": cmd_batch, "audition": cmd_audition}[args.cmd](args) or 0
    except Fail as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
