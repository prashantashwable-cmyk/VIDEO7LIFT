# Project skills for the AIEC film

Skills Claude Code loads in this repo for making the Marathi film "एका लिफ्टची गोष्ट"
(and the earlier "सातवा मजला"). Third-party skills are vendored unchanged from the commit
listed below, with their licence files kept next to them. Review a new upstream version
before replacing a copy here.

| Skill folder | What it is for | Source (commit) | Licence |
|---|---|---|---|
| `marathi-voice` | Marathi voice-over and dialogue: 16-role cast from two free voices (optional Indic Parler-TTS), phone/app effects, pronunciation lexicon, WAV + manifest + SRT | written for this repo | repo's own |
| `hyperframes` | HTML → video compositions, render contract, film/story guidance | heygen-com/hyperframes `8b44c9d` | Apache-2.0 |
| `hyperframes-cli` | HyperFrames CLI: init, check, snapshot, preview, render | heygen-com/hyperframes `8b44c9d` | Apache-2.0 |
| `hyperframes-registry` | Reusable HyperFrames blocks and components | heygen-com/hyperframes `8b44c9d` | Apache-2.0 |
| `media-use` | Music, SFX, images, voice, captions for HyperFrames (free local or HeyGen) | heygen-com/hyperframes `8b44c9d` | Apache-2.0 |
| `figma` | Bring Figma frames, tokens and logos into a HyperFrames video | heygen-com/hyperframes `8b44c9d` | Apache-2.0 |
| `captions-overlay` | Caption doctrine: captions as an overlay, drop / rail / embed | heygen-com/hyperframes `8b44c9d` | Apache-2.0 |
| `novel-outline` | Story → adaptation outline / episodes | eternityspring/shuohao-skills `8af10e0` | Apache-2.0 |
| `novel-characters` | Character table, portraits, look and voice prompts | eternityspring/shuohao-skills `8af10e0` | Apache-2.0 |
| `character-refs` | Consistent character reference sheets (OpenAI Images, ComfyUI or custom command) | eternityspring/shuohao-skills `8af10e0` | Apache-2.0 |
| `novel-art` | Scene and prop design sheets | eternityspring/shuohao-skills `8af10e0` | Apache-2.0 |
| `novel-script` | Screenplay from the outline | eternityspring/shuohao-skills `8af10e0` | Apache-2.0 |
| `novel-staging` | Blocking and staging per scene | eternityspring/shuohao-skills `8af10e0` | Apache-2.0 |
| `novel-storyboard` | Shot-by-shot storyboard and image/video prompts | eternityspring/shuohao-skills `8af10e0` | Apache-2.0 |
| `cinematic-director` | Director's book: beat sheet, shot list, lighting, continuity, QC | wuwangzhang1216/DirectorSKILL `c65ae0d` | MIT |
| `ffmpeg-skill` | Local FFmpeg tools: cut, join, captions, loudness, 9:16 reframe, exports | kajisho5/ffmpeg-skill `d9da1d1` (docs/demos left out) | MIT |
| `stock-images` | Free reference photos from Pexels, Unsplash, Pixabay | jeanpfs/stock-images `9d7b179` | MIT |
| `blender-core` + 27 `blender-*` skills (modelling, materials, rigging, facial shape keys, animation, clothing, hair, environments, time of day, weather, simulation, rendering, video editing, QA, workflow recipes) | Full 3D pipeline in Blender 5.2+, headless or live; 78/79 of its tests pass here (the failing one needs Blender's UI) | EL4CTEO/blender-skills `ab601e2` | MIT |
| `blender-film`, `blender-car-film`, `blender-forest` | Complete cinematic-shot workflows: storyboard, set building, camera, night/snow, render speed-ups, overnight render queues | mromidev/claude-blender-skills `567116b` | MIT |
| `bb-video` | Code-drawn narrated explainers and promos in 40+ styles (whiteboard with characters, chat, isometric, manga, pixel…); Chrome renders every frame, edge-tts voice, ffmpeg | BubbleBrainBB/BB-Video `da7617b` (`skills/bb-video`; one local patch, see Notes) | MIT |

Already available without vendoring: `canvas-design`, `algorithmic-art`, `theme-factory`,
`frontend-design`, `pptx`, `skill-creator` from anthropics/skills (the `anthropic-skills`
plugin).

## Notes

- **Telemetry.** HyperFrames skills send an opt-out usage note to HeyGen. This repo turns it
  off in `.claude/settings.json` (`HYPERFRAMES_NO_TELEMETRY=1`, `DO_NOT_TRACK=1`). Remove
  those lines to opt back in. The ffmpeg skill sends nothing (see `ffmpeg-skill/PRIVACY.md`).
- **HyperFrames CLI.** Run it as `node .claude/skills/hyperframes/scripts/plugin-cli.mjs <command>`
  from the project folder. With no plugin manifest it fetches the newest published CLI from npm.
- **Paid or account-bound parts.** HeyGen voices, avatars and music in `media-use` need a
  HeyGen account; `character-refs` with OpenAI Images uses the paid OpenAI API. Everything
  else here runs locally for free.
- **shuohao skills are written in Chinese.** They work in any language; ask for the output
  in Marathi or English.
- **Stock image keys.** In a cloud session, add the Pexels / Unsplash / Pixabay keys as
  environment network secrets instead of pasting them into chat, as `stock-images` suggests.
- **Blender.** Install it with `film3d/tools/install_blender.sh` (official 5.3 build, checksum
  checked, plus Mesa so EEVEE renders without a GPU). The `blender-*` skills run it headless
  (`blender-core/scripts/run_in_blender.py`); a Blender MCP server is optional.
- **mromidev film skills.** Their sound step calls ElevenLabs (paid; use `media-use` or
  `film3d/tools/shot_audio.py` instead). Their optional live bridge (`tools/bridge.py`) runs
  Python sent to it, but only listens on 127.0.0.1. They assume a GPU for Cycles.
- **Not installed:** `howseen-ai/claude-motion-design` (hard-wired to its author's macOS
  folders and services); Remotion skills (company licence needed for teams over 3 people);
  ElevenLabs skills (free plan forbids commercial use); `arjun988/blender-skills` (needs
  Blender's UI with the MCP add-on connected); `achimala/dream-loop` (needs the paid fal.ai API).
- **bb-video local patch.** `explainer/runtime/whiteboard.js` writes Indic text (Devanagari and
  the other Indian scripts) one akshara at a time instead of one code point at a time, so vowel
  signs, viramas and conjuncts shape correctly (upstream showed them as dotted circles). Keep this
  patch when updating from upstream. Running it here: `film_bb/tools/chrome.sh` (Chromium with
  `--no-sandbox`) as `CHROME_PATH`, and `film_bb/tools/bb_tts.py` instead of its `tts.py`
  (proxy CA, marathi-voice cast and lexicon). See `film_bb/README.md`.
