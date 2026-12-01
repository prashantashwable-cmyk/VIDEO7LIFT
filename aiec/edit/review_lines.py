# -*- coding: utf-8 -*-
"""Script-approval list for the built chapters: every spoken line with its source.

    python3 aiec/edit/review_lines.py ch00 ch01 ch02 ch03   -> aiec/edit/REVIEW_LINES.md

blueprint = verbatim from the production blueprint (no approval needed beyond the blueprint)
derived   = narration turned from a blueprint description (quoted) — needs approval
proof     = written for the 60 s proof — needs approval
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
WHO = {"NARRATOR_M": "निवेदक", "NARRATOR_F": "निवेदिका", "RAJESH": "राजेश सर", "POOJA_PHONE": "पूजा (फोनवर)",
       "POOJA": "पूजा", "VIKRAM": "विक्रम", "SANTOSH": "संतोष", "DESHMUKH": "देशमुख काका", "AMIT": "अमित",
       "ROHAN": "रोहन", "MAHESH": "महेश", "SNEHA": "स्नेहा", "ASHOK": "अशोक", "SUNIL": "सुनील", "KAVITA": "कविता",
       "CUSTOMER": "ग्राहक"}


def mmss(t):
    return f"{int(t // 60):02d}:{t % 60:05.2f}"


def main():
    seqs = sys.argv[1:] or sorted(d for d in os.listdir(os.path.join(ROOT, "aiec", "build"))
                                  if d.startswith("ch") and os.path.exists(os.path.join(ROOT, "aiec", "build", d, "timeline.json")))
    out = ["# Script review — lines in the built chapters", "",
           "`blueprint` = verbatim from the blueprint · `derived` = narration made from a blueprint description "
           "(quoted; **needs approval**) · `proof` = written for the 60 s proof (**needs approval**).", ""]
    counts = {}
    offset = 0.0
    for sq in seqs:
        tl = json.load(open(os.path.join(ROOT, "aiec", "build", sq, "timeline.json"), encoding="utf-8"))
        out += [f"## {sq.upper()}  (film {mmss(offset)}–{mmss(offset + tl['total'])})", "",
                "| film time | shot | speaker | line | source | from blueprint description |", "|---|---|---|---|---|---|"]
        for s in tl["shots"]:
            for l in s["lines"]:
                src = l["src"]
                counts[src] = counts.get(src, 0) + 1
                basis = (l.get("basis") or "").replace("|", "/")
                mark = f"**{src}**" if src != "blueprint" else src
                out.append(f"| {mmss(offset + l['start'])} | {s['id']} | {WHO.get(l['who'], l['who'])} | {l['text']} | {mark} | {basis} |")
        out.append("")
        offset += tl["total"]
    out.insert(4, "Totals: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())) + ".")
    out.insert(5, "")
    p = os.path.join(HERE, "REVIEW_LINES.md")
    open(p, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("wrote", p, counts)


if __name__ == "__main__":
    main()
