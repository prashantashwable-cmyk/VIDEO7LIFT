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
| **M2b** | पात्र-संच (12 rigged पात्रे) + चेहरा / मराठी lip-sync test | 🟡 तयार — **मंजुरीच्या प्रतीक्षेत** ([पाहा](#पात्र-संच-आणि-मराठी-lip-sync-m2b)) |
| **M3** | 3-मिनिटांचा pilot (एक संपूर्ण कथा) | 🟡 तयार — **मंजुरीच्या प्रतीक्षेत** ([पाहा](#3-मिनिटांचा-pilot-m3--एक-ब्रेकडाउन-सुरुवातीपासून-शेवटपर्यंत)) |
| **M4** | सर्व प्रकरणे, प्रकरणानुसार (pilot पद्धतीने) | 🟡 **प्रकरण 0–11 तयार** (00:00–13:00, QC 12/12) · प्रकरण 12–24 पुढे ([पाहा](#m4--प्रकरणानुसार-चित्रपट-प्रकरण-011-तयार)) |
| M5–M6 | post, 30-min master | ⏳ M4 नंतर (`edit/join.py` ने प्रकरणे जोडून) |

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

## पात्र-संच आणि मराठी lip-sync (M2b)

![Cast sheet](characters/review/AIEC_CAST_v1.jpg)

M2 च्या मंजुरी-निकषात "lip-sync" आहे, जो silhouette proof तपासू शकत नव्हता. म्हणून:

- **12 पात्रे, एकाच स्रोतातून.** `characters/specs.py` = character bible → MakeHuman parameters (वय, लिंग,
  उंची, बांधा, चेहऱ्याचा आकार, त्वचेचा रंग, केस, कपडे). `build_characters.py` प्रत्येक पात्राची स्वतंत्र
  `.blend` बनवते: 53-bone rig + MakeHuman weights, कपडे/केस/डोळे/भुवया/दात fitted, आणि चेहऱ्याच्या
  21 shape keys (तोंड उघडणे/गोल/रुंद, ओठ मिटणे, पापण्या, भुवया). स्पेक बदला → rebuild → सर्व shots मध्ये
  तेच पात्र (continuity rule).
- **Add-on कोड नाही.** MakeHuman चा फक्त CC0 डेटा (base mesh, targets, weights, system assets) वापरला;
  `characters/mh.py` हा स्वतःचा loader आहे. Licenses: [characters/LICENSES.md](characters/LICENSES.md).
- **मराठी lip-sync, offline.** `characters/lipsync.py` देवनागरी मजकुराचे अक्षर-विभाजन करतो
  (अ/आ = उघडे, इ/ए = रुंद, उ/ओ = गोल, प/ब/म = ओठ मिटणे, शब्दान्ती अकार-लोप) आणि आवाजाच्या ऊर्जेनुसार
  ते वेळेत बसवतो. सोबत पापण्यांची उघडझाप, भुवया आणि डोक्याची हालचाल.
- **Test shot:** `characters/talk_shot.py` + `shots/LIPSYNC_RAJESH.json` — राजेश सरांचे proof मधील दोन
  संवाद, 85mm close-up, रात्रीच्या शहराचा defocused plate. Render 720×1280 (CPU, EEVEE 8 samples) →
  `post_talk.py` → 1080×1920 MP4 + QC.
- **निकाल (30 Nov 2026):** QC **12/12 PASS** — 1080×1920, 9:16, 24 fps, 14.2 s, AAC 48 kHz, −15.2 LUFS,
  2 मराठी subtitle cues. SRT + QC report: [`characters/review/`](characters/review/). MP4 (9.7 MB) build
  folder मध्ये बनतो, वरील commands ने पुन्हा बनवता येतो. Render: 341 frames, ~15 s/frame, 4 CPU cores
  (GPU नाही) ≈ 85 मिनिटे; workstation GPU वरचा वेळ hardware माहिती मिळाल्यावर मोजू.

![Lip-sync contact sheet](characters/review/LIPSYNC_RAJESH_contact_sheet.jpg)

मर्यादा (प्रामाणिकपणे):
- MakeHuman चेहरे "game-quality" आहेत, photoreal नाहीत; त्वचेचे pores, wrinkles, केसांचे strands नाहीत.
  Hero close-ups (राजेश, पूजा, विक्रम) साठी 3D artist ने sculpt/texture सुधारणे हा पर्याय.
- Lip-sync heuristic आहे (मजकूर + ऊर्जा), phoneme-aligned नाही. Close-up मध्ये पुरेसा; अंतिम आवाज आल्यावर
  forced aligner लावता येईल.
- CC0 system pack मध्ये साडी, कुर्ता, हेल्मेट, हेडसेट, hi-vis jacket नाहीत — जवळचे कपडे वापरले;
  उरलेले `specs.py → PROPS_TODO`. पुढे तपासायचे CC0 packs: `glasses01`, `hats01/02`, `equipment01`, `dress01`.
- CC0 pack मध्ये मिशी/दाढी नाही आणि पुरुषांच्या केशरचना फक्त 4 — म्हणून पात्रे चेहऱ्याचा आकार, भुवया, बांधा,
  त्वचेचा रंग आणि केसांच्या रंगाने वेगळी केली. देशमुख काकांचा कुर्ता अजून prop आहे (आता क्रीम शर्ट-पँट).

## 3-मिनिटांचा pilot (M3) — एक ब्रेकडाउन, सुरुवातीपासून शेवटपर्यंत

![Pilot contact sheet](pilot/release/AIEC_PILOT_3MIN_contact_sheet.jpg)

कथा: रात्री 2 वाजता सनराईज सोसायटीची लिफ्ट बंद पडते (proof मधील "Before" — गोंधळ, राजेश सरांना काहीच
माहिती नसते). मग **तीच रात्र, AIEC Elevator OS सह**: देशमुख काका हेल्पडेस्कला फोन करतात → पूजा तक्रार नोंदवून
जवळच्या प्रशिक्षित तंत्रज्ञाला अलर्ट पाठवते → विक्रम SLA डॅशबोर्डवर काम पाहतो → संतोष बेसमेंटमध्ये नेटवर्कशिवाय
QR + फोटो पुरावा नोंदवतो, नेटवर्क आल्यावर सिंक → लिफ्टचे दरवाजे उघडतात, आत अडकलेले आई-मुलगा सुखरूप →
देशमुख काका पोर्टलवर स्वतः स्टेटस पाहतात → सकाळी राजेश सर: "पूर्वी मी प्रत्येक फोनच्या घंटीला घाबरायचो…".

- **प्रत्येक बोललेली ओळ blueprint मधील** (प्रकरण 00, 01, 02, 03, 08, 10, 11, 24). Pilot साठी लिहिलेले मजकूर
  (rewind card "तीच रात्र. आता AIEC Elevator OS सह.", वेळेची cards) `src="pilot"` म्हणून चिन्हांकित — मंजुरी हवी.
  Proof मधील पूजाचा फोन-संवाद (`src="proof"`) तसाच.
- **Screens:** 20 मराठी app screens (हेल्पडेस्क, तंत्रज्ञ ॲप, SLA डॅशबोर्ड, ऑफलाइन फील्ड ॲप, ग्राहक पोर्टल,
  AMC/इन्व्हेंटरी/सुरक्षा/HR). प्रत्येक screen वर "डेमो डेटा · उदाहरणार्थ" — कोणताही आकडा खरा दावा म्हणून नाही.
- **पात्रे आणि props:** पूजाचा हेडसेट, देशमुख काकांचा चष्मा + फोन, संतोषचे हेल्मेट + फोन — `characters/props.py`,
  master character files मध्येच (continuity). लॉबीसाठी 4 रहिवासी (`specs.py → SUPPORT`).
- **लॉबी set:** `pilot/lobby.py` — एक लिफ्ट, granite surround, सरकणारे दरवाजे, आतला प्रकाश, floor indicator
  ("--" → "G"), मराठी पाट्या; हात IK ने (फोन कानाला / छातीजवळ).
- **आवाज/संगीत:** सर्व synthesized (license नाही); प्रत्येक ओळीचा आवाज समान पातळीवर (±1 dB).
- **पुनर्वापर:** proof चे 5 shots + राजेश lip-sync shot पुन्हा वापरले; नवीन 3D render फक्त 7 shots (1,362 frames).

**निकाल (30 Nov 2026):** QC **12/12 PASS** ([pilot/release/AIEC_PILOT_3MIN_QC.json](pilot/release/AIEC_PILOT_3MIN_QC.json)) —
1080×1920 · 9:16 · 24.000 fps · H.264 · **180.000 s** · AAC 48 kHz, audio/video sync · −14.2 LUFS · काळे gap/dead air
नाही · 20 मराठी subtitle cues ([SRT](pilot/release/AIEC_PILOT_3MIN_MARATHI.srt)). नवीन 3D shots चे सर्व 1,362 frames
frame-QC PASS. MP4 (~250 MB) git मध्ये नाही — वरील commands ने `aiec/build/pilot/` मध्ये पुन्हा बनतो.
CPU render (GPU नाही): close-ups 540×960 वर ~12 s/frame, लॉबी 486×864 वर ~14 s/frame; एकूण ~5 तास, लहान
restartable batches मध्ये.

मर्यादा (प्रामाणिकपणे):
- चेहरे M2b प्रमाणेच "game-quality" (MakeHuman); लॉबी shots मध्ये हालचाल मर्यादित (डोके, श्वास, हात) — चालणे नाही.
- Render 50 %/45 % resolution वर (CPU), मग 1080×1920 ला upscale. GPU workstation वर हेच `.blend` native रेंडर होतील.
- आवाज edge-tts scratch track; संगीत synthesized placeholder.
- Screens वरील सर्व आकडे/वेळा डेमो डेटा; लिफ्ट-तांत्रिक तपशील (`TECH_REVIEW`) पात्र लिफ्ट इंजिनियरकडून तपासायचे.

## M4 — प्रकरणानुसार चित्रपट (प्रकरण 0–11 तयार)

![Chapters 0-3 contact sheet](edit/release/AIEC_CH00-CH03_contact_sheet.jpg)

![Chapters 4-11 contact sheet](edit/release/AIEC_CH04-CH11_contact_sheet.jpg)

Pilot ची पद्धत आता प्रत्येक प्रकरणासाठी: `aiec/edit/chNN.py` मध्ये प्रकरणाचे shots, आणि त्याच `aiec/pilot`
tools ने `AIEC_SEQ=chNN` देऊन timeline → screens → 3D shots → render → mix → post → QC. प्रत्येक प्रकरण
blueprint च्या timecode इतकेच लांब (उदा. प्रकरण 1 = 01:00–02:15 = 75.000 s). `edit/join.py` प्रकरणे जोडते.

- **प्रकरण 0–3 (00:00–04:45):** QC **12/12 PASS** प्रत्येक प्रकरणाला आणि जोडलेल्या reel ला
  ([edit/release/AIEC_CH00-CH03_QC.json](edit/release/AIEC_CH00-CH03_QC.json)) — 285.000 s, −14.4 LUFS,
  19 subtitle cues ([SRT](edit/release/AIEC_CH00-CH03_MARATHI.srt)).
- **पुनर्वापर:** proof आणि pilot मधले rendered shots (शहर, बेडरूम, फोन, शाफ्ट, कमांड सेंटर, राजेश/विक्रम/संतोष
  close-ups, लॉबी, field app) नव्याने कापून वापरले. नवीन 3D: शहरातून crane-up (proof set वर नवीन कॅमेरा —
  `blender/recam.py`), राजेशचा सकाळचा शांत close-up, विक्रमचा गोंधळलेला close-up, पिटमधला संतोष.
- **नवीन screens:** प्रकरण cards, वही, WhatsApp-सारखे संदेश, मिस्ड कॉल्स, विक्रमचे 4 कॉल्स, कमांड सेंटर,
  विक्रमचे screens (प्रत्येक कॉलला नंबर / प्रत्येक कामाचा जबाबदार / प्रत्येक विलंबाची नोंद), संतोषची कामांची नोंद.
- **निवेदन:** blueprint मधील ओळी जशाच्या तशा (`screenplay.py` मधून थेट, पुन्हा टाइप न करता). प्रत्येक
  प्रकरणात 1–3 ओळींचे निवेदन blueprint च्या **स्वतःच्या shot वर्णनावरून** बनवले — `src="derived"`, मूळ वर्णनासह
  [edit/REVIEW_LINES.md](edit/REVIEW_LINES.md) मध्ये — **मंजुरी हवी**. नवीन दावा नाही.
- **प्रकरण 4–11 (04:45–13:00):** प्रत्येक प्रकरण QC 12/12; जोडलेली 13:00 reel QC **12/12 PASS**
  ([edit/release/AIEC_CH00-CH11_QC.json](edit/release/AIEC_CH00-CH11_QC.json)) — 780.000 s, −14.4 LUFS, 44 subtitle
  cues ([SRT](edit/release/AIEC_CH00-CH11_MARATHI.srt)).
  - 4–7 अमित, रोहन, महेश, स्नेहा, 9 अशोक: प्रत्येकी "आधी" (तणावात, निवेदनाखाली) + blueprint ओळ lip-sync; जुनी
    पद्धत (वही, रजिस्टर, फाईल्स, कागदी चेकलिस्ट) → module screens → payoff. अमित आणि अशोक हेल्मेटमध्ये (bible).
  - 8 पूजा: pilot चे footage + हेल्पडेस्क रांग, ग्राहकाला SMS, आणि शेवटी शांत पूजा (bible: तणाव → आत्मविश्वास).
  - 10 देशमुख काका आणि 11 कंपनीचा एक दिवस: **नवीन render शिवाय** — आधीचे footage, नवीन screens, आणि 2×2
    split-screen ("parallel cuts").
- **Render:** CPU वर प्रकरणानुसार लहान batches (≈12 s/frame, 540×960); 0–11 साठी नवीन 3D एकूण ≈ 3,900 frames.
- **मर्यादा:** चेहरे game-quality; विक्रमचा "फोन कानाला" pose close-up मध्ये "डोक्यामागे हात" दिसतो (ठेवला);
  अशोकच्या केसांवर machine-room panel चा हिरवा प्रकाश; बहुतेक प्रकरणांत एकच blueprint ओळ असल्याने screens
  जास्त वेळ दिसतात — 42-page PDF मधील निवेदन मिळाल्यास हे भरून येईल.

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
  characters/              cast + lip-sync (Milestone M2b)
    specs.py               character bible → MakeHuman parameters (edit THIS to change a character)
    mh.py                  own loader for the CC0 MakeHuman data: shape, clothes fitting, rig, face keys
    build_characters.py    one rigged .blend per CHAR_ID + lineup/face renders
    lipsync.py             Marathi (Devanagari) syllables + voice energy → visemes, blinks, nods
    talk_shot.py           dialogue close-up builder (config in shots/*.json)
    post_talk.py           frames → graded MP4 with voice, room tone, subtitles + QC
    cast_sheet.py          labelled review sheet → review/AIEC_CAST_v1.jpg
    LICENSES.md            license register for every character asset
  edit/                    the 30-minute film, chapter by chapter (Milestone M4)
    common.py              blueprint lines verbatim from screenplay.py, derived narration, chapter cards
    ch00.py … ch11.py      one script per chapter (same shot kinds as the pilot), exact blueprint length
    review_lines.py        REVIEW_LINES.md — every spoken line with its source, for script approval
    join.py                finished chapters -> one reel / the master, merged subtitles, QC
  pilot/                   3-minute pilot (Milestone M3); its tools build any sequence via AIEC_SEQ
    pilot_script.py        shot list: blueprint lines, kinds (reuse / talk / scene / ui), UI states, SFX
    timeline.py            voices + locked 180.0 s timeline
    shots.py               close-up configs (light presets) + builds every 3D shot .blend
    lobby.py               Sunrise Society lobby set + the two lobby shots + lobby plates
    plates.py              painted plates for office close-ups
    render_pilot.sh        restartable chunked render of the 3D shots
    ui/pilot_ui.html       Marathi app screens; ui/capture.js -> PNG states + overlays
    ui_clips.py            2D shots: crossfades/push-in, rewind transition, finale background
    post.py                grade, overlays, loudness, soft SRT, QC  (--draft slates missing shots)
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

# Characters + lip-sync test
bash   aiec/tools/fetch_mh_assets.sh             # CC0 MakeHuman data (sha256-pinned), data only
python aiec/characters/build_characters.py --lineup --faces
python aiec/characters/cast_sheet.py
python aiec/characters/talk_shot.py --config aiec/characters/shots/LIPSYNC_RAJESH.json
python aiec/blender/render_shot.py --blend aiec/build/lipsync/LIPSYNC_RAJESH.blend --shot LIPSYNC_RAJESH \
       --out aiec/build/lipsync/frames --percent 67 --chunk 30     # repeat until all 341 frames exist
python aiec/characters/post_talk.py LIPSYNC_RAJESH

# 3-minute pilot (needs the proof frames, the lip-sync frames and the cast)
python  aiec/pilot/timeline.py                  # voices + locked 180.0 s timeline
node    aiec/pilot/ui/capture.js                # screens, signs, subtitles/cards/finale overlays
python3 aiec/pilot/plates.py                    # office plates (Pillow)
python  aiec/pilot/lobby.py --plates            # lobby plates
python  aiec/pilot/shots.py                     # 7 shot .blend files
PY=python bash aiec/pilot/render_pilot.sh       # close-ups 50 %, lobby 45 % (CPU); re-run to resume
python3 aiec/pilot/ui_clips.py                  # 2D shots
python  aiec/tools/mix_audio.py aiec/build/pilot/timeline.json aiec/build/pilot/mix.wav
python3 aiec/pilot/post.py

# 30-minute film, chapter by chapter (same tools, AIEC_SEQ=chNN)
export AIEC_SEQ=ch01
python  aiec/pilot/timeline.py && node aiec/pilot/ui/capture.js && python aiec/pilot/shots.py
PY=python bash aiec/pilot/render_pilot.sh       # this chapter's 3D shots, restartable
python3 aiec/pilot/ui_clips.py && python aiec/tools/mix_audio.py aiec/build/ch01/timeline.json aiec/build/ch01/mix.wav
python3 aiec/pilot/post.py                      # -> aiec/build/ch01/AIEC_CH01_..._1080x1920.mp4 + QC
python3 aiec/edit/join.py ch00 ch01 ch02 ch03   # -> aiec/build/reel/ + QC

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
3. **पात्रांचा मार्ग** — MakeHuman CC0 मार्ग चालतो (cast sheet पाहा). हा look मंजूर, की hero पात्रांचे चेहरे 3D artist कडून?
4. **आवाजांचा मार्ग** — IndicF5 + licensed reference voices, की मराठी voice artists?
5. **पटकथा विस्तार** — 42-page PDF देऊन प्रत्येक प्रकरणाचे अतिरिक्त निवेदन लिहायचे.
6. **Pilot मंजुरी (M3)** — कथा, गती, screens, आणि pilot साठी लिहिलेले मजकूर (rewind card, वेळेची cards,
   proof मधील पूजाचा फोन-संवाद) ठीक आहेत का? मंजुरीनंतर हीच पद्धत प्रत्येक प्रकरणासाठी (M4).
