# -*- coding: utf-8 -*-
"""AIEC Elevator OS — 60-second Proof of Quality (blueprint §14).

Rajesh sir's 2 AM emergency, condensed from Prologue + Chapter 1.
Every shot is a procedural Blender scene (see scenes.py); voices, cards and
subtitles are laid on in post.

Line fields:
  who   voice profile id (tools/voice.py VOICES)
  text  what the TTS engine speaks (brand names spelled for Marathi TTS)
  sub   on-screen subtitle when it differs from `text`
  gap   silence after the line (s)
  src   "blueprint" = taken verbatim from the production blueprint,
        "proof"     = written for this proof (needs script approval)
"""

TOTAL_SECONDS = 60.0
FPS = 24

L = lambda who, text, gap=0.45, sub=None, src="blueprint": {
    "who": who, "text": text, "gap": gap, "sub": sub, "src": src}

SHOTS = [
    {"id": "P01_CITY_NIGHT", "chapter": "00", "min": 10.0, "lead": 0.6,
     "camera": "Aerial push-in, 35mm", "lighting": "Night city, sodium + window glow",
     "amb": "city_night", "music": "dark",
     "lines": [
         L("NARRATOR_M", "भारत उंच होत आहे. इमारती उंच होत आहेत.", 0.5),
         L("NARRATOR_M", "पण या इमारतींचा कणा असलेला लिफ्ट उद्योग, अजूनही जुन्या पद्धतींमध्ये अडकला आहे.", 0.4),
     ]},
    {"id": "P02_BEDROOM_2AM", "chapter": "01", "min": 3.8, "lead": 0.4,
     "camera": "Low dolly-in, 50mm, shallow DOF", "lighting": "Low-key, blue window blinds, phone glow",
     "amb": "night_room", "music": "dread", "card": "रात्री 2:00 · पुणे",
     "sfx": [(0.6, "vibrate"), (1.9, "vibrate"), (3.2, "vibrate"), (4.5, "vibrate")],
     "lines": []},
    {"id": "P03_PHONE_ALERT", "chapter": "01", "min": 7.5, "lead": 0.5,
     "camera": "Insert close-up, 85mm macro push", "lighting": "Screen emission only",
     "amb": "night_room", "music": "dread", "sfx": [(0.1, "pickup")],
     "lines": [
         L("POOJA_PHONE", "सर, सनराईज सोसायटीची लिफ्ट बंद पडलीय. आत दोन जण अडकलेत… आणि संतोषचा फोन लागत नाही.",
           0.3, src="proof"),
     ]},
    {"id": "P04_WINDOW_RAJESH", "chapter": "01", "min": 11.0, "lead": 0.4,
     "camera": "Over-shoulder slow push, 35mm", "lighting": "Silhouette, city rim light, phone glow",
     "amb": "night_room", "music": "dark",
     "lines": [
         L("RAJESH", "माझ्या कंपनीत किती लिफ्ट्स आहेत, हे मला माहिती आहे.", 0.3),
         L("RAJESH", "पण या क्षणी कोणती बंद आहे, कोणता टेक्निशियन कुठे आहे, आणि पैसे कुठे अडकलेत — हे मला माहिती नसतं.", 0.35),
     ]},
    {"id": "P05_SHAFT_STUCK", "chapter": "01", "min": 5.5, "lead": 0.5,
     "camera": "Pit looking up, 24mm, slow crane", "lighting": "Amber emergency strobe, cold shaft",
     "amb": "shaft", "music": "dread", "sfx": [(0.0, "clunk")],
     "lines": [
         L("NARRATOR_M", "या गोंधळाला आता एक डिजिटल दिशा मिळणार आहे.", 0.3),
     ]},
    {"id": "P06_COMMAND_CENTER", "chapter": "01", "min": 6.0, "lead": 0.7,
     "camera": "Dolly-in to dashboard, 35mm", "lighting": "Morning sun, warm key + monitor glow",
     "amb": "office", "music": "hope", "sfx": [(0.0, "whoosh")],
     "end_card": True,
     "lines": [
         L("NARRATOR_M", "ए आय ई सी एलिव्हेटर ओ एस, मालकाला संपूर्ण व्यवसायाचा कमांड सेंटर देते.", 0.4,
           sub="AIEC Elevator OS मालकाला संपूर्ण व्यवसायाचा कमांड सेंटर देते."),
         L("NARRATOR_F", "प्रत्येक लिफ्टसाठी नियंत्रण. प्रत्येक टीमसाठी समन्वय. प्रत्येक ग्राहकासाठी विश्वास.", 0.4),
     ]},
]
