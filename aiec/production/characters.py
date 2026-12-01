# -*- coding: utf-8 -*-
"""Character bible (blueprint §4) — the locked identity of every recurring character.

One CHAR_ID == one master asset file (03_CHARACTER_MODELS/<CHAR_ID>.blend) and
one voice profile (tools/voice.py). Any change to face, wardrobe, props or voice
needs a version bump + approval (see `version`).
"""

CHARACTERS = [
    {"id": "CHAR_RAJESH", "name": "राजेश सर", "role": "MD / Super Admin", "age": "48–52", "voice": "RAJESH",
     "look": "मध्यम बांधा, मीठ-मिरी केस, नेव्ही ब्लू सूट; सुरुवातीला तणावग्रस्त, शेवटी आत्मविश्वासू",
     "props": ["स्मार्टफोन", "टॅबलेट डॅशबोर्ड"], "arc": "तणावग्रस्त मालक → आत्मविश्वासू संचालक",
     "height_m": 1.74, "version": 1},
    {"id": "CHAR_VIKRAM", "name": "विक्रम", "role": "Service Manager", "age": "38–42", "voice": "VIKRAM",
     "look": "हलका निळा फॉर्मल शर्ट, व्यावहारिक, जबाबदार", "props": ["टॅबलेट", "वही (Before)"],
     "arc": "अनेक फोनचा गोंधळ → एका स्क्रीनवर डिजिटल ऑपरेशन्स", "height_m": 1.76, "version": 1},
    {"id": "CHAR_SANTOSH", "name": "संतोष", "role": "Field Technician", "age": "28–35", "voice": "SANTOSH",
     "look": "नेव्ही युनिफॉर्म, हेल्मेट, सेफ्टी शूज", "props": ["टूल बॅग", "मोबाईल", "QR स्कॅन"],
     "arc": "तोंडी सांगणं → फोटो-वेळ-साइटच्या पुराव्यासह काम", "height_m": 1.70, "version": 1},
    {"id": "CHAR_SNEHA", "name": "स्नेहा", "role": "Accounts / AMC", "age": "30–36", "voice": "SNEHA",
     "look": "प्रोफेशनल साडी किंवा फॉर्मल ड्रेस", "props": ["लॅपटॉप", "इनव्हॉइस डॅशबोर्ड"],
     "arc": "जुन्या फाईल्स → वेळेवर बिलिंग आणि पेमेंट स्टेटस", "height_m": 1.60, "version": 1},
    {"id": "CHAR_POOJA", "name": "पूजा", "role": "Helpdesk / Dispatch", "age": "25–30", "voice": "POOJA",
     "look": "हेडसेट, फॉर्मल कपडे", "props": ["ड्युअल मॉनिटर", "हेडसेट"],
     "arc": "तणावग्रस्त → वेगवान आणि आत्मविश्वासू", "height_m": 1.58, "version": 1},
    {"id": "CHAR_ROHAN", "name": "रोहन", "role": "Sales Executive", "age": "28–34", "voice": "ROHAN",
     "look": "चारकोल ब्लेझर", "props": ["स्मार्टफोन", "लॅपटॉप", "नोटबुक (Before)"],
     "arc": "हरवणारे लीड्स → CRM मधील ठरलेले फॉलोअप", "height_m": 1.75, "version": 1},
    {"id": "CHAR_AMIT", "name": "अमित", "role": "Installation / Project Engineer", "age": "30–38", "voice": "AMIT",
     "look": "हेल्मेट, रिफ्लेक्टिव्ह जॅकेट", "props": ["ड्रॉइंग रोल", "टॅबलेट", "मोजपट्टी"],
     "arc": "अंदाजे नियोजन → milestones आणि QC आधारित प्रकल्प", "height_m": 1.73, "version": 1},
    {"id": "CHAR_MAHESH", "name": "महेश", "role": "Inventory Manager", "age": "38–45", "voice": "MAHESH",
     "look": "वेअरहाऊस युनिफॉर्म", "props": ["QR स्कॅनर", "स्टॉक रॅक"],
     "arc": "वहीतील फरक → प्रत्येक पार्टचा डिजिटल हिशोब", "height_m": 1.71, "version": 1},
    {"id": "CHAR_ASHOK", "name": "अशोक", "role": "Safety Auditor", "age": "42–48", "voice": "ASHOK",
     "look": "हेल्मेट, गंभीर, नियमबद्ध", "props": ["सेफ्टी चेकलिस्ट", "मल्टीमीटर"],
     "arc": "कागदी सही → प्रत्यक्ष पडताळणी आणि पुरावा", "height_m": 1.72, "version": 1},
    {"id": "CHAR_DESHMUKH", "name": "देशमुख काका", "role": "Society Secretary (Customer)", "age": "62–68",
     "voice": "DESHMUKH", "look": "पांढरा कुर्ता, चष्मा, साधं मराठी व्यक्तिमत्त्व", "props": ["फोन", "चष्मा"],
     "arc": "तक्रारींचा भडिमार → पारदर्शक सेवा", "height_m": 1.66, "version": 1},
    {"id": "CHAR_KAVITA", "name": "कविता", "role": "HR / Payroll", "age": "30–36", "voice": "KAVITA",
     "look": "फॉर्मल कपडे", "props": ["HR डॅशबोर्ड", "हजेरी रजिस्टर (Before)"],
     "arc": "गैरसमज → हजेरी-कामाचा पुरावा-वेतन यांचा स्पष्ट संबंध", "height_m": 1.59, "version": 1},
    {"id": "CHAR_SUNIL", "name": "सुनील", "role": "Modernization Specialist", "age": "38–45", "voice": "SUNIL",
     "look": "साइट इंजिनियर पोशाख", "props": ["अॅनालिटिक्स रिपोर्ट", "जुना कंट्रोल पॅनल"],
     "arc": "अंदाज → डेटा-आधारित अपग्रेड प्रस्ताव", "height_m": 1.75, "version": 1},
]

SUPPORTING = [
    {"id": "SUP_CUSTOMER", "name": "ग्राहक", "voice": "NARRATOR_M"},
    {"id": "SUP_BUILDER", "name": "बिल्डर", "voice": "NARRATOR_M"},
    {"id": "SUP_ARCHITECT", "name": "आर्किटेक्ट", "voice": "NARRATOR_F"},
    {"id": "SUP_VENDOR", "name": "पुरवठादार", "voice": "NARRATOR_M"},
    {"id": "SUP_RESIDENTS", "name": "रहिवासी (crowd, reused assets)", "voice": None},
    {"id": "SUP_SECURITY", "name": "सुरक्षा रक्षक", "voice": None},
    {"id": "SUP_SENIOR", "name": "ज्येष्ठ नागरिक", "voice": None},
]

CONTINUITY_RULES = [
    "प्रत्येक पात्रासाठी एकच CHAR_ID आणि एकच master .blend asset.",
    "चेहरा, केस, त्वचा, कपडे आणि रंग प्रत्येक शॉटमध्ये लॉक.",
    "संवादासाठी स्वतंत्र facial expressions आणि Marathi lip-sync visemes.",
    "कपडे, प्रॉप्स किंवा आवाज बदलल्यास version वाढवून मंजुरी.",
    "गर्दीसाठी crowd assets पुनर्वापरायचे.",
]

BY_ID = {c["id"]: c for c in CHARACTERS + SUPPORTING}
