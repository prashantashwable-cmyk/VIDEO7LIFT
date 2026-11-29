#!/usr/bin/env python3
"""Generate Marathi voice-over for every VO line in script/shots.json.

Uses Microsoft Edge neural voices (mr-IN-ManoharNeural / mr-IN-AarohiNeural)
with per-character rate/pitch from script/characters.json, then post-processes
each line with ffmpeg (silence trim, character EQ, loudness) into 48 kHz WAV.

Outputs: assets/audio/vo/<shot>_<n>.wav and assets/audio/vo/durations.json
"""
import asyncio, hashlib, json, os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "assets/audio/vo/raw"
OUT = ROOT / "assets/audio/vo"
CA = "/root/.ccr/ca-bundle.crt"

# Edge TTS pins certifi's CA bundle; behind a TLS-inspecting proxy point it at
# the environment's bundle instead (verification stays on).
if os.path.exists(CA):
    import certifi
    certifi.where = lambda: CA
import edge_tts  # noqa: E402

FX = {
    # gentle warmth + small room for the narrator
    "narrator": "highpass=f=70,equalizer=f=180:t=q:w=1:g=2.5,equalizer=f=3200:t=q:w=1.2:g=1.5,"
                "aecho=0.8:0.5:28|47:0.10|0.07",
    "dry": "highpass=f=80,equalizer=f=2800:t=q:w=1.2:g=1",
    "warm": "highpass=f=60,equalizer=f=150:t=q:w=1:g=3,equalizer=f=3000:t=q:w=1:g=1,"
            "aecho=0.8:0.5:30|50:0.08|0.05",
    "old": "highpass=f=90,lowpass=f=7500,equalizer=f=1200:t=q:w=1:g=1.5",
    "phone": "highpass=f=320,lowpass=f=3300,equalizer=f=1400:t=q:w=0.8:g=5,"
             "acrusher=bits=12:mode=log:aa=1,volume=1.4",
}


def load():
    shots = json.load(open(ROOT / "script/shots.json"))["shots"]
    chars = json.load(open(ROOT / "script/characters.json"))["characters"]
    jobs = []
    for s in shots:
        for i, v in enumerate(s.get("vo", [])):
            spk, text = v[0], v[1]
            opt = v[2] if len(v) > 2 else {}
            voice = dict(chars[spk]["voice"])
            if "fx" in opt:
                voice["fx"] = opt["fx"]
            jobs.append({"id": f"{s['id']}_{i}", "spk": spk, "text": text,
                         "tts": opt.get("tts", text), "voice": voice})
    return jobs


async def synth(job, sem):
    v = job["voice"]
    key = hashlib.sha1(f"{job['tts']}|{v['v']}|{v['rate']}|{v['pitch']}".encode()).hexdigest()[:12]
    raw = RAW / f"{job['id']}_{key}.mp3"
    job["raw"] = raw
    if raw.exists() and raw.stat().st_size > 1000:
        return
    async with sem:
        for attempt in range(4):
            try:
                c = edge_tts.Communicate(job["tts"], v["v"], rate=v["rate"], pitch=v["pitch"],
                                         proxy=os.environ.get("HTTPS_PROXY"))
                await c.save(str(raw))
                if raw.stat().st_size > 1000:
                    return
            except Exception as e:  # network hiccup: back off and retry
                print("retry", job["id"], e, file=sys.stderr)
                await asyncio.sleep(2 * (attempt + 1))
        raise RuntimeError(f"TTS failed for {job['id']}")


def post(job):
    out = OUT / f"{job['id']}.wav"
    fx = FX[job["voice"].get("fx", "dry")]
    # trim leading/trailing silence, apply character EQ, normalise speech level
    af = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,"
          "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,"
          f"{fx},loudnorm=I=-19:TP=-2:LRA=9,aresample=48000")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(job["raw"]), "-af", af,
                    "-ac", "1", "-ar", "48000", str(out)], check=True)
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                       "-of", "csv=p=0", str(out)]).decode().strip())
    return job["id"], round(d, 3)


async def main():
    RAW.mkdir(parents=True, exist_ok=True)
    jobs = load()
    sem = asyncio.Semaphore(4)
    await asyncio.gather(*(synth(j, sem) for j in jobs))
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex:
        durs = dict(ex.map(post, jobs))
    json.dump(durs, open(OUT / "durations.json", "w"), indent=1, ensure_ascii=False)
    tot = sum(durs.values())
    print(f"{len(durs)} lines, speech total {tot:.1f}s ({tot/60:.2f} min)")


if __name__ == "__main__":
    asyncio.run(main())
