# -*- coding: utf-8 -*-
"""Batch render queue for the 30-minute film (blueprint §8 "Shot automation script").

    python aiec/blender/render_queue.py --project D:/AIEC_MOVIE                 # render all pending
    python aiec/blender/render_queue.py --project D:/AIEC_MOVIE --chapter 01    # one chapter
    python aiec/blender/render_queue.py --project D:/AIEC_MOVIE --status        # table
    python aiec/blender/render_queue.py --project D:/AIEC_MOVIE --approve CH01_SH001

For each shot in the manifest that has a .blend in 07_CAMERA_SHOTS/:
  render frames -> 11_RENDER_TEMP/<SHOT>/  (resumable, logged; failed frames retried)
  frame QC      -> missing / corrupt frames
  encode        -> 12_RENDER_FINAL/<SHOT>.mov  (ProRes 422 HQ, edit-ready for Kdenlive)
  status        -> render_status.json  (Pending / Rendered / QC-Fail / Approved)
Approved shots are never re-rendered or overwritten.
"""
import argparse, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from qc import check_frames  # noqa: E402


def load(p, default):
    return json.load(open(p, encoding="utf8")) if os.path.exists(p) else default


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True, help="AIEC_MOVIE folder (see tools/setup_project.*)")
    ap.add_argument("--manifest", default=os.path.join(ROOT, "production", "generated", "manifest.json"))
    ap.add_argument("--blender", default=shutil.which("blender"), help="blender executable (else uses bpy)")
    ap.add_argument("--chapter")
    ap.add_argument("--percent", type=int, default=100)
    ap.add_argument("--retries", type=int, default=2, help="chunks in a row without progress before giving up")
    ap.add_argument("--chunk", type=int, default=40, help="frames per Blender process")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--approve", nargs="*")
    a = ap.parse_args()

    man = load(a.manifest, None)
    st_path = os.path.join(a.project, "render_status.json")
    status = load(st_path, {})
    save = lambda: json.dump(status, open(st_path, "w"), indent=1)

    if a.approve:
        for sid in a.approve:
            status.setdefault(sid, {})["status"] = "Approved"
        save()
        return
    if a.status:
        for s in man["shots"]:
            print(f"{s['shot_id']}  {s['duration']:6.1f}s  {status.get(s['shot_id'], {}).get('status', 'Pending')}")
        return

    for s in man["shots"]:
        sid = s["shot_id"]
        if a.chapter and s["chapter"] != a.chapter:
            continue
        if status.get(sid, {}).get("status") == "Approved":
            continue
        blend = os.path.join(a.project, s["blend"])
        if not os.path.exists(blend):
            status.setdefault(sid, {})["status"] = "Pending (no .blend)"
            continue
        out = os.path.join(a.project, "11_RENDER_TEMP", sid)
        script = os.path.join(HERE, "render_shot.py")
        cmd = ([a.blender, "-b", blend, "--python", script, "--", "--shot", sid] if a.blender
               else [sys.executable, script, "--blend", blend, "--shot", sid])
        cmd += ["--out", out, "--percent", str(a.percent), "--chunk", str(a.chunk)]
        stalls, done_before = 0, -1
        while True:  # one process per chunk; stop when complete or no progress `retries` times
            subprocess.run(cmd)
            qc = check_frames(out, s["frames"]) if os.path.isdir(out) else [{"result": "FAIL", "detail": "0/"}]
            if all(r["result"] == "PASS" for r in qc):
                break
            done = len([f for f in os.listdir(out) if f.startswith("f_")]) if os.path.isdir(out) else 0
            stalls = stalls + 1 if done <= done_before else 0
            done_before = done
            print(f"[queue] {sid} {done}/{s['frames']} frames")
            if stalls > a.retries:
                break
        if not all(r["result"] == "PASS" for r in qc):
            status[sid] = {"status": "QC-Fail", "qc": qc}
            save()
            continue
        final = os.path.join(a.project, "12_RENDER_FINAL", sid + ".mov")
        os.makedirs(os.path.dirname(final), exist_ok=True)
        ext = sorted(f for f in os.listdir(out) if f.startswith("f_"))[0].rsplit(".", 1)[1]
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "24", "-i", os.path.join(out, f"f_%04d.{ext}"),
                        "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "prores_ks", "-profile:v", "3",
                        "-pix_fmt", "yuv422p10le", final], check=True)
        status[sid] = {"status": "Rendered", "clip": final, "qc": qc}
        save()
        print(f"[queue] {sid} rendered -> {final}  (review, then --approve {sid})")


if __name__ == "__main__":
    main()
