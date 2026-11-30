# एका लिफ्टची गोष्ट — 3D, 9:16

A 3D version of the AIEC story, built and rendered with Blender from Python, one shot at a time.
Everything is procedural (no downloaded models), so any shot can be rebuilt from its script.

## Shot 01 — सह्याद्री निवास, सकाळ

Old man and grandson at the entrance of the new building looking at the stairs; the camera cranes
up the facade to Vinayak on the top-floor balcony. 8 s, 1080x1920.

```bash
sudo bash film3d/tools/install_blender.sh                       # Blender 5.3 + software GL
S=.claude/skills
blender -b --factory-startup -P film3d/scenes/s01_building.py -- --save film3d/build/s01.blend
blender -b film3d/build/s01.blend --factory-startup -P $S/blender-time-of-day/scripts/scene_mood.py -- \
    --time morning --heading 235 --fog-visibility 2500 --save film3d/build/s01_lit.blend
blender -b film3d/build/s01_lit.blend --factory-startup -P film3d/tools/cpu_render_settings.py \
    -o film3d/build/frames_s01/f_#### -F PNG -s 1 -e 192 -a -- 8 720 1280
SSL_CERT_FILE=/root/.ccr/ca-bundle.crt python3 $S/marathi-voice/scripts/marathi_voice.py batch \
    film3d/scenes/s01_lines.json --cast $S/marathi-voice/assets/cast-aiec.json -o film3d/build/voice_s01
python3 film3d/tools/shot_audio.py film3d/scenes/s01_lines.json film3d/build/voice_s01 8.0 film3d/build/s01_audio.wav
node film3d/tools/text_cards.js film3d/scenes/s01_cards.json film3d/build/cards_s01
python3 film3d/tools/assemble_shot.py film3d/scenes/s01_shot.json      # -> film3d/build/s01_building.mp4
```

## Files

| Path | What |
|---|---|
| `scenes/s01_building.py` | Builds the set, the three characters, their animation and the crane camera |
| `scenes/s01_lines.json` | The shot's Marathi line and when it starts |
| `scenes/s01_cards.json`, `s01_shot.json` | Text overlays and the assembly spec |
| `tools/cpu_render_settings.py` | Cycles settings for CPU-only renders (16 samples + OpenImageDenoise, persistent data) |
| `tools/shot_audio.py` | Morning ambience (traffic, birds), a soft tanpura drone, voice placement, -16 LUFS |
| `tools/text_cards.js` | Marathi subtitles and location cards as transparent PNGs (Blender and libass here can't shape Devanagari conjuncts) |
| `tools/assemble_shot.py` | Frame interpolation (12 → 24 fps), upscale to 1080x1920, grade, grain, overlays, audio |
| `assets/make_sign.js` | The "सह्याद्री निवास" name board texture |

Lighting comes from the `blender-time-of-day` skill (measured sky + sun, haze); the other
`blender-*` skills in `.claude/skills/` cover characters, rigging, faces, weather and rendering.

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
