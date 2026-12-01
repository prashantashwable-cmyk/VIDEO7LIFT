---
name: marathi-voice
description: Marathi voice-over and character dialogue for videos. Casts many distinct Marathi voices from the two free Microsoft neural voices (or the local Indic Parler-TTS model), fixes pronunciation of English words and acronyms, adds phone / app / room effects, and writes per-line WAVs, a manifest with timings, a joined voiceover.wav and Marathi subtitles (SRT). Use for any Marathi narration, dialogue, dubbing, voice casting or audition, including the AIEC films in this repo.
---

# Marathi voice

One script, `scripts/marathi_voice.py`, run from the project root. It needs Python 3.10+,
ffmpeg, and `pip install edge-tts`. In a cloud session behind a TLS proxy, export
`SSL_CERT_FILE` to the proxy CA bundle first (here: `/root/.ccr/ca-bundle.crt`).

```bash
V=.claude/skills/marathi-voice
python3 $V/scripts/marathi_voice.py voices                                 # what voices exist
python3 $V/scripts/marathi_voice.py check  LINES --cast CAST --show        # offline: spoken text, risks
python3 $V/scripts/marathi_voice.py audition --cast CAST -o build/audition # hear every cast voice
python3 $V/scripts/marathi_voice.py batch  LINES --cast CAST -o build/vo   # render everything
python3 $V/scripts/marathi_voice.py say "मजकूर" --who SWATI --cast CAST -o one.wav
```

## Work loop

1. **Write the lines.** A text file of `WHO: text` lines (`#` comments), or JSON when a line
   needs more: `{"lines": [{"id": "s15_01", "who": "SHEKHAR", "text": "…", "fx": "phone", "gap": 0.6}]}`.
   Keep one spoken thought per line, under about 200 characters, so subtitles stay readable.
   Use stable ids (`s<scene>_<n>`) so a changed line re-renders alone.
2. **Cast.** A JSON object `WHO -> settings`. Start from `assets/cast-aiec.json` (16 roles of
   the AIEC film). Fields: `voice`, `rate` (`+8%`), `pitch` (`-12Hz`), `volume` (`+0%`), `fx`,
   `name` (shown in audition subtitles), `sample` (audition sentence). Any field can be
   overridden per line.
3. **`check`** before spending network calls. It fails (exit 1) on unknown speakers, bad
   rate/pitch formats and over-long lines, and lists Latin-script words still left after the
   lexicon: each is a pronunciation risk. Add them to a lexicon (step 6) and check again.
4. **`audition`** when the cast changes: one sample per role joined into `audition.wav`,
   with `audition.srt` naming who speaks when. You cannot hear the result, so hand the reel
   to the person (a native Marathi speaker) and adjust rate/pitch from their notes.
5. **`batch`** writes into the output folder:
   - `lines/<id>.wav`: 48 kHz mono 16-bit, ends trimmed, inner pauses capped at
     `--max-pause` (0.7 s), loudness -19 LUFS
   - `manifest.json`: per line `who`, `text`, `spoken`, `file`, `duration`, `start`, `end`
     on the joined timeline
   - `voiceover.wav`: every line in order with `gap` seconds after each (`--gap`, default 0.35;
     `--lead` before the first)
   - `voiceover.srt`: Marathi subtitles from the original text
   Results are cached by voice + text, so re-runs only synthesize what changed;
   `--only id1,id2` re-renders chosen lines; `--dry-run` shows what would be spoken.
6. **Pronunciation.** `assets/lexicon.json` maps English words and acronyms to Devanagari
   respellings for the voice only (subtitles keep the original): AIEC → ए आय ई सी,
   WhatsApp → व्हॉट्सॲप, QR, GPS, GST, OTP… Add project words in another file with
   `--lexicon my-words.json` (same `{"entries": {...}}` shape). A Marathi word read wrongly
   can be respelled the same way. Dashes become a short pause; quotes are dropped.

## Casting many roles from two voices

Edge has one male (`mr-IN-ManoharNeural`) and one female (`mr-IN-AarohiNeural`) Marathi
voice. Separate roles on the same voice by at least 6 Hz of pitch or 6 % of rate, and give
each a trait: older = slower and lower (-10 to -16 %, -14 to -22 Hz), young or hurried =
faster and higher (+8 to +14 %, +6 to +12 Hz), a child = female voice +25 to +30 Hz. Past
about ±25 Hz the voice starts to sound processed. Put the two or three roles that share
scenes furthest apart. For main roles in emotional scenes, human voice artists or Parler
voices are better; this is the honest limit of two base voices.

Effects (`fx`): `phone` (narrow telephone band, for calls), `app` (phone speaker with a short
echo, for the app's own voice), `room` (small-room echo), `radio`. Set them per line for
calls rather than as a separate cast entry.

## Using the output

- **This repo's film pipeline** (`film/`): place each `lines/<id>.wav` at its scene time;
  the manifest durations tell you how long each shot must hold.
- **HyperFrames**: copy WAVs into the project's `assets/` and add audio clips at the
  manifest `start` times (`/hyperframes`, `references/sound.md`); captions from the SRT
  (`/captions-overlay`).
- **ffmpeg-skill**: burn `voiceover.srt` with its `caption.py`, mix and set final loudness
  with its `loudness.py` (platform targets).

## Indic Parler-TTS (optional, local)

Six Marathi speakers (Sanjay and Sunita recommended; also Nikhil, Radha, Varun, Isha) and
emotion control (Narration, Conversation, Happy, Sad, Anger, Fear, Surprise, Command…). Cast
entry: `{"engine": "parler", "speaker": "Sanjay", "emotion": "Narration"}` or a full
`description` such as `"Sunita speaks warmly at a moderate pace with very clear audio."`.
Setup: `pip install torch soundfile transformers git+https://github.com/huggingface/parler-tts.git`;
the model `ai4bharat/indic-parler-tts` is Apache-2.0 but gated: accept its terms on Hugging Face
and provide `HF_TOKEN`. A GPU is strongly advised. **This backend has not been run end to end
in this repo yet** (no token was available); test it on a few lines before relying on it.

## Licence notes

edge-tts is an unofficial client for Microsoft's online Read Aloud service: free and keyless,
but its terms for commercial release are unclear. For a public sales film, confirm usage
rights or switch final lines to Parler (Apache-2.0) or recorded voice artists.
