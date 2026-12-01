# -*- coding: utf-8 -*-
"""Turn rendered frames + sound + text cards into a finished 9:16 shot.

usage: python3 film3d/tools/assemble_shot.py SHOT.json
SHOT.json:
  {"frames": "film3d/build/frames_s01", "pattern": "f_*.png", "rendered_fps": 12, "fps": 24,
   "audio": "film3d/build/s01_audio.wav", "out": "film3d/build/s01.mp4",
   "overlays": [{"png": "film3d/build/cards_s01/s01_location.png", "start": 0.3, "end": 2.8, "fade": 0.4}]}
Frames rendered every Nth frame play at rendered_fps and are brought up to fps by repeating
frames ("interpolate": "dup", default) or motion interpolation ("mci").
Output: H.264 1080x1920, AAC 192k, a light filmic grade, grain and vignette.
"""
import json
import subprocess
import sys
from pathlib import Path


def main(spec_path):
    s = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    frames = Path(s["frames"])
    n = len(sorted(frames.glob(s.get("pattern", "*.png"))))
    if n == 0:
        sys.exit(f"no frames in {frames}")
    rfps, fps = s.get("rendered_fps", 24), s.get("fps", 24)
    dur = n / rfps
    cmd = ["ffmpeg", "-y", "-v", "error", "-framerate", str(rfps), "-pattern_type", "glob",
           "-i", str(frames / s.get("pattern", "*.png"))]
    for ov in s.get("overlays", []):
        cmd += ["-loop", "1", "-framerate", str(fps), "-t", f"{dur:.3f}", "-i", ov["png"]]
    audio_idx = None
    if s.get("audio"):
        audio_idx = 1 + len(s.get("overlays", []))
        cmd += ["-i", s["audio"]]
    chain = []
    v = "[0:v]"
    if fps != rfps:
        # "mci" motion-interpolates (smooth, but tears on fast moves over railings/windows);
        # "dup" repeats frames (clean, slightly steppy). Rendering every frame beats both.
        if s.get("interpolate", "dup") == "mci":
            chain.append(f"{v}minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1[mi]")
        else:
            chain.append(f"{v}fps={fps}[mi]")
        v = "[mi]"
    chain.append(f"{v}scale=1080:1920:flags=lanczos,unsharp=5:5:0.45:5:5:0.0,"
                 "eq=contrast=1.04:saturation=1.06:gamma=0.98,"
                 "colorbalance=rs=0.02:bs=-0.02:rh=0.015:bh=-0.015,"
                 "vignette=angle=PI/5,noise=alls=5:allf=t,format=yuv420p[base]")
    v = "[base]"
    for i, ov in enumerate(s.get("overlays", []), 1):
        f = ov.get("fade", 0.3)
        st, en = ov["start"], ov["end"]
        chain.append(f"[{i}:v]format=rgba,fade=t=in:st={st}:d={f}:alpha=1,"
                     f"fade=t=out:st={en - f:.3f}:d={f}:alpha=1[o{i}]")
        chain.append(f"{v}[o{i}]overlay=0:0:enable='between(t,{st},{en})'[v{i}]")
        v = f"[v{i}]"
    cmd += ["-filter_complex", ";".join(chain), "-map", v]
    if audio_idx is not None:
        cmd += ["-map", f"{audio_idx}:a", "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "18", "-r", str(fps), "-t", f"{dur:.3f}",
            "-movflags", "+faststart", s["out"]]
    subprocess.run(cmd, check=True)
    print(f"wrote {s['out']} ({dur:.2f} s from {n} rendered frames)")


if __name__ == "__main__":
    main(sys.argv[1])
