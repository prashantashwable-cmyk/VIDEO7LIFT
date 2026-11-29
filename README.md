# एका लिफ्टची गोष्ट — 9:16 Marathi cinematic film

A vertical (1080×1920) Marathi short film of the story **"एका लिफ्टची गोष्ट — दहा माणसं. एक स्वप्न. आणि विश्वासाची उंची."**, written for ALL INDIA ELEVATORS COMPANY / AIEC Elevator OS.

- **Full film:** ~10 min, covering all 23 scenes (Act 1–3 + epilogue) and all 10 characters.
- **Five episode cuts:** each under 3 min, for Instagram Reels, YouTube Shorts and WhatsApp.
- **Voice:** a narrator plus distinct character voices, with burned-in Marathi subtitles.
- **Music and sound:** an original score and sound design.

> कथा, पात्रे व इमारत काल्पनिक आहेत. These characters must not be presented as real customer testimonials.

## Outputs

| File | What |
|---|---|
| `output/ek_liftchi_goshta_full_9x16.mp4` | Full film, H.264/AAC, 30 fps, −14 LUFS |
| `output/parts/bhag_1..5_9x16.mp4` | Episode cuts (भाग १–५), each opening with a "भाग x/५" card |
| `script/screenplay_mr.md` | Readable Marathi screenplay with timings |

## How it's made

```
script/shots.json        90 shots: image key, camera move, grade, cards, VO lines, SFX, transitions
script/characters.json   character bible: fixed looks (for image prompts) + voice settings
script/images.json       70 still prompts (English, cast referenced by token)

pipeline/tts.py          Marathi VO — Microsoft Edge neural voices (mr-IN Manohar / Aarohi), per-character rate/pitch + EQ
pipeline/timeline.py     shot/line timing derived from real VO durations (shared by every stage)
pipeline/score.py        original score (Bhupali piano theme, tanpura, string pads, act cues) + synthesized SFX
pipeline/overlays.py     title/act/chapter/location cards, Marathi app-UI cards, safety card, end card (Pillow + raqm)
pipeline/render.py       camera motion over stills, per-act colour grade, rain, light leaks, grain, vignette, dissolves
pipeline/build.py        ASS subtitles, ducked mix + 2-pass loudnorm, final encode, episode cuts
pipeline/images.py       prompt expansion, still download/status
pipeline/ingest_stills.py  user images/collages -> trimmed, 4x-upscaled stills (collage.py, upscale.py)
pipeline/storyboard.py   one rendered frame per shot -> contact sheets for review
pipeline/make_film.sh    run everything
```

The stills (`assets/frames/<key>.jpg`) were made in ChatGPT image generation from `script/chatgpt_prompts.md`. They came back as 3 single images plus storyboard collages, and `pipeline/ingest_stills.py` turned them into film stills:
- it splits each collage into panels (`collage.py`)
- it trims gutter remnants and baked-in captions
- it upscales the small panels 4× with Real-ESRGAN general-x4v3 (`upscale.py`, a plain PyTorch port)

`script/stills_source.json` records which panel became which still. Panels that contained text, invented compliance or marketing claims, or off-brand app screens were not used.

Shots without their own still use the closest related image (`script/stills_plan.json` → `fallback`). Each still has a vertical framing anchor (`anchor`), and tilt shots use the full tall image. All Marathi text is drawn in post, so it is always correct.

## Rebuild

```bash
pip install -r requirements.txt          # Pillow must have libraqm (python3 -c "from PIL import features; print(features.check('raqm'))")
pipeline/fetch_assets.sh                 # fonts (already committed)
python3 pipeline/images.py status        # all 70 stills present?
pipeline/make_film.sh
```

## Customising

- **Licensed music:** drop an audio file into `assets/music/`. It replaces the generated score and is ducked under the voice automatically.
- **Logo:** put `assets/brand/logo.png` in place and add it to the `end` card in `pipeline/overlays.py`.
- **Text and dialogue:** edit `script/shots.json`, then run `make_film.sh`. Changed lines are re-voiced, and the timing updates automatically.
- **Single still:** replace `assets/frames/<key>.jpg` and re-run `render.py` + `build.py`.

## Notes and limits

- There are only two Marathi neural voices, so the character voices are tuned variants of them (rate, pitch, EQ, a phone filter for calls).
- Dialogue is voiced over the image, so there's no lip sync.
- The safety note in the epilogue follows the source story: if someone is trapped or there is danger, call the rescue number first, and 112 when needed. An app record does not replace a rescue service.
- Fonts: Tiro Devanagari Marathi and Mukta (SIL OFL 1.1).
