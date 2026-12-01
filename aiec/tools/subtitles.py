# -*- coding: utf-8 -*-
"""SRT writer shared by the proof and the full film."""


def ts(t):
    t = max(0.0, t)
    h, rem = divmod(int(round(t * 1000)), 3600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def write_srt(lines, path, max_chars=42):
    """lines: dicts with start, end, text (+ optional who label already resolved)."""
    out = []
    for i, l in enumerate(lines, 1):
        words, rows, cur = l["text"].split(), [], ""
        for w in words:  # wrap to <= 2 rows for 9:16 phones
            if len(cur) + len(w) + 1 > max_chars and cur:
                rows.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        rows.append(cur)
        if len(rows) > 2:
            half = (len(words) + 1) // 2
            rows = [" ".join(words[:half]), " ".join(words[half:])]
        end = l["end"] + 0.2
        if i < len(lines):
            end = min(end, lines[i]["start"] - 0.04)
        out.append(f"{i}\n{ts(l['start'])} --> {ts(end)}\n" + "\n".join(rows) + "\n")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    return path
