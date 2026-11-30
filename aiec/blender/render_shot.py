# -*- coding: utf-8 -*-
"""Render one shot of the AIEC film from its .blend — resumable, logged.

Inside Blender (blueprint §8):
    blender -b CH01_SH001.blend --python aiec/blender/render_shot.py -- --shot CH01_SH001
With the bpy wheel (pip install bpy):
    python aiec/blender/render_shot.py --blend CH01_SH001.blend --shot CH01_SH001

Options
  --out DIR        frame folder (default: <blend dir>/../frames/<SHOT>)
  --frames 1,48    render only these frames (look-dev stills)
  --percent 50     resolution % for quick previews
  --samples N      override EEVEE/Cycles samples
  --force          re-render frames that already exist
  --chunk N        render at most N new frames, then exit (restart-per-chunk keeps
                   long renders safe from memory growth / crashes in one process)

Frames are written one by one as JPEG/PNG so a crash or power cut resumes where
it stopped. A JSON log (per-frame seconds, failures) lands next to the frames.
"""
import argparse, json, os, sys, time
import bpy


def frame_ok(path):
    """Exists, non-empty and (for JPEG) not truncated."""
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        return False
    if path.endswith(".jpg"):
        with open(path, "rb") as fh:
            fh.seek(-2, 2)
            return fh.read() == b"\xff\xd9"
    return True


def parse(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--blend")
    ap.add_argument("--shot", required=True)
    ap.add_argument("--out")
    ap.add_argument("--frames")
    ap.add_argument("--percent", type=int, default=100)
    ap.add_argument("--samples", type=int)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--chunk", type=int, default=0)
    return ap.parse_args(argv)


def main(argv):
    a = parse(argv)
    if a.blend:
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.blend))
    blend = bpy.data.filepath
    sc = bpy.context.scene
    if a.shot in bpy.data.scenes:  # multi-shot files: one scene per shot ID
        sc = bpy.data.scenes[a.shot]
    out = a.out or os.path.join(os.path.dirname(blend), "..", "frames", a.shot)
    out = os.path.abspath(out)
    os.makedirs(out, exist_ok=True)
    sc.render.resolution_percentage = a.percent
    if a.samples:
        if sc.render.engine == "CYCLES":
            sc.cycles.samples = a.samples
        else:
            sc.eevee.taa_render_samples = a.samples
    ext = {"JPEG": "jpg", "PNG": "png", "OPEN_EXR": "exr"}.get(sc.render.image_settings.file_format, "png")
    frames = [int(x) for x in a.frames.split(",")] if a.frames else list(range(sc.frame_start, sc.frame_end + 1))
    log = {"shot": a.shot, "blend": blend, "engine": sc.render.engine,
           "resolution": [sc.render.resolution_x * a.percent // 100, sc.render.resolution_y * a.percent // 100],
           "fps": sc.render.fps, "frames": {}, "failed": []}
    t_all = time.time()
    for f in frames:
        path = os.path.join(out, f"f_{f:04d}.{ext}")
        if frame_ok(path) and not a.force:
            continue
        if a.chunk and len(log["frames"]) >= a.chunk:
            log["more"] = True
            break
        sc.frame_set(f)
        sc.render.filepath = path
        t = time.time()
        try:
            bpy.ops.render.render(write_still=True, scene=sc.name)
            log["frames"][f] = round(time.time() - t, 2)
        except Exception as e:  # keep going; the queue will retry failed frames
            log["failed"].append({"frame": f, "error": str(e)})
        if len(log["frames"]) % 24 == 1:
            print(f"[{a.shot}] frame {f}/{frames[-1]}  {log['frames'].get(f, '-')}s", flush=True)
    log["seconds"] = round(time.time() - t_all, 1)
    with open(os.path.join(out, f"render_log_{int(t_all)}.json"), "w") as fh:
        json.dump(log, fh, indent=1)
    print(f"[{a.shot}] done {len(log['frames'])} frames in {log['seconds']}s, failed {len(log['failed'])}")
    return 1 if log["failed"] else 0


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    sys.exit(main(args))
