#!/usr/bin/env python3
"""Assemble the film: Marathi subtitles (ASS), audio mix (VO + ducked score +
SFX, loudness-normalised), final encode, and the 5 episode cuts.

Usage: build.py [--subs] [--mix] [--full] [--parts]   (no flags = everything)
"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy import signal

sys.path.insert(0, str(Path(__file__).parent))
import timeline  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
B = ROOT / "build"
SR = 48000
FULL = ROOT / "output/ek_liftchi_goshta_full_9x16.mp4"


def run(cmd):
    subprocess.run(cmd, check=True)


# ---------------------------------------------------------------- subtitles
def ass_time(t):
    t = max(0, t)
    h, m = int(t // 3600), int(t % 3600 // 60)
    s = t - h * 3600 - m * 60
    return f"{h}:{m:02d}:{s:05.2f}"


def chunks(text, maxlen=64):
    """Split a line into subtitle-sized pieces at clause boundaries."""
    parts = re.split(r"(?<=[.?!;।])\s+|(?<=—)\s+|\s+(?=—)", text.strip())
    out, cur = [], ""
    for p in parts:
        p = p.strip()
        if not p:
            continue
        if len(p) > maxlen:  # very long clause: split at commas, then words
            sub = re.split(r"(?<=,)\s+", p)
        else:
            sub = [p]
        for q in sub:
            if len(q) > maxlen:
                words, buf = q.split(), ""
                for w in words:
                    if len(buf) + len(w) + 1 > maxlen and buf:
                        out.append(buf); buf = w
                    else:
                        buf = (buf + " " + w).strip()
                q = buf
                if cur:
                    out.append(cur); cur = ""
            if cur and len(cur) + len(q) + 1 > maxlen:
                out.append(cur); cur = q
            else:
                cur = (cur + " " + q).strip()
    if cur:
        out.append(cur)
    return out


def write_subs(tl, path, offset=0.0, t0=None, t1=None):
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Mukta SemiBold,56,&H00EEF4F8,&H000000FF,&H64080A10,&H8C000000,0,0,0,0,100,100,0,0,1,3.2,1.6,2,110,150,500,1
Style: Truth,Tiro Devanagari Marathi,60,&H00D2EEFB,&H000000FF,&H64080A10,&H8C000000,0,0,0,0,100,100,0,0,1,3.2,1.8,2,100,140,500,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for ln in tl["lines"]:
        if ln["nosub"]:
            continue
        a, b = ln["start"], ln["end"]
        if t0 is not None and (b <= t0 or a >= t1):
            continue
        pieces = chunks(ln["text"])
        tot = sum(len(p) for p in pieces)
        cur = a
        for k, p in enumerate(pieces):
            d = (b - a) * len(p) / tot
            s0, s1 = cur, cur + d + (0.25 if k == len(pieces) - 1 else 0.02)
            cur += d
            style = "Truth" if ln["truth"] else "Default"
            txt = p
            if ln["truth"]:
                txt = "“" + p + "”" if len(pieces) == 1 else ("“" + p if k == 0 else p + ("”" if k == len(pieces) - 1 else ""))
            tag = ""
            if ln["spk"] != "N":
                tag = "{\\fnMukta Bold\\fs36\\c&H5AB6E8&\\bord2\\shad1}" + ln["name"] + "{\\r}\\N"
            ev.append(f"Dialogue: 0,{ass_time(s0 + offset)},{ass_time(s1 + offset)},{style},,0,0,0,,{tag}{txt}")
    # never let two subtitle events overlap (libass would stack them)
    def secs(x):
        h, m, s_ = x.split(":"); return int(h) * 3600 + int(m) * 60 + float(s_)
    rows = sorted((secs(e.split(",")[1]), e) for e in ev)
    fixed = []
    for k, (st, e) in enumerate(rows):
        f = e.split(",", 3)
        en = secs(f[2])
        if k + 1 < len(rows):
            en = min(en, rows[k + 1][0] - 0.04)
        f[2] = ass_time(en)
        fixed.append(",".join(f))
    ev = fixed
    Path(path).write_text(head + "\n".join(ev) + "\n", encoding="utf-8")
    return len(ev)


# ---------------------------------------------------------------- audio
def read(path):
    sr, x = wavfile.read(str(path))
    if x.dtype == np.int16:
        x = x.astype(np.float32) / 32768.0
    elif x.dtype == np.int32:
        x = x.astype(np.float32) / 2147483648.0
    else:
        x = x.astype(np.float32)
    if sr != SR:
        x = signal.resample_poly(x, SR, sr, axis=0)
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    return x


def mix(tl):
    n = int((tl["total"] + 1.0) * SR)
    vo = np.zeros((n, 2), np.float32)
    act = np.zeros(n, np.float32)
    for ln in tl["lines"]:
        x = read(ln["wav"])
        i = int(ln["start"] * SR)
        m = min(len(x), n - i)
        vo[i:i + m] += x[:m]
        act[i:i + m] = 1
    # smooth ducking envelope (fast attack, slow release)
    win = int(0.12 * SR)
    act = np.convolve(act, np.ones(win) / win, mode="same")
    env = np.zeros_like(act)
    a_att, a_rel = np.exp(-1 / (0.06 * SR)), np.exp(-1 / (0.55 * SR))
    e = 0.0
    step = 64
    for i in range(0, n, step):
        tgt = act[i]
        coef = a_att if tgt > e else a_rel
        e = tgt + (e - tgt) * coef ** step
        env[i:i + step] = e
    custom = sorted((ROOT / "assets/music").glob("*.*")) if (ROOT / "assets/music").exists() else []
    if custom:
        mp = B / "audio/custom_music.wav"
        run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", str(custom[0]), "-t", str(tl["total"] + 1),
             "-ar", str(SR), "-ac", "2", "-c:a", "pcm_f32le", str(mp)])
        music = read(mp)
        music *= 0.25 / max(1e-6, np.sqrt((music ** 2).mean()) * 4)
    else:
        music = read(B / "audio/music.wav")
    sfx = read(B / "audio/sfx.wav")
    music, sfx = [np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n] for x in (music, sfx)]
    g_music = (10 ** (-6.5 / 20)) * (1 - 0.66 * env)[:, None]
    g_sfx = (10 ** (-2 / 20)) * (1 - 0.35 * env)[:, None]
    out = vo * 1.0 + music * g_music + sfx * g_sfx
    # fade tail
    k = int(1.5 * SR)
    out[-k:] *= np.linspace(1, 0, k)[:, None]
    pre = B / "audio/mix_pre.wav"
    wavfile.write(str(pre), SR, out.astype(np.float32))
    # two-pass loudness normalisation to -14 LUFS / -1.5 dBTP
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(pre), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    js = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(pre), "-af", af + ",aresample=48000", "-c:a", "pcm_s24le",
         str(B / "audio/mix.wav")])
    print("mix.wav written; pre-norm loudness", js["input_i"], "LUFS")


def sting():
    import score
    x = np.zeros((int(3.0 * SR), 2))
    score.add(x, score.pad([score.hz(n) for n in score.CH["D"]], 2.2, amp=0.16, attack=0.4, release=0.8), 0.0)
    score.add(x, score.bell(score.hz("A5"), 2.8, 0.18), 0.25, pan=0.2)
    score.add(x, score.bell(score.hz("D5"), 2.8, 0.14), 0.05, pan=-0.2)
    x = score.apply_reverb(x, 0.3, 2.0)
    x *= 0.3 / np.abs(x).max()
    wavfile.write(str(B / "audio/sting.wav"), SR, x.astype(np.float32))


# ---------------------------------------------------------------- encode
def full():
    FULL.parent.mkdir(parents=True, exist_ok=True)
    fonts = ROOT / "assets/fonts"
    run(["ffmpeg", "-y", "-v", "error", "-stats", "-i", str(B / "video/picture.mp4"), "-i", str(B / "audio/mix.wav"),
         "-vf", f"ass={B / 'subs.ass'}:fontsdir={fonts}", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
         "-maxrate", "6000k", "-bufsize", "12000k",
         "-profile:v", "high", "-level", "4.2", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-movflags", "+faststart", "-shortest", str(FULL)])


def parts(tl, only=None, src=None):
    """Cut the episode files from the finished full film (subtitles already burned in)."""
    src = Path(src or FULL)
    out = ROOT / "output/parts"; out.mkdir(parents=True, exist_ok=True)
    ids = {s["id"]: s for s in tl["shots"]}
    sting()
    for p in tl["parts"]:
        if only and p["n"] not in only:
            continue
        a, b = ids[p["from"]]["start"], ids[p["to"]]["end"]
        d = b - a
        card = B / f"overlays/parts/part_{p['n']}.png"
        dst = out / f"bhag_{p['n']}_9x16.mp4"
        tmp = dst.with_suffix(".part.mp4")
        # seek the input to the episode start (no decoding of the earlier film)
        fc = ("[0:v]split=2[v0][v1];"
              "[v0]setpts=PTS-STARTPTS,fade=t=out:st={fo}:d=0.6[main];"
              "[0:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.25,afade=t=out:st={fo}:d=0.8[ma];"
              "[v1]trim=end=0.1,setpts=PTS-STARTPTS,boxblur=30:4,eq=brightness=-0.22,"
              "tpad=stop_mode=clone:stop_duration=3,trim=duration=2.8,format=rgba[bg];"
              "[1:v]format=rgba,fade=t=in:st=0:d=0.5:alpha=1,fade=t=out:st=2.2:d=0.6:alpha=1[cd];"
              "[bg][cd]overlay=0:0,fade=t=in:d=0.4,format=yuv420p[intro];"
              "[2:a]atrim=duration=2.8,asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo[ia];"
              "[intro][ia][main][ma]concat=n=2:v=1:a=1[v][aud]").format(fo=d - 0.8)
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", str(src),
             "-loop", "1", "-t", "2.8", "-i", str(card), "-i", str(B / "audio/sting.wav"),
             "-filter_complex", fc, "-map", "[v]", "-map", "[aud]",
             "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-maxrate", "4500k", "-bufsize", "9000k",
             "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-r", "30",
             "-f", "mp4", str(tmp)])
        tmp.replace(dst)  # only a complete file ever appears under its final name
        sz = dst.stat().st_size / 1e6
        print(f"part {p['n']}: {d + 2.8:.1f}s, {sz:.1f} MB")


def delivery():
    """Compact 720x1280 copy of the full film (fits chat upload limits and git)."""
    dst = ROOT / "output/ek_liftchi_goshta_full_9x16_720p.mp4"
    vf = "hqdn3d=1.5:1.5:4:4,scale=720:1280:flags=lanczos"
    common = ["-vf", vf, "-c:v", "libx264", "-preset", "slow", "-b:v", "1000k", "-maxrate", "1500k",
              "-bufsize", "3000k", "-passlogfile", str(B / "p720")]
    run(["ffmpeg", "-y", "-v", "error", "-i", str(FULL)] + common + ["-pass", "1", "-an", "-f", "mp4", "/dev/null"])
    tmp = dst.with_suffix(".part.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(FULL)] + common +
        ["-pass", "2", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", "-f", "mp4", str(tmp)])
    tmp.replace(dst)
    print(f"delivery copy: {dst.stat().st_size / 1e6:.1f} MB")


def main():
    flags = {f for f in sys.argv[1:] if f in ("--subs", "--mix", "--full", "--parts", "--delivery")} or {"--subs", "--mix", "--full", "--parts", "--delivery"}
    global FULL
    if "--out" in sys.argv:
        FULL = Path(sys.argv[sys.argv.index("--out") + 1]); flags.discard("--out"); flags.discard(str(FULL))
    tl = timeline.build()
    if "--subs" in flags:
        print("subtitle events:", write_subs(tl, B / "subs.ass"))
    if "--mix" in flags:
        mix(tl)
    if "--full" in flags:
        full()
    if "--parts" in flags:
        only = None
        if "--part" in sys.argv:
            only = {int(x) for x in sys.argv[sys.argv.index("--part") + 1].split(",")}
        src = sys.argv[sys.argv.index("--src") + 1] if "--src" in sys.argv else None
        parts(tl, only, src)
    if "--delivery" in flags:
        delivery()


if __name__ == "__main__":
    main()
