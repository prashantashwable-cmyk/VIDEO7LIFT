# सातवा मजला — Marathi cinematic short film

Generated end-to-end from the screenplay "सातवा मजला" (AIEC).

Pipeline:
1. `script.py` — shot list, Marathi dialogue, voices, SFX cues.
2. `build_voice.py` — Marathi neural TTS (edge-tts: Manohar / Aarohi) per character → `build/timeline.json`.
3. `render.html` + `capture.js` — procedural canvas cinematography (1920×1080, 24 fps, 2.39 letterbox, grain, Marathi subtitles) captured with Playwright.
4. `build_audio.py` — synthesized score, ambience, SFX, ducked mix.
5. ffmpeg mux with loudness normalization.

```
SSL_CERT_FILE=/root/.ccr/ca-bundle.crt python3 build_voice.py
node capture.js video 0 <frames> build/film.mp4
python3 build_audio.py
```
