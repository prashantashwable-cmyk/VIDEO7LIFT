# -*- coding: utf-8 -*-
"""Character build specs: the character bible (production/characters.py) turned into
MakeHuman parameters.  One spec per CHAR_ID; change a value -> rebuild -> every shot
that links the character .blend picks it up (consistency rule).

race      : MakeHuman ethnic mix (its 'asian' = East Asian). South-Asian faces come from
            a caucasian/african mix; skin colour comes separately from skin_tone.
skin_tone : 0 = MakeHuman light texture, 1 = dark texture (blended in the shader).
clothes   : (kind, asset) from the CC0 system pack; tints recolour while keeping folds.
details   : extra MakeHuman targets {relative path: weight} for individual faces.

Wardrobe limits of the CC0 system pack (no saree, kurta, helmet, headset, hi-vis vest):
closest garments are used and the missing items are listed as props in PROPS_TODO.
"""

INDIAN = {"caucasian": 0.58, "african": 0.30, "asian": 0.12}
BLACK_HAIR = (0.035, 0.03, 0.028)
M_BROW, F_BROW = "eyebrow002", "eyebrow006"


def _s(**kw):
    kw.setdefault("race", INDIAN)
    kw.setdefault("eye_color", "brown")
    kw.setdefault("brow_color", (0.05, 0.04, 0.035))
    kw.setdefault("eyebrows", M_BROW if kw["gender"] >= 0.5 else F_BROW)
    return kw


SPECS = {
    "CHAR_RAJESH": _s(
        id="CHAR_RAJESH", gender=1.0, age_years=50, height_m=1.74, muscle=0.5, weight=0.62,
        skin_tone=0.72, hair="short02", hair_color=(0.24, 0.235, 0.23), brow_color=(0.09, 0.08, 0.075),
        clothes=[("clothes", "male_elegantsuit01"), ("clothes", "shoes04")],
        tints={"male_elegantsuit01": (0.07, 0.10, 0.19)},
        details={"head/head-oval.target.gz": 0.4, "nose/nose-scale-horiz-incr.target.gz": 0.25,
                 "chin/chin-width-incr.target.gz": 0.2, "head/head-fat-incr.target.gz": 0.2}),
    "CHAR_VIKRAM": _s(
        id="CHAR_VIKRAM", gender=1.0, age_years=40, height_m=1.76, muscle=0.55, weight=0.62,
        skin_tone=0.66, hair="short04", hair_color=BLACK_HAIR, eyebrows="eyebrow010",
        props=["phone"],
        clothes=[("clothes", "male_casualsuit01"), ("clothes", "shoes01")],
        details={"head/head-rectangular.target.gz": 0.5, "head/head-scale-vert-incr.target.gz": 0.2,
                 "nose/nose-scale-vert-incr.target.gz": 0.3, "eyebrows/eyebrows-angle-down.target.gz": 0.5}),
    "CHAR_SANTOSH": _s(
        id="CHAR_SANTOSH", gender=1.0, age_years=31, height_m=1.70, muscle=0.62, weight=0.45,
        skin_tone=0.82, hair="short01", hair_color=BLACK_HAIR,
        props=["helmet", "phone"],
        clothes=[("clothes", "male_worksuit01"), ("clothes", "shoes03")],
        tints={"male_worksuit01": (0.06, 0.09, 0.17)},
        details={"head/head-oval.target.gz": 0.2, "chin/chin-prominent-incr.target.gz": 0.2}),
    "CHAR_SNEHA": _s(
        id="CHAR_SNEHA", gender=0.0, age_years=33, height_m=1.60, muscle=0.45, weight=0.5,
        skin_tone=0.78, hair="braid01", hair_color=BLACK_HAIR,
        clothes=[("clothes", "female_elegantsuit01"), ("clothes", "shoes04")],
        tints={"female_elegantsuit01": (0.36, 0.08, 0.11), "shoes04": (0.03, 0.03, 0.035)},
        details={"head/head-oval.target.gz": 0.5, "mouth/mouth-lowerlip-volume-incr.target.gz": 0.3}),
    "CHAR_POOJA": _s(
        id="CHAR_POOJA", gender=0.0, age_years=27, height_m=1.58, muscle=0.45, weight=0.45,
        skin_tone=0.76, hair="ponytail01", hair_color=BLACK_HAIR,
        props=["headset"],
        clothes=[("clothes", "female_elegantsuit01"), ("clothes", "shoes04")],
        tints={"female_elegantsuit01": (0.08, 0.22, 0.30), "shoes04": (0.03, 0.03, 0.035)},
        details={"head/head-round.target.gz": 0.3, "mouth/mouth-upperlip-volume-incr.target.gz": 0.2}),
    "CHAR_ROHAN": _s(
        id="CHAR_ROHAN", gender=1.0, age_years=31, height_m=1.75, muscle=0.55, weight=0.45,
        skin_tone=0.64, hair="short02", hair_color=BLACK_HAIR,
        clothes=[("clothes", "male_elegantsuit01"), ("clothes", "shoes04")],
        tints={"male_elegantsuit01": (0.10, 0.10, 0.11)},
        details={"head/head-invertedtriangular.target.gz": 0.3, "chin/chin-width-decr.target.gz": 0.2}),
    "CHAR_AMIT": _s(
        id="CHAR_AMIT", gender=1.0, age_years=34, height_m=1.73, muscle=0.66, weight=0.42,
        skin_tone=0.84, hair="short01", hair_color=BLACK_HAIR, eyebrows="eyebrow007",
        clothes=[("clothes", "male_casualsuit05"), ("clothes", "shoes03")],
        details={"head/head-triangular.target.gz": 0.45, "head/head-scale-horiz-decr.target.gz": 0.25,
                 "mouth/mouth-scale-horiz-incr.target.gz": 0.3, "eyebrows/eyebrows-angle-up.target.gz": 0.3}),
    "CHAR_MAHESH": _s(
        id="CHAR_MAHESH", gender=1.0, age_years=42, height_m=1.71, muscle=0.5, weight=0.72,
        skin_tone=0.78, hair="short01", hair_color=BLACK_HAIR,
        clothes=[("clothes", "male_worksuit01"), ("clothes", "shoes03")],
        tints={"male_worksuit01": (0.25, 0.24, 0.20)},
        details={"head/head-fat-incr.target.gz": 0.4, "head/head-round.target.gz": 0.3}),
    "CHAR_ASHOK": _s(
        id="CHAR_ASHOK", gender=1.0, age_years=45, height_m=1.72, muscle=0.55, weight=0.58,
        skin_tone=0.7, hair="short02", hair_color=(0.06, 0.055, 0.05),
        clothes=[("clothes", "male_casualsuit03"), ("clothes", "shoes01")],
        details={"head/head-rectangular.target.gz": 0.4, "chin/chin-width-incr.target.gz": 0.3}),
    "CHAR_DESHMUKH": _s(
        id="CHAR_DESHMUKH", gender=1.0, age_years=65, height_m=1.66, muscle=0.35, weight=0.55,
        skin_tone=0.6, hair="short02", hair_color=(0.5, 0.5, 0.48), brow_color=(0.4, 0.38, 0.36),
        props=["spectacles", "phone"],
        clothes=[("clothes", "male_casualsuit01"), ("clothes", "shoes01")],
        tints={"male_casualsuit01": (0.62, 0.58, 0.50)},
        details={"head/head-oval.target.gz": 0.3, "head/head-age-incr.target.gz": 0.4}),
    "CHAR_KAVITA": _s(
        id="CHAR_KAVITA", gender=0.0, age_years=33, height_m=1.59, muscle=0.45, weight=0.52,
        skin_tone=0.8, hair="long01", hair_color=BLACK_HAIR,
        clothes=[("clothes", "female_elegantsuit01"), ("clothes", "shoes04")],
        tints={"female_elegantsuit01": (0.22, 0.10, 0.25), "shoes04": (0.03, 0.03, 0.035)},
        details={"head/head-diamond.target.gz": 0.3}),
    "CHAR_SUNIL": _s(
        id="CHAR_SUNIL", gender=1.0, age_years=43, height_m=1.75, muscle=0.5, weight=0.6,
        skin_tone=0.62, hair="short02", hair_color=(0.17, 0.165, 0.16), eyebrows="eyebrow009",
        clothes=[("clothes", "male_casualsuit05"), ("clothes", "shoes03")],
        tints={"male_casualsuit05": (0.26, 0.18, 0.11)},
        details={"head/head-invertedtriangular.target.gz": 0.45, "head/head-age-incr.target.gz": 0.2,
                 "nose/nose-scale-horiz-incr.target.gz": 0.4}),
}

# Supporting cast (not in the cast sheet): residents for the society lobby.
SUPPORT = {
    "SUP_RES_1": _s(  # senior resident
        id="SUP_RES_1", gender=1.0, age_years=70, height_m=1.65, muscle=0.35, weight=0.72,
        skin_tone=0.86, hair="short01", hair_color=(0.62, 0.62, 0.6), brow_color=(0.5, 0.48, 0.46),
        clothes=[("clothes", "male_casualsuit03"), ("clothes", "shoes01")],
        tints={"male_casualsuit03": (0.42, 0.40, 0.33)},
        details={"head/head-age-incr.target.gz": 0.5, "head/head-round.target.gz": 0.3}),
    "SUP_RES_2": _s(  # resident, trapped in the lift with her son
        id="SUP_RES_2", gender=0.0, age_years=42, height_m=1.57, muscle=0.4, weight=0.6,
        skin_tone=0.82, hair="bob01", hair_color=BLACK_HAIR,
        clothes=[("clothes", "female_elegantsuit01"), ("clothes", "shoes04")],
        tints={"female_elegantsuit01": (0.20, 0.23, 0.13), "shoes04": (0.03, 0.03, 0.035)},
        details={"head/head-round.target.gz": 0.3}),
    "SUP_RES_3": _s(  # young resident
        id="SUP_RES_3", gender=1.0, age_years=22, height_m=1.72, muscle=0.55, weight=0.42,
        skin_tone=0.76, hair="short03", hair_color=BLACK_HAIR,
        clothes=[("clothes", "male_casualsuit05"), ("clothes", "shoes03")],
        tints={"male_casualsuit05": (0.10, 0.12, 0.18)},
        details={"head/head-oval.target.gz": 0.3}),
    "SUP_RES_4": _s(  # child, trapped in the lift with SUP_RES_2
        id="SUP_RES_4", gender=1.0, age_years=10, height_m=1.36, muscle=0.45, weight=0.45,
        skin_tone=0.8, hair="short02", hair_color=BLACK_HAIR,
        clothes=[("clothes", "male_casualsuit03"), ("clothes", "shoes03")],
        tints={"male_casualsuit03": (0.14, 0.22, 0.32)}),
}

ALL_SPECS = {**SPECS, **SUPPORT}

PROPS_TODO = {  # bible items the CC0 system pack has no garment for and props.py does not build yet
    "CHAR_SANTOSH": ["tool bag"],
    "CHAR_AMIT": ["safety helmet (props.helmet can be reused)", "reflective vest"],
    "CHAR_ASHOK": ["safety helmet (props.helmet can be reused)"],
    "CHAR_SNEHA": ["saree (bible: saree or formal dress; formal dress used)"],
    "CHAR_DESHMUKH": ["white kurta (cream shirt + trousers used)"],
}
