# एका लिफ्टची गोष्ट — whiteboard scenes (bb-video)

Scenes of the AIEC film made with the vendored `bb-video` skill (`.claude/skills/bb-video`,
BubbleBrainBB/BB-Video, MIT): hand-drawn whiteboard explainers, 9:16, Marathi voice, drawn in
code and rendered frame by frame in Chromium. No paid services.

| Scene | What happens | Length |
|---|---|---|
| `s07` AIEC कार्यालय — स्वाती | Many calls at once; the old notebooks and forgotten call-backs; one record per customer with the needs checklist; proposal rules (limit, approval, validity); Vinayak's "price is high" call; WhatsApp sent by hand; what selling really means | 2:02 |

## Make a scene

```bash
cp /opt/ext/fonts/*.ttf ~/.local/share/fonts/ && fc-cache -f      # once: Kalam (handwriting) + Mukta (captions), both cover Devanagari
export CHROME_PATH=$PWD/film_bb/tools/chrome.sh                   # Chromium with --no-sandbox (we run as root)
node .claude/skills/bb-video/explainer/scripts/new.mjs film_bb/s07 --update-lib   # copy the runtime into the project (lib/ is not committed)
python3 film_bb/tools/bb_tts.py film_bb/s07                        # voice + word timing -> audio/, timeline.js
node .claude/skills/bb-video/explainer/scripts/render.mjs film_bb/s07 --check --aspect 9:16    # lint
node .claude/skills/bb-video/explainer/scripts/render.mjs film_bb/s07 --sheet --aspect 9:16    # one frame per line
node .claude/skills/bb-video/explainer/scripts/render.mjs film_bb/s07 --aspect 9:16            # -> out/video-9x16.mp4
```

Each project: `script.json` (narration lines; `"who"` picks a voice from the marathi-voice cast,
`"fx": "phone"` for calls), `characters.js` (cast specs), `index.html` (the drawing, every element
timed to a spoken word), `brief.md` (every on-screen word traced to the story), `storyboard.md`.

## Changes for Marathi and this machine

- `tools/bb_tts.py` runs bb-video's `tts.py` with this machine's CA bundle (edge-tts pins its own,
  which fails behind the proxy), the marathi-voice cast (`"who": "SWATI"`) and its lexicon
  (AIEC → "ए आय ई सी", WhatsApp → "व्हॉट्सॲप"; captions keep the written words). The Marathi
  voices return word timing, so drawings start on the spoken word.
- The whiteboard runtime is patched to write Indic text one akshara at a time; upstream wrote one
  code point at a time, which broke vowel signs and conjuncts into dotted circles.
- Handwriting font Kalam, caption font Mukta (`WB.board({ fonts })` in `index.html`).
