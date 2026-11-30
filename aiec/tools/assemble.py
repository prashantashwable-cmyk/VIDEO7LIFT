# -*- coding: utf-8 -*-
"""Assemble the 30-minute master from approved shot clips (blueprint §6 step 6, §12).

    python aiec/tools/assemble.py --project D:/AIEC_MOVIE [--burn-subs] [--allow-missing]

* Clips come from 12_RENDER_FINAL/<SHOT>.mov in manifest order. With
  --allow-missing a black slate carrying the shot ID stands in (rough cuts).
* Dialogue WAVs come from the manifest (build_manifest.py --tts); score,
  ambience and SFX are synthesised by mix_audio.py unless 10_MUSIC_SFX/score.wav exists.
* Output: 15_EXPORT/AIEC_ELEVATOR_OS_MARATHI_1080P.mp4 (+ .srt), then QC.
Kdenlive users can instead import the clips + mix.wav + SRT and finish there.
"""
import argparse, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
from mix_audio import mix  # noqa: E402
from subtitles import write_srt  # noqa: E402
from qc import check_video  # noqa: E402

AMB = {"CITY_NIGHT": "city_night", "BASEMENT_PIT": "shaft", "CONSTRUCTION_SHAFT": "shaft", "MACHINE_ROOM": "shaft",
       "MACHINE_ROOM_OLD": "shaft", "BEDROOM_NIGHT": "night_room"}


def mukta_ttf(out_dir):
    """libass needs TTF/OTF: convert the repo's Mukta woff2 (Devanagari + Latin) once."""
    from fontTools.ttLib import TTFont
    os.makedirs(out_dir, exist_ok=True)
    src = os.path.join(ROOT, "..", "film", "fonts")
    for name in ("mukta-devanagari-600-normal", "mukta-latin-600-normal"):
        dst = os.path.join(out_dir, name + ".ttf")
        if not os.path.exists(dst):
            f = TTFont(os.path.join(src, name + ".woff2"))
            f.flavor = None
            f.save(dst)
    return out_dir


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--manifest", default=os.path.join(ROOT, "production", "generated", "manifest.json"))
    ap.add_argument("--burn-subs", action="store_true")
    ap.add_argument("--allow-missing", action="store_true")
    a = ap.parse_args()
    man = json.load(open(a.manifest, encoding="utf8"))
    P = a.project
    tmp = os.path.join(P, "14_EDIT_PROJECT", "assemble")
    os.makedirs(tmp, exist_ok=True)

    parts = []
    for s in man["shots"]:
        clip = os.path.join(P, "12_RENDER_FINAL", s["shot_id"] + ".mov")
        if not os.path.exists(clip):
            if not a.allow_missing:
                raise SystemExit(f"missing {clip} (use --allow-missing for a rough cut)")
            clip = os.path.join(tmp, s["shot_id"] + "_slate.mov")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                            f"color=c=0x0b1b33:s=1080x1920:r=24:d={s['duration']}", "-vf",
                            f"drawtext=text='{s['shot_id']}':fontcolor=white:fontsize=72:x=(w-tw)/2:y=(h-th)/2",
                            "-c:v", "prores_ks", "-profile:v", "1", "-pix_fmt", "yuv422p10le", clip], check=True)
        parts.append(clip)
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").writelines(f"file '{p}'\n" for p in parts)

    shots = [{"start": s["start_frame"] / 24, "dur": s["duration"],
              "music": "hope" if s["shot_id"].endswith("SH002") or s["chapter"] == "24" else "dark",
              "amb": AMB.get(s["location"], "office" if "OFFICE" in s["location"] else "none"),
              "lines": [{**l, "wav": os.path.join(ROOT, "..", l["wav"])} for l in s["lines"] if l.get("wav")],
              "sfx": []} for s in man["shots"]]
    tl = os.path.join(tmp, "timeline.json")
    json.dump({"total": man["film"]["runtime_s"], "shots": shots}, open(tl, "w", encoding="utf8"), ensure_ascii=False)
    score = os.path.join(P, "10_MUSIC_SFX", "score.wav")
    wav = os.path.join(tmp, "mix.wav")
    if os.path.exists(score):
        wav = score
    else:
        mix(tl, wav)

    out_dir = os.path.join(P, "15_EXPORT")
    os.makedirs(out_dir, exist_ok=True)
    srt = write_srt([{"start": l["start"], "end": l["end"], "text": l["text"]}
                     for s in man["shots"] for l in s["lines"]], os.path.join(out_dir, "AIEC_MARATHI_SUBTITLES.srt"))
    vf = "format=yuv420p"
    if a.burn_subs:
        fonts = mukta_ttf(os.path.join(tmp, "fonts"))
        style = "FontName=Mukta,FontSize=13,PrimaryColour=&H00EEF7FB,OutlineColour=&H80000000,BorderStyle=1,Outline=1.6,Shadow=0.8,MarginV=95"
        vf = f"subtitles='{srt}':fontsdir='{fonts}':force_style='{style}',format=yuv420p"
    out = os.path.join(out_dir, "AIEC_ELEVATOR_OS_MARATHI_1080P.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-i", srt,
                    "-vf", vf, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000",
                    "-map", "0:v", "-map", "1:a", "-map", "2:s", "-c:v", "libx264", "-preset", "slow", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-b:a", "192k", "-c:s", "mov_text",
                    "-metadata:s:s:0", "language=mar", "-movflags", "+faststart",
                    "-t", str(man["film"]["runtime_s"]), out], check=True)
    res = check_video(out, man["film"]["runtime_s"], srt)
    for r in res:
        print(f"  {r['result']:4}  {r['check']:<28} {r['detail']}")
    print("wrote", out)


if __name__ == "__main__":
    main()
