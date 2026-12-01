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
node scripts/autopilot.mjs preview  /abs/path/film_stick/s06/project/project.json --seconds 60 --replace   # whole scene
ffmpeg -i .../output/preview.mp4 -vf scale=1080:1920:flags=lanczos -c:v libx264 -crf 18 -c:a copy .../output/s06-1080x1920.mp4
```

The full scene was rendered with `preview --seconds 60`, which runs the same renderer and settings
(720x1280, 30 fps) as `render`. The skill's `render` command additionally needs
`approve --visual-review REVIEW.json` signed by a reviewer other than the author; no such review
was faked, so the skill's own report says `delivery_ready: false`. The 1080x1920 copy matches the
other scenes' size.

```bash
```

- Artwork is drawn by code (`tools/b2ink.py`): wobbly fine ink, muted colour, posed stickmen with
  two-bone reach for hands and feet.
- Headings use Kalam (handwritten Devanagari, SIL OFL). Captions use the skill's bundled Noto Sans,
  which covers Devanagari, at the B2 portrait size.
- Captions are split into short phrases and snapped to the quietest moments in each voice line.
- Music (tanpura + a slow Bhupali line) and street/home ambience are synthesised locally, so there's
  no licence question.

## Scene 08 — Kavita, accounts (60 s)

Same workflow as scene 06 (`film_stick/s08/`: `lines.json`, `make_art.py`, `build_project.py`; the builder
reuses scene 06's caption, layer and region helpers). Seven shots: the three kinds of "I paid", the one
question (did it land in the account?), matching the token message against the bank row, the
confirmation stamp with recorder and approver kept apart, the locked next stage, the angry call and the
money showing up, and Kavita's closing words.

- `tools/b2ink.py` gained character extras so the cast is told apart at a glance: `braid`, `glasses`,
  `kurta[_colour]`, `cap`, `moustache`, `tie`, and an `angry` mood. Note that a positive `torso`
  angle leans toward −x.
- `preview` renders at most 60 s, so the pauses between lines were tightened to keep the scene
  (and Kavita's last line, ending at 59.4 s) inside one render.

## Scene 09 — Nilesh, quality inspector (56 s)

`film_stick/s09/` (helpers reused from scenes 06 and 08). Eight shots: Nilesh arrives at the bare shaft;
what he is really thinking about (the people who will ride it, the cost of one wrong measurement); the
four measurements drawn on a shaft section (width, depth, pit, headroom); approve or send back with the
reason; the earthing fault and "stop the work"; Sagar upset, Nilesh showing the photo and explaining;
the repair photo and the checklist row turning from no to yes; his closing words. New kit extras:
`helmet_white` / `helmet_orange` and `vest` (hi-vis). Music: tanpura and a slow line on Bhairav, a
morning raga.

## Scene 10 — Shekhar, supplier (56 s)

`film_stick/s10/`. Eight shots: dawn in the warehouse (check, stamp, count); one wrong number or
missing part leaves people waiting; the order on his phone (how many, by when), accept and a dispatch
date; the packing list (machine, controller and governor serial numbers, challan, seal, photo); Sagar
finds a part missing at the site; Shekhar checks his record, owns the mistake and resends the part; the
old argument crossed out and one shared record; his closing words. New kit extra: `beard`. Music:
tanpura and a slow line on Lalit-like dawn notes.

## Scene 11 — Vijay Kadam, licensed partner company (54 s)

`film_stick/s11/`. Six shots: the licensed company and its experienced team; the small company's two
questions (where is the next job, where is the bill stuck); the job opportunity on his phone (area,
floors, start, payment shown; customer name, address and phone locked until the job is his); picking
the team (Sagar as lead, two helpers, papers checked); the weekly account checked entry by entry and
the payment path AIEC → company → technicians; Vijay's words to Sagar. Music: tanpura and a slow line on
Bilawal.

## Scene 12 — Sagar, technician (54 s)

`film_stick/s12/` (site background, ambience and morning score shared with scene 09). Eight shots: the
morning whistle; today's step on his phone and attendance on arrival; the safety check (helmet,
harness, barricades, scaffold) and photo; the door check shown to a second technician, which Sagar
finds a chore; the second look finds a small mistake; Sagar's realisation that a second look is a
second chance at safety, not distrust; stopping work for a reason (rain, a short delivery) with no
blame; his closing words.

## Scene 13 — Rohit, administrator (49 s)

`film_stick/s13/` (office background, ambience and score shared with scene 08). Five shots: four phones
ring at once (customer, supplier, technician, accounts); one list with the most serious item on top
and, for it, how long, with whom and the next reminder; a supplier delay handled by telling Vijay,
getting a new date from Shekhar and giving Vinayak the reason; "paused, with reason" is never shown as
"late"; his closing words.

## Scene 14 — Arun Deshmukh, headquarters (45 s)

`film_stick/s14/`. Six shots: evening at headquarters with the city lights coming on; every question
used to land on his phone; now he sees the whole picture (running jobs, money received, where work is
stuck); Rohit runs the day while Arun sets the rules (discount limit, second approval); a photo from
Vinayak's building where an old lady with her vegetable bag goes up in the lift; his closing words.
Music: a slower evening line over a lower tanpura.
