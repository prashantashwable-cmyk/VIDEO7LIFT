# -*- coding: utf-8 -*-
"""Join finished chapter MP4s into one reel (and, later, the 30-minute master).

    python3 aiec/edit/join.py ch00 ch01 ch02 ch03   -> aiec/build/reel/AIEC_CH00-CH03_MARATHI_1080x1920.mp4

Video and audio are stream-copied (every chapter is encoded with the same settings and is
already loudness-normalised); subtitles are merged from the chapter timelines with their
time offsets and muxed as a soft track; the joined file goes through the same QC gates.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "aiec", "tools"))
from subtitles import write_srt  # noqa: E402
from qc import check_video  # noqa: E402

BUILD = os.path.join(ROOT, "aiec", "build")


def chapter_file(sq):
    import importlib.util
    spec = importlib.util.spec_from_file_location(sq, os.path.join(HERE, sq + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return os.path.join(BUILD, sq, m.OUT_NAME + "_1080x1920.mp4")


def main():
    seqs = sys.argv[1:]
    out_dir = os.path.join(BUILD, "reel")
    os.makedirs(out_dir, exist_ok=True)
    name = f"AIEC_{seqs[0].upper()}-{seqs[-1].upper()}_MARATHI"
    files, lines, offset = [], [], 0.0
    for sq in seqs:
        f = chapter_file(sq)
        if not os.path.exists(f):
            raise SystemExit(f"{sq}: {f} missing — run post.py for it first")
        files.append(f)
        tl = json.load(open(os.path.join(BUILD, sq, "timeline.json"), encoding="utf-8"))
        for s in tl["shots"]:
            for l in s["lines"]:
                lines.append({**l, "start": l["start"] + offset, "end": l["end"] + offset})
        offset += tl["total"]
    lst = os.path.join(out_dir, name + ".txt")
    open(lst, "w").writelines(f"file '{f}'\n" for f in files)
    srt = os.path.join(out_dir, name + ".srt")
    write_srt(lines, srt)
    out = os.path.join(out_dir, name + "_1080x1920.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", srt,
                    "-map", "0:v", "-map", "0:a", "-map", "1:s", "-c:v", "copy", "-c:a", "copy", "-c:s", "mov_text",
                    "-metadata:s:s:0", "language=mar", "-metadata", f"title=AIEC Elevator OS — {seqs[0]}–{seqs[-1]} (Marathi)",
                    "-movflags", "+faststart", out], check=True)
    res = check_video(out, offset, srt)
    for r in res:
        print(f"  {r['result']:4}  {r['check']:<28} {r['detail']}")
    json.dump(res, open(out + ".qc.json", "w"), ensure_ascii=False, indent=1)
    fails = [r for r in res if r["result"] == "FAIL"]
    print("QC", "FAIL" if fails else "PASS", f"({len(res) - len(fails)}/{len(res)})", out, f"{offset:.3f}s")


if __name__ == "__main__":
    main()
