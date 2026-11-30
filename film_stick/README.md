# Stickman scenes (stickman-video-director, B2 colourful hand-drawn, 9:16)

A trial of [kaomei/stickman-video-director](https://github.com/kaomei/stickman-video-director) (MIT) for
scene 06, Nikhil's day. The skill (about 930 MB with its references) is installed at user level, not
vendored:

```bash
git clone --depth 1 https://github.com/kaomei/stickman-video-director /tmp/svd
cp -r /tmp/svd/skills/directing-stickman-videos ~/.claude/skills/
(cd ~/.claude/skills/directing-stickman-videos && npm ci && node scripts/autopilot.mjs doctor)
```

Scene 06 is made like this:

```bash
S=.claude/skills; V=film_stick/s06
python3 $S/marathi-voice/scripts/marathi_voice.py batch $V/lines.json \
    --cast $S/marathi-voice/assets/cast-aiec.json -o $V/voice --lead 0.2     # Marathi narration + dialogue
python3 $V/make_art.py                                                        # hand-drawn layers (tools/b2ink.py)
python3 $V/build_project.py                                                   # captions, sound, project.json
cd ~/.claude/skills/directing-stickman-videos
node scripts/autopilot.mjs validate /abs/path/film_stick/s06/project/project.json
node scripts/autopilot.mjs preview  /abs/path/film_stick/s06/project/project.json --seconds 25 --replace
# after the preview is approved: approve --visual-review REVIEW.json, then render
```

- Artwork is drawn by code (`tools/b2ink.py`): wobbly fine ink, muted colour, posed stickmen with
  two-bone reach for hands and feet.
- Headings use Kalam (handwritten Devanagari, SIL OFL). Captions use the skill's bundled Noto Sans,
  which covers Devanagari, at the B2 portrait size.
- Captions are split into short phrases and snapped to the quietest moments in each voice line.
- Music (tanpura + a slow Bhupali line) and street/home ambience are synthesised locally, so there's
  no licence question.
