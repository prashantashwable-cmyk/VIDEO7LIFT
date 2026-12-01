# -*- coding: utf-8 -*-
"""Build the 30-minute shot manifest, Marathi subtitles and readable screenplay.

    python aiec/tools/build_manifest.py            # estimated dialogue timing
    python aiec/tools/build_manifest.py --tts      # exact timing from generated voices

Outputs (aiec/production/generated/):
  manifest.json / manifest.csv     one row per shot (blueprint §8 fields + frames/timecodes)
  AIEC_MARATHI_SUBTITLES.srt       full-film subtitles
  SCREENPLAY_MARATHI.md            shooting script, coverage report, character bible
Validates: exactly 30:00 = 43,200 frames @ 24 fps, unique shot IDs, every line fits its shot.
"""
import argparse, csv, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
REPO = os.path.normpath(os.path.join(ROOT, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "production"))
from screenplay import CHAPTERS, CLAIM_SAFETY  # noqa: E402
from characters import CHARACTERS, BY_ID, CONTINUITY_RULES  # noqa: E402
from subtitles import write_srt, ts  # noqa: E402

FPS, RUNTIME = 24, 30 * 60
GEN = os.path.join(ROOT, "production", "generated")
SPEAKER = {"NARRATOR_M": "निवेदक", "NARRATOR_F": "निवेदिका", "CUSTOMER": "ग्राहक", "POOJA_PHONE": "पूजा (फोन)"}
SPEAKER.update({c["voice"]: c["name"] for c in CHARACTERS})
CHARS_PER_SEC = 11.5  # measured on mr-IN neural voices at +0% rate


def sec(tc):
    m, s = tc.split(":")
    return int(m) * 60 + int(s)


def tc(t):
    m, s = divmod(t, 60)
    return f"{int(m):02d}:{s:05.2f}"


def norm_line(ln):
    who, text, *extra = ln
    opt = extra[0] if extra else {}
    return {"who": who, "text": opt.get("tts", text) if "tts" in opt else text, "sub": opt.get("sub", text),
            "gap": 0.5}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tts", action="store_true", help="synthesize voices (edge-tts / IndicF5) for exact timing")
    a = ap.parse_args()

    lines_all = [norm_line(l) for ch in CHAPTERS for sh in ch["shots"] for l in sh.get("lines", [])]
    if a.tts:
        from voice import synthesize
        synthesize(lines_all, os.path.join(ROOT, "build", "film", "voice"))
    for l in lines_all:
        l.setdefault("dur", round(len(l["text"]) / CHARS_PER_SEC + 0.3, 2))
    it = iter(lines_all)

    shots, chapters, ids = [], [], set()
    for ch in CHAPTERS:
        c0, c1 = sec(ch["tc"][0]), sec(ch["tc"][1])
        D, n = c1 - c0, len(ch["shots"])
        prepared = []
        for sh in ch["shots"]:
            ls = [next(it) for _ in sh.get("lines", [])]
            need = sum(l["dur"] + l["gap"] for l in ls) + (3.0 if ls else 0.0)
            prepared.append((sh, ls, need))
        need_total = sum(max(p[2], 4.0) for p in prepared)
        if need_total > D:
            raise SystemExit(f"Chapter {ch['ch']}: dialogue needs {need_total:.1f}s > {D}s")
        spare = D - need_total
        durs = [max(p[2], 4.0) + spare / n for p in prepared]
        frames = [int(round(d * FPS)) for d in durs]
        frames[-1] = D * FPS - sum(frames[:-1])  # chapter boundaries stay frame-exact
        f0 = c0 * FPS
        ch_dialogue = 0.0
        for k, ((sh, ls, need), nf) in enumerate(zip(prepared, frames)):
            sid = f"CH{ch['ch']:02d}_SH{k + 1:03d}"
            assert sid not in ids
            ids.add(sid)
            st, dur = f0 / FPS, nf / FPS
            block = sum(l["dur"] + l["gap"] for l in ls)
            cur = st + (1.5 if k == 0 else max(1.5, min(dur * 0.35, dur - block - 1.5)))
            placed = []
            for l in ls:
                placed.append({"who": l["who"], "speaker": SPEAKER.get(l["who"], l["who"]), "text": l["sub"],
                               "tts_text": l["text"], "start": round(cur, 3), "end": round(cur + l["dur"], 3),
                               "wav": os.path.relpath(l["wav"], REPO) if l.get("wav") else None})
                cur += l["dur"] + l["gap"]
                ch_dialogue += l["dur"]
            if placed and placed[-1]["end"] > st + dur:
                raise SystemExit(f"{sid}: dialogue overruns shot")
            shots.append({
                "shot_id": sid, "chapter": f"{ch['ch']:02d}", "chapter_title": ch["title"],
                "start_tc": tc(st), "end_tc": tc(st + dur), "start_frame": f0, "end_frame": f0 + nf - 1,
                "frames": nf, "duration": round(dur, 3), "characters": sh["chars"], "location": sh["loc"],
                "camera": sh["camera"], "lighting": sh["light"], "description": sh["desc"],
                "audio": sorted({l["who"] for l in placed}), "lines": placed, "flags": sh.get("flags", []),
                "end_card": sh.get("end_card"), "blend": f"07_CAMERA_SHOTS/{sid}.blend",
                "render_status": "Pending", "qc_status": "Pending"})
            f0 += nf
        chapters.append({"chapter": f"{ch['ch']:02d}", "title": ch["title"], "event": ch["event"],
                         "tc": list(ch["tc"]), "seconds": D, "dialogue_seconds": round(ch_dialogue, 1),
                         "dialogue_coverage": round(ch_dialogue / D, 3)})

    total_frames = sum(s["frames"] for s in shots)
    if total_frames != RUNTIME * FPS:
        raise SystemExit(f"runtime {total_frames} frames != {RUNTIME * FPS}")
    os.makedirs(GEN, exist_ok=True)
    manifest = {
        "film": {"title": "AIEC Elevator OS — The Digital Transformation of the Indian Elevator Industry",
                 "language": "mr", "runtime_s": RUNTIME, "fps": FPS, "resolution": [1080, 1920],
                 "aspect": "9:16", "timing": "tts" if a.tts else "estimated"},
        "chapters": chapters, "shots": shots,
        "locations": sorted({s["location"] for s in shots}),
        "totals": {"shots": len(shots), "frames": total_frames,
                   "dialogue_seconds": round(sum(c["dialogue_seconds"] for c in chapters), 1)},
    }
    with open(os.path.join(GEN, "manifest.json"), "w", encoding="utf8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    with open(os.path.join(GEN, "manifest.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Shot ID", "Chapter", "Start TC", "End TC", "Frames", "Duration (s)", "Characters",
                    "Location", "Camera", "Lighting", "Audio", "Flags", "Render status", "QC status", "Description"])
        for s in shots:
            w.writerow([s["shot_id"], s["chapter"], s["start_tc"], s["end_tc"], s["frames"], s["duration"],
                        " ".join(s["characters"]), s["location"], s["camera"], s["lighting"],
                        " + ".join(s["audio"]), " ".join(s["flags"]), s["render_status"], s["qc_status"],
                        s["description"]])
    srt_lines = [{"start": l["start"], "end": l["end"], "text": l["text"]} for s in shots for l in s["lines"]]
    write_srt(srt_lines, os.path.join(GEN, "AIEC_MARATHI_SUBTITLES.srt"))
    write_markdown(manifest)
    print(f"shots={len(shots)} frames={total_frames} ({total_frames / FPS / 60:.0f} min) "
          f"dialogue={manifest['totals']['dialogue_seconds']}s timing={manifest['film']['timing']}")


def write_markdown(m):
    out = ["# AIEC Elevator OS — 30 मिनिटांची मराठी पटकथा (Shooting Script)", "",
           f"Runtime 30:00 · {m['totals']['frames']:,} frames @ 24 fps · 1080×1920 (9:16) · "
           f"{m['totals']['shots']} shots · dialogue timing: **{m['film']['timing']}**", "",
           "> स्रोत: Production Blueprint v1.0 (30 Nov 2026), §3 timeline + §5 screenplay. "
           "हा फाईल `aiec/tools/build_manifest.py` ने तयार होतो — थेट संपादित करू नका; "
           "`aiec/production/screenplay.py` बदला.", "",
           "## दावा-सुरक्षा (Claim safety)", "", CLAIM_SAFETY, "",
           "## संवाद-कव्हरेज (Dialogue coverage)", "",
           "| प्रकरण | शीर्षक | वेळ | कालावधी | संवाद | कव्हरेज |", "|---|---|---|---:|---:|---:|"]
    for c in m["chapters"]:
        out.append(f"| {c['chapter']} | {c['title']} | {c['tc'][0]}–{c['tc'][1]} | {c['seconds']}s | "
                   f"{c['dialogue_seconds']}s | {c['dialogue_coverage'] * 100:.0f}% |")
    tot = m["totals"]["dialogue_seconds"]
    out += ["", f"एकूण संवाद ≈ **{tot / 60:.1f} मिनिटे** / 30 मिनिटे. उरलेला वेळ दृश्य-कथन, संगीत, UI डेमो "
            "आणि सिनेमॅटिक पॉजसाठी आहे. 30 मिनिटे पूर्ण भरण्यासाठी प्रत्येक प्रकरणात अतिरिक्त निवेदन/संवाद "
            "लिहून मंजूर करावे लागतील (Milestone M1).", ""]
    shots_by_ch = {}
    for s in m["shots"]:
        shots_by_ch.setdefault(s["chapter"], []).append(s)
    for c in m["chapters"]:
        out += [f"## {c['chapter']}. {c['title']}  `{c['tc'][0]}–{c['tc'][1]}`", "", f"*{c['event']}*", ""]
        for s in shots_by_ch[c["chapter"]]:
            flags = (" · ⚑ " + ", ".join(s["flags"])) if s["flags"] else ""
            chars = ", ".join(BY_ID[x]["name"] if x in BY_ID else x for x in s["characters"]) or "—"
            out += [f"### {s['shot_id']} · {s['start_tc']}–{s['end_tc']} · {s['duration']:.1f}s{flags}", "",
                    s["description"], "",
                    f"- **स्थळ:** `{s['location']}` · **पात्रे:** {chars}",
                    f"- **कॅमेरा:** {s['camera']} · **प्रकाश:** {s['lighting']}", ""]
            for l in s["lines"]:
                out.append(f"> **{l['speaker']}** `{ts(l['start'])[3:8]}` — {l['text']}  ")
            if s["lines"]:
                out.append("")
            if s.get("end_card"):
                out += [f"**END CARD:** {s['end_card']}", ""]
    out += ["## पात्र-बायबल (Character bible)", "", "| CHAR_ID | नाव | भूमिका | वय | आवाज | ओळख |",
            "|---|---|---|---|---|---|"]
    for c in CHARACTERS:
        out.append(f"| `{c['id']}` | {c['name']} | {c['role']} | {c['age']} | `{c['voice']}` | {c['look']} |")
    out += ["", "**सातत्य नियम:**", ""] + [f"- {r}" for r in CONTINUITY_RULES]
    out += ["", "## लोकेशन / Environment asset list", "",
            ", ".join(f"`{l}`" for l in m["locations"]), ""]
    with open(os.path.join(GEN, "SCREENPLAY_MARATHI.md"), "w", encoding="utf8") as f:
        f.write("\n".join(out))


if __name__ == "__main__":
    main()
