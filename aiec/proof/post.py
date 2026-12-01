# -*- coding: utf-8 -*-
"""Post-production for the 60 s proof: frames -> graded 1080x1920 master with
burned Marathi subtitles, cards, end card, mixed audio and a soft SRT track.

    python aiec/proof/post.py [--scale 2]      -> aiec/build/proof/AIEC_PROOF_60S_MARATHI_1080x1920.mp4

Steps: per-shot clips (with shot-level fades) -> concat -> upscale (if frames
were rendered below 1080x1920) -> grade (teal shadows / warm highlights),
vignette, film grain -> overlays -> loudness-normalised audio -> H.264/AAC.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
from subtitles import write_srt  # noqa: E402

B = os.path.normpath(os.path.join(HERE, "..", "build", "proof"))
OUT = os.path.join(B, "AIEC_PROOF_60S_MARATHI_1080x1920.mp4")
FADES = {  # shot id -> extra ffmpeg filters on that clip (times relative to the clip)
    "P01_CITY_NIGHT": lambda d: f"fade=t=in:st=0:d=0.9,fade=t=out:st={d - 0.25:.3f}:d=0.25",
    "P02_BEDROOM_2AM": lambda d: "fade=t=in:st=0:d=0.3",
    "P05_SHAFT_STUCK": lambda d: f"fade=t=out:st={d - 0.12:.3f}:d=0.12:color=white",
    "P06_COMMAND_CENTER": lambda d: "fade=t=in:st=0:d=0.35:color=white",
}


def run(cmd):
    print("+", " ".join(cmd[:6]), "…")
    subprocess.run(cmd, check=True)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", default=os.path.join(B, "frames"), help="folder with <SHOT>/f_####.jpg")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    tl = json.load(open(os.path.join(B, "timeline.json"), encoding="utf8"))
    fps = tl["fps"]
    clips = []
    os.makedirs(os.path.join(B, "clips"), exist_ok=True)
    for s in tl["shots"]:
        fdir = os.path.join(a.frames, s["id"])
        have = len([f for f in os.listdir(fdir) if f.startswith("f_")]) if os.path.isdir(fdir) else 0
        if have != s["frames"]:
            raise SystemExit(f"{s['id']}: {have}/{s['frames']} frames rendered")
        clip = os.path.join(B, "clips", s["id"] + ".mp4")
        vf = FADES.get(s["id"], lambda d: "null")(s["dur"])
        run(["ffmpeg", "-y", "-v", "error", "-framerate", str(fps), "-start_number", "1",
             "-i", os.path.join(fdir, "f_%04d.jpg"), "-vf", vf, "-c:v", "libx264", "-crf", "10",
             "-preset", "fast", "-pix_fmt", "yuv420p", clip])
        clips.append(clip)
    lst = os.path.join(B, "clips", "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{c}'\n" for c in clips)

    overlays = json.load(open(os.path.join(B, "overlays.json")))
    srt = os.path.join(B, "AIEC_PROOF_60S_MARATHI.srt")
    write_srt([l for s in tl["shots"] for l in s["lines"]], srt)

    W, H = tl["width"], tl["height"]
    inputs = ["-f", "concat", "-safe", "0", "-i", lst, "-i", os.path.join(B, "mix.wav")]
    fc = [f"[0:v]scale={W}:{H}:flags=lanczos,unsharp=5:5:0.55:5:5:0.0,"
          "colorbalance=rs=-0.04:gs=-0.01:bs=0.05:rh=0.04:gh=0.01:bh=-0.04,"
          "eq=contrast=1.04:saturation=1.06,vignette=angle=PI/5,"
          "noise=c0s=7:c0f=t+u,format=yuv420p[v0]"]
    last, idx = "v0", 2
    for k, o in enumerate(o for o in overlays if o.get("end_card")):
        # blur + darken the picture under the end card, below every overlay so
        # subtitles stay at full brightness
        fi, d = o["start"], o["fade"]
        fc.append(f"[{last}]split[ea{k}][eb{k}]")
        fc.append(f"[eb{k}]gblur=sigma=16,format=rgba,fade=t=in:st={fi:.3f}:d={d}:alpha=1[ebl{k}]")
        fc.append(f"[ea{k}][ebl{k}]overlay=enable='gte(t,{fi:.3f})'[eu{k}]")
        fc.append(f"color=c=black:s={W}x{H}:r={fps}:d={tl['total']:.3f},format=rgba,colorchannelmixer=aa=0.55,"
                  f"fade=t=in:st={fi:.3f}:d={d}:alpha=1[dk{k}]")
        fc.append(f"[eu{k}][dk{k}]overlay=enable='gte(t,{fi:.3f})'[ed{k}]")
        last = f"ed{k}"
    for k, o in enumerate(overlays):
        inputs += ["-loop", "1", "-framerate", str(fps), "-t", f"{tl['total']:.3f}", "-i", os.path.join(B, "ov", o["file"])]
        fi, fo = o["start"], max(o["start"] + o["fade"], o["end"] - o["fade"])
        fc.append(f"[{idx}:v]format=rgba,fade=t=in:st={fi:.3f}:d={o['fade']}:alpha=1,"
                  f"fade=t=out:st={fo:.3f}:d={o['fade']}:alpha=1[o{k}]")
        fc.append(f"[{last}][o{k}]overlay=enable='between(t,{fi:.3f},{o['end']:.3f})'[w{k}]")
        last, idx = f"w{k}", idx + 1
    fc.append("[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
    inputs += ["-i", srt]
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fc),
         "-map", f"[{last}]", "-map", "[a]", "-map", f"{idx}:s",
         "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-maxrate", "12M", "-bufsize", "24M", "-profile:v", "high", "-pix_fmt", "yuv420p",
         "-r", str(fps), "-c:a", "aac", "-b:a", "192k", "-c:s", "mov_text",
         "-metadata:s:s:0", "language=mar", "-metadata", "title=AIEC Elevator OS — 60s Proof (Marathi)",
         "-movflags", "+faststart", "-t", f"{tl['total']:.3f}", a.out])
    print("wrote", a.out)


if __name__ == "__main__":
    main()
