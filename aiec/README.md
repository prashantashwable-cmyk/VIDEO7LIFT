# AIEC Elevator OS — 30-मिनिटांचा मराठी सिनेमॅटिक चित्रपट · Production Kit

Production Blueprint v1.0 (30 Nov 2026) प्रत्यक्ष कामात आणण्यासाठी लागणारे सर्व कोड आणि डेटा येथे आहे:
24 प्रकरणांची पटकथा → shot manifest → Blender दृश्ये → मराठी आवाज → render queue → QC → अंतिम MP4.

Everything is free/open-source: Blender 5.2+ (or the `bpy` wheel), FFmpeg, Python, Playwright/Chromium for
Marathi UI textures, edge-tts (scratch voices) or AI4Bharat IndicF5 (local voices).

## सध्याची स्थिती (Milestones)

| Milestone | काम | स्थिती |
|---|---|---|
| **M1** | पटकथा + पात्र-बायबल + shot manifest | ✅ 24 प्रकरणे, 50 shots, 43,200 frames = 30:00 ([SCREENPLAY_MARATHI.md](production/generated/SCREENPLAY_MARATHI.md)) |
| **M2** | 60-सेकंदांचा Proof of Quality (राजेश सर, रात्री 2:00) | 🟡 रेंडर पूर्ण, QC 12/12 PASS — **मंजुरीच्या प्रतीक्षेत** (खालील मर्यादा पाहा) |
| M3 | 3-मिनिटांचा pilot | ⏳ M2 मंजुरीनंतर |
| M4–M6 | सर्व shots, post, 30-min master | ⏳ GPU workstation वर |

### 60-second proof — काय सिद्ध होते, काय नाही

![Proof contact sheet](proof/release/AIEC_PROOF_60S_contact_sheet.jpg)

QC ([proof/release/AIEC_PROOF_60S_QC.json](proof/release/AIEC_PROOF_60S_QC.json)): 1080×1920 · 9:16 · 24.000 fps ·
H.264 yuv420p · 60.000 s · AAC 48 kHz, audio/video sync · −14.6 LUFS · काळे gap/dead air नाही · 8 subtitle cues
([SRT](proof/release/AIEC_PROOF_60S_MARATHI.srt)). 1,440 frames, सर्व frame-QC PASS. MP4 (~81 MB) git मध्ये नाही —
`python aiec/proof/post.py` ने `aiec/build/proof/` मध्ये पुन्हा तयार होतो.

सिद्ध होते (validated):
- 9:16 framing, 24 fps, सहा shots ची सिनेमॅटिक भाषा: aerial city push-in, low-key bedroom, phone insert,
  over-shoulder silhouette, lift-shaft pit POV, dashboard dolly-in.
- मराठी पुरुष + महिला आवाज, phone-band आवाज, मराठी subtitles, location card, end card.
- खरे Blender pipeline: प्रत्येक shot एक `.blend` (camera/light/animation baked) → `render_shot.py` → post → QC.
- लिफ्टचे तांत्रिक घटक: T-rails, brackets, counterweight, spring buffers, safety gear, toe guard, landing doors.

सिद्ध होत नाही (not yet — needs the workstation):
- **Photoreal पात्रे, चेहऱ्याचे सातत्य आणि lip-sync.** राजेश सर या proof मध्ये फक्त पाठमोऱ्या silhouette
  (procedural stand-in) स्वरूपात आहेत. खरा `CHAR_RAJESH` asset (MPFB2/MakeHuman — CC0 output, किंवा 3D artist)
  तयार झाल्यावरच हा gate तपासता येईल.
- **अंतिम रेंडर गुणवत्ता.** हा cloud container CPU-only आहे (GPU नाही), म्हणून proof 540×960 वर EEVEE
  8 samples ने रेंडर करून 1080×1920 ला upscale केला आहे. त्याच `.blend` फाईल्स GPU वर native 1080×1920,
  64+ samples ने रेंडर करा.
- **अंतिम आवाज.** edge-tts हा scratch/temp track आहे (इंटरनेट लागते). अंतिम चित्रपटासाठी IndicF5
  (licensed reference voices सह) किंवा व्यावसायिक मराठी voice artists वापरा.

## महत्त्वाचा निष्कर्ष: पटकथेत संवाद कमी आहे

Blueprint मधील सर्व संवाद/निवेदन ≈ **3.9 मिनिटे** आहे (30 पैकी, ~13%). प्रत्येक प्रकरणाची coverage
`SCREENPLAY_MARATHI.md` मध्ये आहे (उदा. प्रकरण 23: 120 s पैकी 7.5 s). 30 मिनिटे खिळवून ठेवण्यासाठी प्रत्येक
प्रकरणात अतिरिक्त निवेदन/संवाद लिहून मंजूर करावा लागेल — मूळ 42-page PDF मधून. हा PDF repo मध्ये नाही.

Flags in the manifest: `ILLUSTRATIVE` (on-screen numbers need an “उदाहरणार्थ” label — blueprint claim-safety
rule), `TECH_REVIEW` (lift hardware on screen to be checked by a qualified lift engineer), `PROPOSED` (roadmap
features, not shown as shipped).

## Layout

```
aiec/
  production/
    screenplay.py          24 chapters → shots, Marathi lines, flags   (edit THIS)
    characters.py          character bible: CHAR_IDs, looks, voices, continuity rules
    generated/             built by tools/build_manifest.py (don't edit by hand)
      manifest.json/.csv   50 shots: timecodes, frames, chars, location, camera, light, audio, status
      AIEC_MARATHI_SUBTITLES.srt
      SCREENPLAY_MARATHI.md
  proof/                   60-second proof (Milestone M2)
    proof_script.py        6 shots + lines          timeline.py   voices → exact 60.0 s timeline
    ui/                    Marathi phone/clock/dashboard screens + subtitle/card overlays (HTML → PNG)
    scenes.py              procedural Blender scenes, one .blend per shot
    post.py                grade, upscale, overlays, audio, soft SRT → MP4
  blender/
    render_shot.py         render one shot from its .blend (resumable, logged)  — blueprint §8
    render_queue.py        batch queue over the manifest: render → frame QC → ProRes → status/approve
  tools/
    voice.py               Marathi TTS (edge-tts scratch | IndicF5 local), cached per line
    mix_audio.py           synthesized score/ambience/SFX + ducked dialogue mix
    build_manifest.py      screenplay → manifest/SRT/markdown, validates 30:00 = 43,200 frames
    assemble.py            approved clips + mix + subtitles → 15_EXPORT master + QC
    qc.py                  resolution/fps/codec/duration/audio-sync/loudness/black/silence/subtitle gates
    subtitles.py           SRT writer
    setup_project.ps1/.sh  creates D:\AIEC_MOVIE (17 folders), installs pipeline deps
```

## Quick start

```bash
pip install -r aiec/requirements.txt            # bpy wheel = Blender as a Python module (or use blender -b)

# 30-minute plan
python aiec/tools/build_manifest.py --tts       # manifest + SRT + screenplay with real voice timing

# 60-second proof
python aiec/proof/timeline.py                   # voices + locked 60.0 s timeline
node   aiec/proof/ui/capture_ui.js              # Marathi screen textures + overlays (Playwright)
python aiec/proof/scenes.py --all --save        # six .blend files in aiec/build/proof/blend/
python aiec/blender/render_shot.py --blend aiec/build/proof/blend/P01_CITY_NIGHT.blend --shot P01_CITY_NIGHT
#   (repeat per shot; add --percent 50 on CPU-only machines. Long runs: add --chunk 35 and re-run until
#    `qc.py frames DIR --count N` passes — the bpy wheel segfaulted after ~50 frames per process here, and
#    each run resumes from the last good frame)
python aiec/tools/mix_audio.py aiec/build/proof/timeline.json aiec/build/proof/mix.wav
python aiec/proof/post.py
python aiec/tools/qc.py video aiec/build/proof/AIEC_PROOF_60S_MARATHI_1080x1920.mp4 --duration 60

# Full film on the workstation (Windows)
powershell -ExecutionPolicy Bypass -File aiec\tools\setup_project.ps1 -Root D:\AIEC_MOVIE
python aiec\blender\render_queue.py --project D:\AIEC_MOVIE --chapter 01
python aiec\blender\render_queue.py --project D:\AIEC_MOVIE --approve CH01_SH001 CH01_SH002
python aiec\tools\assemble.py --project D:\AIEC_MOVIE --burn-subs
```

Inside Blender instead of the wheel: `blender -b SHOT.blend --python aiec/blender/render_shot.py -- --shot SHOT`.

## पुढचे निर्णय (decisions needed)

1. **Proof मंजुरी** — कॅमेरा, प्रकाश, आवाज, subtitles, 9:16 framing ठीक आहेत का?
2. **Hardware** — Windows/Linux PC, RAM, GPU (NVIDIA शिफारस), storage. 30 मिनिटे = 43,200 frames.
3. **पात्रांचा मार्ग** — MPFB2/MakeHuman (free, CC0) ने 12 पात्रे बनवायची की 3D artist?
4. **आवाजांचा मार्ग** — IndicF5 + licensed reference voices, की मराठी voice artists?
5. **पटकथा विस्तार** — 42-page PDF देऊन प्रत्येक प्रकरणाचे अतिरिक्त निवेदन लिहायचे.
