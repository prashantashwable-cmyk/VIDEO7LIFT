# -*- coding: utf-8 -*-
"""Quality gates for renders and masters (blueprint §8–12).

    python aiec/tools/qc.py video FILE.mp4 [--duration 60] [--srt FILE.srt]
    python aiec/tools/qc.py frames DIR --count 294

video : 1080x1920, 24 fps CFR, H.264 yuv420p, AAC 48 kHz, duration ± 1 frame,
        audio length matches video, integrated loudness, no long black/silent gaps,
        subtitle file parses and stays inside the runtime.
frames: no missing or zero-byte frames in f_0001…f_NNNN.
Writes <file>.qc.json and exits non-zero on any FAIL.
"""
import argparse, json, os, re, subprocess, sys


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path],
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def ff_detect(path, filt, pattern):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vf" if "black" in filt else "-af",
                        filt, "-f", "null", "-"], capture_output=True, text=True)
    return re.findall(pattern, r.stderr)


def loudness(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    return float(m[-1]) if m else None


def check_video(path, duration=None, srt=None, w=1080, h=1920, fps=24):
    info = probe(path)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    num, den = map(int, v["avg_frame_rate"].split("/"))
    vdur = float(v.get("duration", info["format"]["duration"]))
    res = []

    def gate(name, ok, detail):
        res.append({"check": name, "result": "PASS" if ok else "FAIL", "detail": detail})
    gate("resolution", (v["width"], v["height"]) == (w, h), f"{v['width']}x{v['height']}")
    gate("aspect 9:16", v["width"] * 16 == v["height"] * 9, f"{v['width']}:{v['height']}")
    gate("frame rate", abs(num / den - fps) < 0.01, f"{num / den:.3f} fps")
    gate("codec", v["codec_name"] == "h264" and v.get("pix_fmt") == "yuv420p", f"{v['codec_name']} {v.get('pix_fmt')}")
    if duration:
        gate("duration", abs(vdur - duration) <= 1.0 / fps + 1e-3, f"{vdur:.3f}s (target {duration}s)")
    gate("audio present", a is not None, a["codec_name"] if a else "none")
    if a:
        adur = float(a.get("duration", vdur))
        gate("audio sync/length", abs(adur - vdur) < 0.1, f"audio {adur:.3f}s vs video {vdur:.3f}s")
        gate("audio 48 kHz", a.get("sample_rate") == "48000", a.get("sample_rate"))
        lufs = loudness(path)
        gate("loudness", lufs is not None and -17 <= lufs <= -11, f"{lufs} LUFS integrated (target -14)")
    blacks = ff_detect(path, "blackdetect=d=1.5:pix_th=0.06", r"black_duration:([\d.]+)")
    gate("no long black gaps (>1.5s)", not blacks, f"{len(blacks)} found")
    if a:
        sil = ff_detect(path, "silencedetect=n=-55dB:d=3", r"silence_duration: ([\d.]+)")
        gate("no dead air (>3s)", not sil, f"{len(sil)} found")
    if srt:
        txt = open(srt, encoding="utf-8").read()
        cues = re.findall(r"(\d\d):(\d\d):(\d\d),(\d{3}) --> (\d\d):(\d\d):(\d\d),(\d{3})", txt)
        ends = [int(c[4]) * 3600 + int(c[5]) * 60 + int(c[6]) + int(c[7]) / 1000 for c in cues]
        gate("subtitles", bool(cues) and max(ends) <= vdur + 0.05, f"{len(cues)} cues, last ends {max(ends):.2f}s")
    return res


def check_frames(d, count, ext=None):
    files = sorted(f for f in os.listdir(d) if f.startswith("f_"))
    ext = ext or (files[0].rsplit(".", 1)[1] if files else "jpg")
    missing = [i for i in range(1, count + 1) if not os.path.exists(os.path.join(d, f"f_{i:04d}.{ext}"))]
    def bad(f):
        p = os.path.join(d, f)
        if os.path.getsize(p) == 0:
            return True
        if f.endswith(".jpg"):
            with open(p, "rb") as fh:
                fh.seek(-2, 2)
                return fh.read() != b"\xff\xd9"
        return False
    empty = [f for f in files if bad(f)]
    return [{"check": "frames complete", "result": "PASS" if not missing else "FAIL",
             "detail": f"{count - len(missing)}/{count}" + (f", first missing {missing[0]}" if missing else "")},
            {"check": "no corrupt frames", "result": "PASS" if not empty else "FAIL", "detail": f"{len(empty)} empty/truncated"}]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["video", "frames"])
    ap.add_argument("path")
    ap.add_argument("--duration", type=float)
    ap.add_argument("--srt")
    ap.add_argument("--count", type=int)
    a = ap.parse_args()
    res = check_video(a.path, a.duration, a.srt) if a.mode == "video" else check_frames(a.path, a.count)
    for r in res:
        print(f"  {r['result']:4}  {r['check']:<28} {r['detail']}")
    out = (a.path.rstrip("/") + ".qc.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    fails = [r for r in res if r["result"] == "FAIL"]
    print("QC", "FAIL" if fails else "PASS", f"({len(res) - len(fails)}/{len(res)})")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
