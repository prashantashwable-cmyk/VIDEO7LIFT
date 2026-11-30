# एका लिफ्टची गोष्ट — 3D, 9:16

A 3D version of the AIEC story, built and rendered with Blender from Python, one shot at a time.
Everything is procedural (no downloaded models), so any shot can be rebuilt from its script.

## Scenes

| Scene | What happens | Length | Light |
|---|---|---|---|
| `s01` सह्याद्री निवास, सकाळ | Old man and grandson at the stairs; crane up to Vinayak on the top balcony | 8 s | morning |
| `s02` विनायकचं कार्यालय | Vinayak's notebooks, his promise, the call: "talk to AIEC"; insert on the phone | 15 s | afternoon, back window |
| `s03` सह्याद्री निवास, दुपार | Act 1 title; Nikhil photographs the site, the app logs it with GPS and the duplicate check | 10.5 s | afternoon |
| `s04` AIEC कार्यालय | Swati opens Nikhil's record on her monitor and phones him; Vinayak's line about trust | 11 s | blue hour, office lights |

Each scene is one JSON file (lines, timings, light, sound, cards) plus one Blender script. One command
makes it end to end:

```bash
sudo bash film3d/tools/install_blender.sh                     # once: Blender 5.3 + software GL
node film3d/assets/ui/make_ui.js                              # once: phone/monitor/notebook textures
python3 film3d/tools/make_scene.py film3d/scenes/s02.json      # -> film3d/build/s02.mp4
python3 film3d/tools/make_scene.py film3d/scenes/s02.json --steps build,light --preview 1,150,330   # quick stills
```

Steps: build (scene script) → light (`blender-time-of-day` skill) → voice (`marathi-voice` skill) →
audio (ambience + sfx + voice) → cards (Marathi subtitles, location/title cards) → render (Cycles, CPU)
→ assemble (grade, grain, overlays, 1080x1920 H.264). `render_step: 2` renders every other frame and
repeats it ("on twos", the clay-animation look) for slow shots; fast camera moves use 1.

## Files

| Path | What |
|---|---|
| `lib/aiec3d.py` | Shared building blocks: materials, the building and street, characters (clay style, faces, elbows, seated pose, hair styles), phones and screens, rooms with grilled windows, office furniture, fan, lamps, cameras (keyed, over-the-shoulder, squared to a screen) |
| `scenes/sNN.json`, `scenes/sNN_*.py` | Scene definitions and their Blender scripts |
| `tools/make_scene.py` | Runs a scene end to end |
| `tools/cpu_render_settings.py` | Cycles settings for CPU-only renders |
| `tools/shot_audio.py` | Ambience (exterior, office with ceiling fan, dusk), tanpura drone, shutter/ding/tap sfx, voice placement, -16 LUFS |
| `tools/text_cards.js` | Marathi subtitles, location and title cards as transparent PNGs |
| `tools/assemble_shot.py` | Frames + audio + cards → final 9:16 MP4 |
| `assets/make_sign.js`, `assets/ui/make_ui.js` | Name board, app screens, monitor dashboard, notebook pages, calendar, AIEC logo |

## Render cost on this cloud machine (4 CPU cores, no GPU)

`tools/cpu_render_settings.py` (Cycles, 8 samples, trimmed bounces with the fast-GI
approximation, OpenImageDenoise) renders this set at 720x1280 in about 14-16 s per frame, down
from 37 s at 16 samples with full bounces, with no visible difference after denoising.
One second of film (24 frames) costs about 5-6 minutes of rendering on 4 CPU cores; a
mid-range GPU is roughly 10-20x faster. For quick drafts render every second frame (`-j 2`,
`"rendered_fps": 12` in the shot spec): `assemble_shot.py` repeats frames to fill in. Motion
interpolation (`"interpolate": "mci"`) was tried and tears on fast crane moves past railings
and windows, so finals render every frame.

The characters are stylised clay-animation figures (fused ellipsoids, modelled faces with eyes,
brows, ears, moustache and spectacles). Detailed sculpted and rigged characters, interiors and
hair will cost more.
