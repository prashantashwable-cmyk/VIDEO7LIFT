# -*- coding: utf-8 -*-
"""Post-production for the 3-minute pilot: every shot's frames -> graded 1080x1920
clips -> one master with burned Marathi subtitles, cards, finale graphics, the mix
and a soft SRT; then the QC gates.

    python aiec/pilot/post.py            -> aiec/build/pilot/AIEC_PILOT_3MIN_MARATHI_1080x1920.mp4
    python aiec/pilot/post.py --draft    missing shots become labelled slates (edit/sound check)

Needs: timeline.json, frames for every shot (pilot/render_pilot.sh, pilot/ui_clips.py,
reused proof / lip-sync frames), mix.wav (tools/mix_audio.py), overlays (ui/capture.js).
"""
import argparse, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "aiec", "tools"))
from subtitles import write_srt  # noqa: E402
from qc import check_video  # noqa: E402

sys.path.insert(0, HERE)
import seq  # noqa: E402
B = seq.B
_m = seq.script()
OUT_NAME = getattr(_m, "OUT_NAME", "AIEC_PILOT_3MIN_MARATHI")
OUT = os.path.join(B, OUT_NAME + "_1080x1920.mp4")
TITLE = getattr(_m, "TITLE", "AIEC Elevator OS — 3-minute pilot (Marathi)")
GRADE = ("colorbalance=rs=-0.04:gs=-0.01:bs=0.05:rh=0.04:gh=0.01:bh=-0.04,"
         "eq=contrast=1.04:saturation=1.06,unsharp=5:5:0.45:5:5:0.0,")
UI_GRADE = "eq=contrast=1.02,"
FADES = {  # shot id -> extra filters (times relative to the clip)
    "B01_CITY_NIGHT": lambda d: f"fade=t=in:st=0:d=0.9",
    "B02_BEDROOM_2AM": lambda d: "fade=t=in:st=0:d=0.3",
    "B05_SHAFT_STUCK": lambda d: f"fade=t=out:st={d - 0.12:.3f}:d=0.12:color=white",
    "A02_LOBBY_CALL": lambda d: "fade=t=in:st=0:d=0.25",
    "A13_COMMAND_CENTER": lambda d: "fade=t=in:st=0:d=0.35:color=white",
    "A16_FINALE": lambda d: f"fade=t=in:st=0:d=0.5,fade=t=out:st={d - 1.2:.3f}:d=1.2",
}


def run(cmd):
    subprocess.run(cmd, check=True)


def shot_fades(s):
    """fade_in / fade_out (s) and fade_color from the sequence script."""
    c = s.get("fade_color", "black")
    f = []
    if s.get("fade_in"):
        f.append(f"fade=t=in:st=0:d={s['fade_in']}:color={c}")
    if s.get("fade_out"):
        f.append(f"fade=t=out:st={s['dur'] - s['fade_out']:.3f}:d={s['fade_out']}:color={s.get('fade_out_color', c)}")
    return ",".join(f) or "null"


def frames_dir(s):
    return os.path.join(ROOT, s["frames_dir"]) if s["kind"] == "reuse" else os.path.join(B, "frames", s["id"])


def count(d):
    return len([f for f in os.listdir(d) if f.startswith("f_") and f.endswith(".jpg")]) if os.path.isdir(d) else 0


def clip(s, fps, draft):
    out = os.path.join(B, "clips", s["id"] + ".mp4")
    d = frames_dir(s)
    have = count(d)
    fade = FADES.get(s["id"], lambda _: "null")(s["dur"]) if seq.SEQ == "pilot" else shot_fades(s)
    look = UI_GRADE if s["kind"] == "ui" else GRADE
    vf = f"scale=1080:1920:flags=lanczos,{look}{fade},format=yuv420p"
    first = s.get("frames_start", 1) if s["kind"] == "reuse" else 1
    if have - (first - 1) >= s["frames"]:
        src = ["-framerate", str(fps), "-start_number", str(first), "-i", os.path.join(d, "f_%04d.jpg")]
    elif draft:
        label = f"{s['id']}  ·  {have}/{s['frames']} frames rendered"
        src = ["-f", "lavfi", "-i", f"color=c=0x101826:s=1080x1920:r={fps}:d={s['dur']}"]
        vf = (f"drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text='{label}':"
              f"fontcolor=0x8fa2bd:fontsize=34:x=(w-tw)/2:y=h*0.42,{vf}")
    else:
        raise SystemExit(f"{s['id']}: {have}/{s['frames']} frames — render first (or use --draft)")
    run(["ffmpeg", "-y", "-v", "error", *src, "-frames:v", str(s["frames"]), "-vf", vf,
         "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", "-r", str(fps), out])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    tl = json.load(open(os.path.join(B, "timeline.json"), encoding="utf-8"))
    fps, W, H = tl["fps"], tl["width"], tl["height"]
    os.makedirs(os.path.join(B, "clips"), exist_ok=True)
    clips = []
    for s in tl["shots"]:
        c = os.path.join(B, "clips", s["id"] + ".mp4")
        fresh = os.path.exists(c) and os.path.getmtime(c) > max(
            [os.path.getmtime(os.path.join(frames_dir(s), f)) for f in os.listdir(frames_dir(s))] or [0]) \
            and os.path.getmtime(c) > os.path.getmtime(os.path.join(B, "timeline.json")) \
            if os.path.isdir(frames_dir(s)) else False
        clips.append(c if fresh and count(frames_dir(s)) - (s.get("frames_start", 1) - 1) >= s["frames"]
                     else clip(s, fps, a.draft))
        print(f"  clip {s['id']:<20} {s['frames']}f")
    lst = os.path.join(B, "clips", "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{c}'\n" for c in clips)

    srt = os.path.join(B, OUT_NAME + ".srt")
    write_srt([l for s in tl["shots"] for l in s["lines"]], srt)
    overlays = json.load(open(os.path.join(B, "overlays.json"), encoding="utf-8"))

    inputs = ["-f", "concat", "-safe", "0", "-i", lst, "-i", os.path.join(B, "mix.wav")]
    fc = ["[0:v]vignette=angle=PI/5,noise=c0s=6:c0f=t+u,format=yuv420p[v0]"]
    last, idx = "v0", 2
    for k, o in enumerate(o for o in overlays if o.get("end_card")):  # blur + darken under the finale
        fi, d = o["start"], o["fade"]
        fc.append(f"[{last}]split[ea{k}][eb{k}]")
        fc.append(f"[eb{k}]gblur=sigma=16,format=rgba,fade=t=in:st={fi:.3f}:d={d}:alpha=1[ebl{k}]")
        fc.append(f"[ea{k}][ebl{k}]overlay=enable='gte(t,{fi:.3f})'[eu{k}]")
        fc.append(f"color=c=black:s={W}x{H}:r={fps}:d={tl['total']:.3f},format=rgba,colorchannelmixer=aa=0.5,"
                  f"fade=t=in:st={fi:.3f}:d={d}:alpha=1[dk{k}]")
        fc.append(f"[eu{k}][dk{k}]overlay=enable='gte(t,{fi:.3f})'[ed{k}]")
        last = f"ed{k}"
    for k, o in enumerate(overlays):
        # each overlay only exists for its own span (shifted to its start) -> fast composite
        span = max(0.1, o["end"] - o["start"])
        inputs += ["-loop", "1", "-framerate", str(fps), "-t", f"{span:.3f}", "-i", os.path.join(B, "ov", o["file"])]
        fo = max(o["fade"], span - o["fade"])
        fc.append(f"[{idx}:v]format=rgba,fade=t=in:st=0:d={o['fade']}:alpha=1,"
                  f"fade=t=out:st={fo:.3f}:d={o['fade']}:alpha=1,setpts=PTS-STARTPTS+{o['start']:.3f}/TB[o{k}]")
        fc.append(f"[{last}][o{k}]overlay=eof_action=pass:enable='between(t,{o['start']:.3f},{o['end']:.3f})'[w{k}]")
        last, idx = f"w{k}", idx + 1
    fc.append("[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
    inputs += ["-i", srt]
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fc),
         "-map", f"[{last}]", "-map", "[a]", "-map", f"{idx}:s",
         "-c:v", "libx264", "-preset", "veryfast" if a.draft else "slow", "-crf", "18", "-maxrate", "12M", "-bufsize", "24M",
         "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", str(fps), "-c:a", "aac", "-b:a", "192k",
         "-c:s", "mov_text", "-metadata:s:s:0", "language=mar",
         "-metadata", "title=" + TITLE + (" [DRAFT]" if a.draft else ""),
         "-movflags", "+faststart", "-t", f"{tl['total']:.3f}", a.out])
    res = check_video(a.out, tl["total"], srt)
    for r in res:
        print(f"  {r['result']:4}  {r['check']:<28} {r['detail']}")
    json.dump(res, open(a.out + ".qc.json", "w"), ensure_ascii=False, indent=1)
    fails = [r for r in res if r["result"] == "FAIL"]
    print("QC", "FAIL" if fails else "PASS", f"({len(res) - len(fails)}/{len(res)})", a.out)


if __name__ == "__main__":
    main()
