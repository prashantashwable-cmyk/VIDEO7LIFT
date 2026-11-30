# -*- coding: utf-8 -*-
"""Fill in-between frames with optical flow (OpenCV DIS), the free CPU stand-in for RIFE.

usage: python3 film3d/tools/flow_interp.py FRAMES_DIR [--step 2] [--test]
Frames rendered every `step` frames (f_0001, f_0003, ...) get the missing ones written next to them
(f_0002, ...), so the folder plays at full 24 fps.
--test  on a folder that already has every frame: interpolates the odd frames only and reports how close
        each in-between frame is to the real render (PSNR in dB; higher is better) without overwriting.

Method: dense flow both ways at half resolution, each frame warped halfway, blended with weights from
forward/backward flow consistency so occluded areas come from the frame that can see them. Frame pairs that
differ wholesale (a camera cut) are not blended: the nearer frame is repeated.
"""
import argparse
import re
from pathlib import Path

import cv2
import numpy as np


def flow(a, b, dis):
    ga = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY)
    gb = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)
    h, w = ga.shape
    sa, sb = cv2.resize(ga, (w // 2, h // 2)), cv2.resize(gb, (w // 2, h // 2))
    f = dis.calc(sa, sb, None)
    return cv2.resize(f, (w, h)) * 2.0


def warp(img, fl, t):
    h, w = fl.shape[:2]
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    mx = gx - fl[..., 0] * t
    my = gy - fl[..., 1] * t
    return cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def midframe(a, b, dis, t=0.5):
    fab = flow(a, b, dis)
    fba = flow(b, a, dis)
    # flows sampled at the middle frame's pixels (approximate: assume locally smooth motion)
    fab_m = warp(fab, fab, t)
    fba_m = warp(fba, fba, 1 - t)
    wa = warp(a, fab_m, t)
    wb = warp(b, fba_m, 1 - t)
    # consistency: where forward and backward disagree, trust the frame whose flow is coherent
    ca = np.linalg.norm(fab_m + warp(fba, fab_m, -(1 - t)), axis=2)
    cb = np.linalg.norm(fba_m + warp(fab, fba_m, -t), axis=2)
    ea, eb = np.exp(-ca / 2.0) * (1 - t) + 1e-4, np.exp(-cb / 2.0) * t + 1e-4
    wgt = (ea / (ea + eb))[..., None]
    return (wa * wgt + wb * (1 - wgt)).astype(np.uint8)


def psnr(x, y):
    mse = np.mean((x.astype(np.float32) - y.astype(np.float32)) ** 2)
    return 99.0 if mse == 0 else 10 * np.log10(255 ** 2 / mse)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("frames")
    ap.add_argument("--step", type=int, default=2)
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--out", default=None, help="with --test: write interpolated frames here for viewing")
    a = ap.parse_args()
    d = Path(a.frames)
    files = {int(re.search(r"(\d+)", p.stem).group(1)): p for p in d.glob("f_*.png")}
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    nums = sorted(files)
    keys = [n for n in nums if (n - nums[0]) % a.step == 0]
    scores = []
    for n0, n1 in zip(keys, keys[1:]):
        A, B = cv2.imread(str(files[n0])), cv2.imread(str(files[n1]))
        cut = psnr(cv2.resize(A, (180, 320)), cv2.resize(B, (180, 320))) < 15.0   # a camera cut: never blend shots
        for k in range(1, n1 - n0):
            t = k / (n1 - n0)
            M = (A if t < 0.5 else B) if cut else midframe(A, B, dis, t)
            n = n0 + k
            if a.test:
                if n in files:
                    scores.append((n, psnr(M, cv2.imread(str(files[n])))))
                if a.out:
                    Path(a.out).mkdir(parents=True, exist_ok=True)
                    cv2.imwrite(str(Path(a.out) / f"f_{n:04d}.png"), M)
            elif n not in files:
                cv2.imwrite(str(d / f"f_{n:04d}.png"), M)
    if a.test and scores:
        v = np.array([s for _, s in scores])
        worst = sorted(scores, key=lambda s: s[1])[:3]
        print(f"PSNR vs real frames: mean {v.mean():.1f} dB, min {v.min():.1f} dB over {len(v)} frames; worst {worst}")
    elif not a.test:
        print(f"filled {sum(1 for n0, n1 in zip(keys, keys[1:]) for _ in range(1, n1 - n0))} frames in {d}")


if __name__ == "__main__":
    main()
