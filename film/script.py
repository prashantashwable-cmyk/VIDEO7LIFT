# -*- coding: utf-8 -*-
"""सातवा मजला — cinematic short film script (Marathi).

Each segment = one shot. Lines inside a segment play in order.
who -> voice profile (see VOICES). fx: 'phone' = telephone band, 'app' = phone-speaker.
"""

# voice, rate, pitch, fx
VOICES = {
    "N":      ("mr-IN-ManoharNeural", "-4%", "-6Hz", None),     # narrator
    "SAHEB":  ("mr-IN-ManoharNeural", "-8%", "-12Hz", None),
    "TARUN":  ("mr-IN-ManoharNeural", "+12%", "+14Hz", None),
    "RAMESH": ("mr-IN-ManoharNeural", "+4%", "+5Hz", None),
    "KUMAR":  ("mr-IN-ManoharNeural", "+8%", "-3Hz", "phone"),
    "KUMAR_L":("mr-IN-ManoharNeural", "+6%", "-3Hz", None),
    "RAJU":   ("mr-IN-ManoharNeural", "-2%", "+1Hz", None),
    "RAJU_P": ("mr-IN-ManoharNeural", "+4%", "+1Hz", "phone"),
    "VIJAY":  ("mr-IN-ManoharNeural", "-4%", "-8Hz", None),
    "COMP":   ("mr-IN-ManoharNeural", "-4%", "-9Hz", "phone"),
    "RESCUE": ("mr-IN-ManoharNeural", "-6%", "-4Hz", "phone"),
    "SUNITA": ("mr-IN-AarohiNeural", "+0%", "+0Hz", None),
    "SUNITA_P":("mr-IN-AarohiNeural", "+6%", "+0Hz", "phone"),
    "MEENA":  ("mr-IN-AarohiNeural", "-4%", "-7Hz", None),
    "PRIYA":  ("mr-IN-AarohiNeural", "+6%", "+5Hz", None),
    "AAJI":   ("mr-IN-AarohiNeural", "-12%", "-14Hz", None),
    "CHINTU": ("mr-IN-AarohiNeural", "+6%", "+28Hz", None),
    "MANISHA":("mr-IN-AarohiNeural", "+14%", "+3Hz", "phone"),
    "APP":    ("mr-IN-AarohiNeural", "-6%", "+2Hz", "app"),
}

L = lambda who, text, gap=0.35, sub=None: {"who": who, "text": text, "gap": gap, "sub": sub}

SEGMENTS = [
    # ---------------- PROLOGUE ----------------
    {"shot": "black", "min": 4.0, "card": "बारा वर्षांपूर्वी · पुणे", "amb": "rain", "music": "dark",
     "sfx": [(0.3, "thunder")]},
    {"shot": "rain_building", "min": 7.0, "amb": "rain", "music": "dark", "lines": [
        L("N", "पुण्यातली एक जुनी सोसायटी. पावसाची रात्र.", 1.2),
        L("N", "लिफ्टचा दरवाजा अर्धवट उघडा… आत काळोख.", 0.6)]},
    {"shot": "tarun_phone", "min": 5.0, "amb": "rain", "music": "dark", "lines": [
        L("TARUN", "बाबा आत आहेत! कुणीतरी फोन उचला… कुणीतरी!", 0.5)]},
    {"shot": "phone_call", "params": {"mode": "unanswered", "name": "लिफ्ट सर्व्हिस"}, "min": 9.5,
     "amb": "rain", "music": "dark", "sfx": [(0.4, "ring"), (2.6, "ring"), (4.8, "ring"), (7.0, "callend")]},
    {"shot": "rain_building", "params": {"late": 1}, "min": 6, "amb": "rain", "music": "dark", "lines": [
        L("N", "फोन वाजत राहिला. कुणीही उचलला नाही.", 0.6),
        L("N", "त्या रात्री कुणाचाही जीव गेला नाही. सगळे म्हणाले — नशीब चांगलं.", 0.8)]},
    {"shot": "young_tech", "min": 6, "amb": "rain", "music": "dark", "lines": [
        L("N", "फक्त एक माणूस तसं म्हणू शकला नाही.", 0.8),
        L("N", "कारण ती लिफ्ट… त्यानेच बसवली होती.", 0.7)]},
    {"shot": "title", "min": 8.5, "amb": "rain_soft", "music": "title", "sfx": [(0.2, "boom")]},

    # ---------------- TODAY ----------------
    {"shot": "office", "min": 5, "card": "आज · ऑल इंडिया एलिव्हेटर्स कंपनी", "amb": "office", "music": "calm",
     "sfx": [(0.8, "ping"), (1.3, "ping"), (1.7, "ping"), (2.4, "ping"), (2.7, "ping"), (3.5, "ping")], "lines": [
        L("N", "तोच तरुण आज ‘साहेब’ आहे. केस पांढरे. फोनवर चौदा WhatsApp ग्रुप — सतत वाजणारे.", 1.0),
        L("SUNITA", "साहेब, आज पुन्हा तीन तक्रारी. कुणी काय केलं, कुणालाच आठवत नाही.", 0.6)]},
    {"shot": "saheb_window", "min": 5, "amb": "office", "music": "calm", "lines": [
        L("SAHEB", "आपण लिफ्ट विकत नाही सुनीता. आपण ‘आम्ही आहोत’ हे विकतो.", 0.6),
        L("SAHEB", "आणि ते खोटं असेल, तर कुणाचा तरी जीव जाऊ शकतो.", 0.6)]},
    {"shot": "four_locks", "min": 5, "amb": "office", "music": "calm", "lines": [
        L("SAHEB", "चार कुलपं.", 0.6),
        L("SAHEB", "एक. पैसे आले नाहीत, तर माल निघणार नाही.", 0.5),
        L("SAHEB", "दोन. पुरावा नाही, तर पगार नाही.", 0.4),
        L("SAHEB", "तीन. आमच्या मागून कुणीही ग्राहक पळवणार नाही.", 0.4),
        L("SAHEB", "चार. परवाना नाही, तर लिफ्ट सुरू नाही.", 0.4),
        L("SAHEB", "हे नियम माणसांवर सोडायचे नाहीत. फोनवर सोडायचे.", 1.0)]},

    # ---------------- ACT 1 ----------------
    {"shot": "chapter", "params": {"n": "पहिला अंक", "t": "शोध"}, "min": 3.6, "amb": "wind", "music": "none",
     "sfx": [(0.1, "hit")]},
    {"shot": "road", "min": 5, "amb": "wind", "music": "pulse", "sfx": [(0.2, "bike")], "lines": [
        L("N", "हिंजवडी. धुळीचा रस्ता, मोठमोठ्या क्रेन. रमेश जाधव — बाईकवरून इमारती शोधणारा ‘शोधक’.", 0.8)]},
    {"shot": "app", "params": {"screen": "safety"}, "min": 4, "amb": "wind", "music": "pulse", "lines": [
        L("APP", "तुम्ही सुरक्षित जागी थांबला आहात का?", 0.5),
        L("RAMESH", "हो रे बाबा. गाडी बंद. स्टँडवर.", 0.6)]},
    {"shot": "app", "params": {"screen": "camera"}, "min": 4, "amb": "wind", "music": "pulse",
     "sfx": [(1.2, "shutter"), (3.0, "shutter")], "lines": [
        L("N", "फोटो फक्त ॲपच्याच कॅमेऱ्याने. प्रत्येक फोटोवर तारीख, वेळ, जागा आणि नाव.", 0.8),
        L("RAMESH", "आधी लोक विचारायचे, फोटो नक्की त्याच दिवशी काढला का? आता फोटोच बोलतो.", 0.7)]},

    # ---------------- ACT 2 ----------------
    {"shot": "chapter", "params": {"n": "दुसरा अंक", "t": "सौदा"}, "min": 3.6, "amb": "office", "music": "none",
     "sfx": [(0.1, "hit")]},
    {"shot": "meena", "params": {"stage": 0}, "min": 4, "amb": "office", "music": "tension", "lines": [
        L("KUMAR", "पैसे पाठवले आहेत. स्क्रीनशॉट पाठवतोय. आता माल निघू दे.", 0.5),
        L("MEENA", "बँकेत दिसलं तर मी ‘सापडलं’ म्हणेन. स्क्रीनशॉटवर नाही.", 0.5),
        L("PRIYA", "मीना, आपल्याला उशीर होतोय.", 0.3),
        L("MEENA", "उशीर चालेल. पैसा चुकलेला चालत नाही.", 0.8)]},
    {"shot": "meena", "params": {"stage": 1}, "min": 5, "amb": "office", "music": "tension",
     "sfx": [(-1.6, "stamp")], "lines": [
        L("N", "बँकेत हप्ता नव्हताच. पैसे जुन्या खात्यावर गेले होते.", 0.5),
        L("N", "दोन तासांनी एन्ट्री आली. आणि मगच — सापडलं.", 2.0)]},

    # ---------------- ACT 3 ----------------
    {"shot": "chapter", "params": {"n": "तिसरा अंक", "t": "माल आणि माणसं"}, "min": 3.6, "amb": "night", "music": "none",
     "sfx": [(0.1, "hit")]},
    {"shot": "raju_home", "min": 4, "amb": "night", "music": "tension", "sfx": [(0.3, "vibrate"), (1.5, "vibrate")], "lines": [
        L("COMP", "राजूभाई, ऐकलं का? कुमार साहेबांचा नंबर द्या. आम्ही तुम्हाला दुप्पट पैसे देऊ.", 1.6)]},
    {"shot": "app", "params": {"screen": "masked"}, "min": 4, "amb": "night", "music": "tension", "lines": [
        L("RAJU", "भाऊ, नंबर मला दिसतच नाही. ॲप तो लपवतो. आणि दिसला असता, तरी…", 0.6),
        L("RAJU", "तरी मी सांगितला नसता. माझं नाव या ॲपमध्ये आहे. माझे तारे, माझं काम.", 0.4),
        L("RAJU", "ते मी तुझ्या दुप्पट पैशांसाठी विकत नाही.", 1.0)]},

    # ---------------- ACT 4 ----------------
    {"shot": "chapter", "params": {"n": "चौथा अंक", "t": "तपासणी आणि चावी"}, "min": 3.6, "amb": "office", "music": "none",
     "sfx": [(0.1, "hit")]},
    {"shot": "sticker", "params": {"night": 0}, "min": 5, "amb": "office", "music": "calm", "lines": [
        L("N", "हस्तांतरणाचा दिवस. विजय शिंदे लिफ्टच्या दारावर एक स्टिकर चिकटवतो. QR कोड, बचाव-पथकाचा नंबर, आणि एकशे बारा.", 0.6),
        L("KUMAR_L", "हे काय?", 0.4),
        L("VIJAY", "हे आपल्याला कधीच लागू नये असं स्टिकर आहे. पण असं असतं ना साहेब — छत्री पावसाच्या आधी लागते.", 1.2)]},

    # ---------------- CLIMAX ----------------
    {"shot": "black", "min": 4.0, "card": "आठ महिन्यांनंतर · कुमार हाइट्स, विंग बी", "amb": "storm", "music": "dark",
     "sfx": [(0.5, "thunder")]},
    {"shot": "tower", "min": 4, "amb": "storm", "music": "dark", "sfx": [(1.0, "thunder")], "lines": [
        L("N", "पावसाळी रात्र. सातव्या मजल्यावर शारदा आजी आणि आठ वर्षांचा चिंटू.", 0.4),
        L("CHINTU", "आजी, चल ना खाली! आईसक्रीम!", 0.8)]},
    {"shot": "lift_in", "params": {"dark_at": 3.2}, "min": 6.5, "amb": "storm_in", "music": "dread",
     "sfx": [(0.2, "liftdoor"), (1.0, "hum"), (3.0, "clunk"), (3.3, "thunder")], "lines": [
        L("N", "लिफ्ट चालू होते… आणि सहाव्या-सातव्या मजल्यांच्या मधे थांबते.", 2.4)]},
    {"shot": "lift_dark", "min": 5, "amb": "storm_in", "music": "dread", "sfx": [(0.0, "heart")], "lines": [
        L("CHINTU", "आजी… आपण अडकलो…", 0.8),
        L("AAJI", "घाबरायचं नाही. मी आहे. आणि कुणीतरी येतंय. आपल्याला फक्त वाट बघायची.", 1.0)]},
    {"shot": "sticker", "params": {"night": 1}, "min": 3.5, "amb": "storm_in", "music": "dread", "sfx": [(0.0, "steps")], "lines": [
        L("N", "चिंटूची आई, मनीषा, धावत येते. आणि तिचं लक्ष जातं — दाराजवळच्या स्टिकरवर.", 0.6)]},
    {"shot": "app", "params": {"screen": "qr"}, "min": 4, "amb": "storm_in", "music": "dread",
     "sfx": [(1.0, "beep"), (3.8, "tap"), (4.2, "ring1")], "lines": [
        L("N", "स्कॅन. लॉगिन नाही. काहीही नाही. फक्त एक मोठं लाल बटण.", 2.4)]},
    {"shot": "phone_call", "params": {"mode": "answered", "name": "बचाव पथक"}, "min": 4, "amb": "storm_in", "music": "dread", "lines": [
        L("MANISHA", "लिफ्ट बंद पडली आहे! माझी आई आणि मुलगा आत आहेत!", 0.4),
        L("RESCUE", "ताई, घाबरू नका. पत्ता सांगा. आम्ही निघतोय.", 0.8)]},
    {"shot": "callback", "min": 4, "amb": "rain_soft", "music": "hope", "lines": [
        L("N", "बारा वर्षांपूर्वी फोन वाजत राहिला होता.", 0.6),
        L("N", "आज… तो पहिल्या रिंगलाच उचलला गेला.", 1.4)]},
    {"shot": "siren", "min": 4, "amb": "home", "music": "urgent", "sfx": [(0.0, "siren")], "lines": [
        L("N", "त्याच क्षणी, सुनीताच्या फोनवर सायरन. ‘मी हे हाताळते आहे’ — दाबेपर्यंत तो थांबत नाही.", 0.6),
        L("SUNITA", "राजू, कुमार हाइट्स, बी विंग. सातवा. लिफ्ट अडकली, आत आजी आणि मूल. जवळ आहेस का?", 0.4),
        L("RAJU_P", "दोन किलोमीटरवर, ताई. निघालोय.", 0.6)]},
    {"shot": "bike_rain", "min": 5.5, "amb": "storm", "music": "urgent", "sfx": [(0.0, "bike"), (2.5, "thunder")]},
    {"shot": "lift_dark", "params": {"calm": 1}, "min": 4.5, "amb": "storm_in", "music": "urgent", "sfx": [(1.5, "steps")], "lines": [
        L("N", "अंधारात आजी पोथीतली ओळ म्हणते. चिंटूचा श्वास हळूहळू शांत होतो.", 1.0)]},
    {"shot": "corridor", "min": 4, "amb": "storm_in", "music": "urgent", "lines": [
        L("RAJU", "ताई, आता आम्ही आहोत. फोन करून बरं केलंत.", 0.8),
        L("N", "नियमांनुसार. सावकाश. सुरक्षित. कोणतीही घाई नाही.", 1.0)]},
    {"shot": "door_open", "min": 5, "amb": "rain_soft", "music": "release", "sfx": [(0.3, "liftdoor")], "lines": [
        L("CHINTU", "आई! आजी म्हणाली कुणीतरी येतंय. आणि खरंच आलं!", 1.2)]},
    {"shot": "aaji_raju", "min": 5, "amb": "rain_soft", "music": "release", "lines": [
        L("AAJI", "बाळा, तुझं नाव काय?", 0.5),
        L("RAJU", "राजू पवार, आजी.", 0.6),
        L("AAJI", "या लिफ्टवर तुझं नाव नाही.", 0.6),
        L("RAJU", "फोनमध्ये आहे, आजी. प्रत्येक पायरीवर. मी काय केलं, कधी केलं — सगळं.", 1.4)]},

    # ---------------- EPILOGUE ----------------
    {"shot": "rooftop", "min": 6, "card": "एक महिन्यानंतर", "amb": "evening", "music": "end", "lines": [
        L("N", "सूर्यास्त. ऑफिसची गच्ची. साहेब शहराकडे बघतात — असंख्य इमारती, प्रत्येकात एक लिफ्ट.", 1.2),
        L("SAHEB", "आधी फोन वाजत राहायचा… आणि कुणी उचलायचं नाही.", 0.8),
        L("SAHEB", "आता कुणीतरी उचलतं. आणि उचलणाऱ्याचं नावही माहीत असतं.", 2.0)]},
    {"shot": "end_title", "min": 11, "amb": "evening", "music": "end"},
    {"shot": "credits", "min": 7, "amb": "none", "music": "end_tail"},
]
