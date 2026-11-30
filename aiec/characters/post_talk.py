# -*- coding: utf-8 -*-
"""Finish a dialogue shot: frames -> graded 1080x1920 MP4 with voice, room tone,
burned Marathi subtitles and a soft SRT; then run the QC gates.

    python aiec/characters/post_talk.py LIPSYNC_RAJESH
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from subtitles import write_srt  # noqa: E402
from qc import check_video  # noqa: E402

B = os.path.join(ROOT, "build", "lipsync")


def resolve(p):
    return p if os.path.isabs(p) else os.path.normpath(os.path.join(ROOT, "..", p))


def main():
    sid = sys.argv[1] if len(sys.argv) > 1 else "LIPSYNC_RAJESH"
    meta = json.load(open(os.path.join(B, sid + "_audio.json"), encoding="utf-8"))
    dur, fps = meta["duration"], meta["fps"]
    frames = os.path.join(B, "frames")
    out = os.path.join(B, sid + "_1080x1920.mp4")

    # audio: dialogue at its offsets + low room tone, loudness-normalised later
    ins, flt, mix = [], [], []
    for k, ln in enumerate(meta["lines"]):
        ins += ["-i", ln["wav"]]
        ms = int(ln["start"] * 1000)
        flt.append(f"[{k}:a]aresample=48000,adelay={ms}|{ms},apad[d{k}]")
        mix.append(f"[d{k}]")
    nl = len(meta["lines"])
    ins += ["-f", "lavfi", "-i", f"anoisesrc=color=brown:amplitude=0.012:sample_rate=48000:duration={dur}"]
    flt.append(f"[{nl}:a]lowpass=f=900,volume=0.6[rt]")
    flt.append(f"{''.join(mix)}[rt]amix=inputs={nl + 1}:normalize=0,atrim=0:{dur},"
               "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
    lines = [{"start": ln["start"], "end": ln["start"] + float(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", ln["wav"]],
        capture_output=True, text=True).stdout), "text": ln["text"], "who": "RAJESH"} for ln in meta["lines"]]
    srt = os.path.join(B, sid + ".srt")
    write_srt(lines, srt)

    # picture: upscale + the proof grade, then subtitle PNG overlays with fades
    vin = ["-framerate", str(fps), "-i", os.path.join(frames, "f_%04d.jpg")]
    fc = ["[V]scale=1080:1920:flags=lanczos,unsharp=5:5:0.45:5:5:0.0,"
          "colorbalance=rs=-0.03:gs=-0.01:bs=0.04:rh=0.03:gh=0.01:bh=-0.03,"
          "eq=contrast=1.03:saturation=1.04,vignette=angle=PI/5,noise=c0s=5:c0f=t+u,"
          f"fade=t=in:st=0:d=0.5,fade=t=out:st={dur - 0.6:.2f}:d=0.6,format=yuv420p[v0]"]
    last = "v0"
    sub_in = []
    base = nl + 2  # inputs: lines, roomtone, video, then subtitle pngs
    for k, s in enumerate(meta.get("subs", [])):
        sub_in += ["-loop", "1", "-framerate", str(fps), "-t", str(dur), "-i", resolve(s["png"])]
        fo = s["end"] - 0.12
        fc.append(f"[{base + k}:v]format=rgba,fade=t=in:st={s['start']}:d=0.12:alpha=1,"
                  f"fade=t=out:st={fo:.3f}:d=0.12:alpha=1[s{k}]")
        fc.append(f"[{last}][s{k}]overlay=enable='between(t,{s['start']},{s['end']})'[w{k}]")
        last = f"w{k}"
    fc[0] = fc[0].replace("[V]", f"[{nl + 1}:v]")
    cmd = ["ffmpeg", "-y", "-v", "error", *ins, *vin, *sub_in, "-i", srt,
           "-filter_complex", ";".join(flt + fc), "-map", f"[{last}]", "-map", "[a]",
           "-map", f"{base + len(meta.get('subs', []))}:s",
           "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-maxrate", "12M", "-bufsize", "24M",
           "-pix_fmt", "yuv420p", "-r", str(fps), "-c:a", "aac", "-b:a", "192k", "-c:s", "mov_text",
           "-metadata:s:s:0", "language=mar", "-movflags", "+faststart", "-t", str(dur), out]
    subprocess.run(cmd, check=True)
    res = check_video(out, dur, srt)
    for r in res:
        print(f"  {r['result']:4}  {r['check']:<28} {r['detail']}")
    json.dump(res, open(out + ".qc.json", "w"), ensure_ascii=False, indent=1)
    fails = [r for r in res if r["result"] == "FAIL"]
    print("QC", "FAIL" if fails else "PASS", f"({len(res) - len(fails)}/{len(res)})", out)


if __name__ == "__main__":
    main()
