# रात्री दोन वाजता — AIEC Elevator OS (vertical 9:16 Marathi film)

A full-length (~23 min) vertical cinematic film adapted from
*"AIEC Elevator OS — Story-Mode Sales Pitch Book" (Marathi, 42 pages)*.
1080×1920, 24 fps, Marathi neural voices, Marathi subtitles with speaker labels,
original synthesized score (tanpura / santoor / tabla colours), ambience and SFX.

## Story structure
| Part | Title | Content |
|---|---|---|
| Prologue | — | 2 AM call to Rajesh Sir; 300 lifts; title |
| 1 | गोंधळ | One bad day, hour by hour: Rajesh, Vikram, Santosh, Mahesh, Deepak, Rohan, Sneha, Amit, Kavita, hospital, the stuck lift, Rambhau, Pooja, Deshmukh Kaka, Ashok — ending at 2 AM again |
| 2 | भेट | Rahul's pitch, Command Center demo, objections (team, Excel, cost, offline, data), 7-day roadmap |
| 3 | नवी सकाळ | The same day with AIEC OS: dashboard, smart dispatch, QR check-in, inventory, auto-RFQ, quote builder, invoices/UPI, builder portal, geo-payroll, safety proof, hospital SLA, the QR SOS rescue, reports, modernization AGM, 2 AM — phone silent |
| 4 | हिशोब | Before/after stats, ROI ₹28.5 lakh, three case studies |
| Finale | सोहळा | Association conference, speeches, signing, call to action, end title, credits |

## Pipeline
```
pip install edge-tts scipy numpy
SSL_CERT_FILE=/root/.ccr/ca-bundle.crt python3 build_voice.py   # Marathi TTS -> build/timeline.json
python3 build_audio.py                                          # score + ambience + SFX + voice -> build/mix.wav
node capture.js preview 30 120 600                              # spot-check frames -> build/preview/
./render_all.sh 4 8                                             # quick 1080p draft -> build/video.mp4
SCALE=2 CRF=15 JPEGQ=97 ./render_all.sh 4 16 build/video_4k.mp4   # 4K supersampled master
./make_final.sh build/video_4k.mp4 ../out                       # 4K + 1080p HQ + 1080p share MP4s (-16 LUFS)
```
* `script.py` — screenplay: shots, Marathi dialogue, voices, SFX cues (SFX can be anchored to lines: `"L1@0.5"`, `"L0-0.9"`, `"D@0.3"`).
* `lib.js` / `screens.js` / `shots_a.js` / `shots_b.js` / `post.js` — procedural canvas renderer (shots, AIEC app screens, grade, grain, subtitles).
* Fonts are shared with `../film/fonts` (Mukta, Tiro Devanagari Marathi, Noto Serif Devanagari).
