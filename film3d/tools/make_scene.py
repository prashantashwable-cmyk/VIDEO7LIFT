# -*- coding: utf-8 -*-
"""Make one 3D scene end to end from its JSON: build -> light -> voice -> sound -> cards -> render -> assemble.

usage: python3 film3d/tools/make_scene.py film3d/scenes/s02.json [--steps build,light,...] [--preview 1,150,300]
  --steps    any of build,light,voice,audio,cards,render,assemble (default: all)
  --preview  render these frames small (360x640) to film3d/build/<id>_preview/ and stop
Scene JSON:
  {"id": "s02", "script": "film3d/scenes/s02_office.py", "seconds": 15.0, "render_step": 2, "samples": 8,
   "mood": ["--time", "afternoon", "--heading", "268"], "ambience": "office", "sfx": [[2.4, "shutter"]],
   "title": {"text": "...", "sub": "...", "start": 0.2, "end": 2.6},
   "location": {"text": "...", "sub": "...", "start": 0.3, "end": 2.9},
   "lines": [{"id": "s02_a", "who": "VINAYAK", "text": "...", "at": 0.5}, ...]}
Line fields other than id/who/text/at (fx, rate, pitch, voice, gap) go to marathi-voice as overrides.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / ".claude" / "skills"
BUILD = ROOT / "film3d" / "build"
FPS = 24
ALL = ["build", "light", "voice", "audio", "cards", "render", "assemble"]


def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd[:6]), "..." if len(cmd) > 6 else "", flush=True)
    subprocess.run([str(c) for c in cmd], check=True, cwd=ROOT, **kw)


def blender(*args, quiet=True):
    cmd = ["blender", "-b", *args]
    p = subprocess.run([str(c) for c in cmd], cwd=ROOT, capture_output=True, text=True)
    for ln in p.stdout.splitlines():
        if ln.startswith("@@JSON@@") or "Error" in ln or "Traceback" in ln:
            print("  " + ln[:400])
    if p.returncode != 0:
        print(p.stdout[-3000:], p.stderr[-2000:])
        raise SystemExit(f"blender failed ({p.returncode})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scene")
    ap.add_argument("--steps", default=",".join(ALL))
    ap.add_argument("--preview", default=None)
    a = ap.parse_args()
    S = json.loads(Path(a.scene).read_text(encoding="utf-8"))
    sid = S["id"]
    frames = int(round(S["seconds"] * FPS))
    step = int(S.get("render_step", 1))
    blend, lit = BUILD / f"{sid}.blend", BUILD / f"{sid}_lit.blend"
    frames_dir, voice_dir = BUILD / f"frames_{sid}", BUILD / f"voice_{sid}"
    lines_json, audio = BUILD / f"{sid}_lines.json", BUILD / f"{sid}_audio.wav"
    cards_json, cards_dir, shot_json = BUILD / f"{sid}_cards.json", BUILD / f"cards_{sid}", BUILD / f"{sid}_shot.json"
    out = BUILD / f"{sid}.mp4"
    steps = a.steps.split(",")
    BUILD.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    if "build" in steps:
        blender("--factory-startup", "--python-exit-code", "1", "-P", S["script"], "--", "--save", blend, "--frames", frames)
    if "light" in steps:
        blender(blend, "--factory-startup", "--python-exit-code", "1", "-P",
                SKILLS / "blender-time-of-day" / "scripts" / "scene_mood.py", "--", *S["mood"], "--save", lit)
    if a.preview:
        pdir = BUILD / f"{sid}_preview"
        pdir.mkdir(exist_ok=True)
        fl = []
        for f in a.preview.split(","):
            fl += ["-f", f]
        blender(lit, "--factory-startup", "-P", ROOT / "film3d" / "tools" / "cpu_render_settings.py",
                "-o", pdir / "p_####", "-F", "JPEG", *fl, "--", "6", "360", "640")
        print(f"preview frames in {pdir}")
        return
    if "voice" in steps:
        lines = [{k: v for k, v in ln.items() if k != "at"} for ln in S["lines"]]
        lines_json.write_text(json.dumps({"lines": lines}, ensure_ascii=False, indent=1), encoding="utf-8")
        env = dict(os.environ)
        if Path("/root/.ccr/ca-bundle.crt").exists():
            env.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")
        run([sys.executable, SKILLS / "marathi-voice" / "scripts" / "marathi_voice.py", "batch", lines_json,
             "--cast", SKILLS / "marathi-voice" / "assets" / "cast-aiec.json", "-o", voice_dir, "--jobs", "2"], env=env)
    if "audio" in steps:
        timed = BUILD / f"{sid}_timed_lines.json"
        timed.write_text(json.dumps({"lines": S["lines"]}, ensure_ascii=False), encoding="utf-8")
        sfx = ",".join(f"{t}:{k}" for t, k in S.get("sfx", []))
        run([sys.executable, ROOT / "film3d" / "tools" / "shot_audio.py", timed, voice_dir, frames / FPS, audio,
             "--ambience", S.get("ambience", "exterior")] + (["--sfx", sfx] if sfx else []))
    if "cards" in steps:
        manifest = json.loads((voice_dir / "manifest.json").read_text(encoding="utf-8"))
        dur = {ln["id"]: ln["duration"] for ln in manifest["lines"]}
        cards, overlays = [], []
        for kind in ("title", "location"):
            if S.get(kind):
                c = S[kind]
                cards.append({"id": f"{sid}_{kind}", "kind": kind, "text": c["text"], "sub": c.get("sub", "")})
                overlays.append({"png": str(cards_dir / f"{sid}_{kind}.png"), "start": c["start"], "end": c["end"],
                                 "fade": 0.45})
        for ln in S["lines"]:
            if ln.get("subtitle", True):
                cid = f"{ln['id']}_sub"
                cards.append({"id": cid, "kind": "subtitle", "text": ln["text"]})
                overlays.append({"png": str(cards_dir / f"{cid}.png"), "start": ln["at"],
                                 "end": round(ln["at"] + dur[ln["id"]] + 0.2, 2), "fade": 0.18})
        cards_json.write_text(json.dumps(cards, ensure_ascii=False, indent=1), encoding="utf-8")
        run(["node", ROOT / "film3d" / "tools" / "text_cards.js", cards_json, cards_dir])
        shot = {"frames": str(frames_dir), "pattern": "f_*.png", "rendered_fps": FPS // step, "fps": FPS,
                "audio": str(audio), "out": str(out), "overlays": overlays}
        shot_json.write_text(json.dumps(shot, ensure_ascii=False, indent=1), encoding="utf-8")
    if "render" in steps:
        frames_dir.mkdir(parents=True, exist_ok=True)
        for old in frames_dir.glob("f_*.png"):
            old.unlink()
        log = BUILD / f"render_{sid}.log"
        t1 = time.time()
        with open(log, "w") as fh:
            subprocess.run(["blender", "-b", str(lit), "--factory-startup", "-P",
                            str(ROOT / "film3d" / "tools" / "cpu_render_settings.py"),
                            "-o", str(frames_dir / "f_####"), "-F", "PNG", "-s", "1", "-e", str(frames), "-j", str(step),
                            "-a", "--", str(S.get("samples", 8)), "720", "1280"], cwd=ROOT, stdout=fh, stderr=fh, check=True)
        n = len(list(frames_dir.glob("f_*.png")))
        print(f"rendered {n} frames in {(time.time() - t1) / 60:.1f} min ({(time.time() - t1) / max(n, 1):.1f} s/frame)")
    if "assemble" in steps:
        run([sys.executable, ROOT / "film3d" / "tools" / "assemble_shot.py", shot_json])
    print(f"{sid} done in {(time.time() - t0) / 60:.1f} min -> {out}")


if __name__ == "__main__":
    main()
