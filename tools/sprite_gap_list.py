"""Generate specs/sprite-direction/evidence/ARTIST_GAP_LIST.md (spec FR-6).

Per character:
  (a) one-sided mouth sets (Talk without NTalk = mouth cannot close, NTalk without Talk
      = mouth cannot open), plus irregular frames that fit no emotion set;
  (b) wished-for emotions with no frames and the script lines that wanted them.
      "Wanted" is a keyword heuristic over dialogue text (Vietnamese), so every row is a
      candidate for the content pass, not an assertion. Only rows whose character has
      zero frames for the emotion are artist gaps; the rest are listed separately as
      content notes (the frames exist, the script just does not use them there).
Usage: python tools/sprite_gap_list.py   (idempotent; writes the markdown)
"""
from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path

import sprite_palette as sp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "specs" / "sprite-direction" / "evidence" / "ARTIST_GAP_LIST.md"

SHOW_RE = re.compile(r'^\s*show\s+([A-Za-z0-9_]+)\s+([A-Za-z0-9_]+)', re.M)
HIDE_RE = re.compile(r'^\s*hide\s+([A-Za-z0-9_]+)', re.M)
# speaker line, with optional say-attributes: `tag attr "text"` / `tag "text"`
SAY_RE = re.compile(r'^\s*(pl|dn|gk|cd)(?:\s+([A-Za-z0-9_]+))?\s+"(.*)"\s*$', re.M)
LABEL_RE = re.compile(r'^\s*label\s+([A-Za-z0-9_]+)', re.M)

# emotion -> cues in dialogue text (lowercased, Vietnamese diacritics kept)
CUES = {
    "laugh": ["cười", "haha", "hihi", "khặc khặc", "kk", "=))", ":))", "lol"],
    "smile": ["mỉm cười", "cười tươi"],
    "angry": ["giận", "tức", "gầm lên", "đổ lửa", "mất bình tĩnh"],
    "ragebaited": ["câu view", "ragebait", "câu tương tác"],
    "annoyed": ["bực", "khó chịu", "đứt tay"],
    "sad": ["buồn", "khóc", "tủi thân", "ủ rũ", "nước mắt", "tâm trạng"],
    "sadden": ["buồn", "khóc", "ủ rũ"],
    "scared": ["sợ", "hoảng", "kinh hoàng", "rùng mình", "há hốc"],
    "surprised": ["ngạc nhiên", "hả", "ơ kìa", "trời ơi", "wow", "woww"],
    "wowed": ["wow", "tuyệt vời", "đỉnh", "xịn"],
    "thinking": ["nghĩ", "ừm", "hmm", "để xem", "à ừ"],
    "ponder": ["nghĩ", "để xem", "hmm"],
    "confused": ["bối rối", "khó hiểu", "gì vậy", " sao nữa"],
    "flustered": ["ngượng", "đỏ mặt", "bí", "không biết nói"],
    "begging": ["năn nỉ", "xin đó", "làm ơn", "xin xỏ"],
    "enthusiast": ["thích quá", "vui", "hay quá", "tuyệt", "zui"],
    "fakecry": ["khóc", "hức"],
    "eating": ["ăn", "đói", "ngon"],
}
CUE_ORDER = list(CUES)
# phrases that contain a cue but mean the opposite / a different thing
EXCLUDE = ["không đói", "buồn ngủ", "không sợ", "không giận", "không buồn", "chả sợ", "chả buồn",
           "không vui", "đừng cười", "không cười", "không thích", "không ăn", "chưa ăn"]
# cues long enough to drive an automatic `show` (single short words only feed the review list)
STRONG_MIN = 5
# near-synonyms across the four characters' vocabularies: the first member the character
# actually has is the "closest drawn" expression offered for a wished-for emotion
GROUPS = [
    ["neutral", "neu", "normal"],
    ["smile", "laugh", "sweatylaugh", "glasslaugh", "glasssmile", "smug"],
    ["enthusiast", "wowed", "surprised"],
    ["thinking", "ponder", "glasthinking", "glassfocused", "avoidant"],
    ["confused", "awkward"],
    ["flustered", "fluster", "sweaty", "sweaty2"],
    ["sad", "sadden", "postcry", "fakecry"],
    ["angry", "firey", "mad"],
    ["smug", "laugh", "ragebaited", "glassragebaited"],
    ["annoyed", "glassannoyed", "cringe", "cringeandconcerned", "caughtredhanded"],
    ["scared", "sorry"],
    ["begging", "glassneutral"],
    ["eating", "eat"],
]


def closest(tag, emo, pal):
    have = set(pal[tag]["emotions"]) | set(pal[tag]["irregular"])
    for g in GROUPS:
        if emo in g:
            for m in g:
                if m != emo and m in have:
                    return m
    return "neutral" if "neutral" in have else (sorted(have)[0] if have else None)


def scripts():
    return sorted((ROOT / "game" / "scripts").rglob("*.rpy"))


def scan(pal):
    """Return usage counts, wished rows, content notes, per character."""
    usage = defaultdict(lambda: defaultdict(int))
    wished = []   # (char, emotion, file, line, label, text)
    notes = []    # same shape, emotion IS drawn
    for path in scripts():
        text = path.read_bytes().decode("utf-8-sig", "replace")
        rel = path.relative_to(ROOT).as_posix()
        cur, label = {}, "?"
        for ln, line in enumerate(text.splitlines(), 1):
            m = LABEL_RE.match(line)
            if m:
                label = m.group(1)
            m = SHOW_RE.match(line)
            if m and m.group(1) in pal:
                cur[m.group(1)] = m.group(2).lower()
                usage[m.group(1)][m.group(2).lower()] += 1
                continue
            m = HIDE_RE.match(line)
            if m:
                cur.pop(m.group(1), None)
                continue
            m = SAY_RE.match(line)
            if not m:
                continue
            who, attr, said = m.group(1), m.group(2), m.group(3).lower()
            if attr and attr.lower() not in ("narrator",) and not said.strip():
                continue
            if attr:
                cur[who] = attr.lower()
            have = set(pal[who]["emotions"]) | set(pal[who]["irregular"])
            now = cur.get(who)
            if any(x in said for x in EXCLUDE):
                continue
            for emo, cues in CUES.items():
                hit = [c for c in cues if c in said]
                if hit:
                    row = (who, emo, rel, ln, label, said.strip()[:70], now, max(hit, key=len))
                    (notes if emo in have else wished).append(row)
    return usage, wished, notes


def main():
    reg = sp.registry()
    pal = sp.palette(reg)
    usage, wished, notes = scan(pal)
    L = ["# Artist gap list — sprites", "",
         "Generated by `tools/sprite_gap_list.py` (do not edit by hand). Source: image registry + `game/scripts/**` dialogue.",
         "Mouth policy: a line while speaking uses `<char> <emotion>Talk`; the frame used when silent is `<char> <emotion>NTalk`.",
         "", "## (a) Frame gaps per character", ""]
    total_gap = 0
    for tag in sp.TAGS:
        p = pal[tag]
        no_close = sorted(e for e, v in p["emotions"].items() if v["talk"] and not v["ntalk"])
        no_open = sorted(e for e, v in p["emotions"].items() if v["ntalk"] and not v["talk"])
        only_static = sorted(e for e, v in p["emotions"].items() if v["static"] and not v["talk"] and not v["ntalk"])
        full = sorted(e for e, v in p["emotions"].items() if v["talk"] and v["ntalk"])
        total_gap += len(no_close) + len(no_open)
        L += [f"### {tag}", "",
              "| Set | Count | Emotions |", "|---|---|---|",
              f"| complete (Talk + NTalk) | {len(full)} | {', '.join(full) or '—'} |",
              f"| **missing NTalk (mouth cannot close)** | {len(no_close)} | {', '.join(no_close) or '—'} |",
              f"| **missing Talk (mouth cannot open)** | {len(no_open)} | {', '.join(no_open) or '—'} |",
              f"| static only | {len(only_static)} | {', '.join(only_static) or '—'} |",
              f"| irregular frames (no suffix) | {len(p['irregular'])} | {', '.join(p['irregular']) or '—'} |", ""]
    L += [f"**Draw first: {total_gap} NTalk/Talk frames** (the rows in bold). Until they exist the game keeps the mouth moving on Talk-only emotions and still on NTalk-only ones.", "",
          "## (b) Emotions the text asks for that the character has no frames for", "",
          "Keyword heuristic over dialogue (candidates for the content pass — verify by reading the line). `showing` = expression on stage at that line.", ""]
    if not wished:
        L += ["(none found)"]
    by = defaultdict(list)
    for who, emo, rel, ln, label, said, now, _cue in wished:
        by[(who, emo)].append((rel, ln, label, said, now))
    L += ["| Character | Wanted emotion | Lines | Closest drawn (use now) | First location | Showing |", "|---|---|---|---|---|---|"]
    for (who, emo), rows in sorted(by.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        rel, ln, label, said, now = rows[0]
        L.append(f"| {who} | **{emo}** (no frames) | {len(rows)} | {closest(who, emo, pal)} | `{rel}:{ln}` ({label}) | {now or '—'} |")
    L += ["", f"**Draw next: {len(by)} emotion sets** above (one Talk + one NTalk each). Until then the content pass uses the *Closest drawn* column.", "",
          "<details><summary>Every wished-for line</summary>", ""]
    for who, emo, rel, ln, label, said, now, _cue in wished:
        L.append(f"- `{rel}:{ln}` {who} wants **{emo}** (showing {now or '—'}): \"{said}\"")
    L += ["", "</details>", "",
          "## Content notes — frames exist, line does not use them", "",
          "Not an artist gap: the character has the emotion; the script shows something else at that line. Input for the Phase 3 content pass.", ""]
    byn = defaultdict(list)
    for who, emo, rel, ln, label, said, now, _cue in notes:
        byn[(who, emo)].append((rel, ln, now))
    if byn:
        L += ["| Character | Emotion | Lines | Example |", "|---|---|---|---|"]
        for (who, emo), rows in sorted(byn.items(), key=lambda kv: (-len(kv[1]), kv[0])):
            rel, ln, now = rows[0]
            L.append(f"| {who} | {emo} | {len(rows)} | `{rel}:{ln}` (showing {now or '—'}) |")
    else:
        L += ["(none)"]
    L += ["", "## Unused frames", "", "Drawn emotions with zero `show` in the scripts (candidates for reuse by the content pass before commissioning new art).", ""]
    for tag in sp.TAGS:
        have = set(pal[tag]["emotions"]) | set(pal[tag]["irregular"])
        unused = sorted(h for h in have if usage[tag].get(h, 0) == 0)
        L.append(f"- **{tag}**: {len(unused)} unused of {len(have)} — {', '.join(unused) or '—'}")
    L.append("")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    sp.write(OUT, "\n".join(L))
    print(f"wrote {OUT} ({len(L)} lines): gaps={total_gap} wished={len(wished)} notes={len(notes)}")


if __name__ == "__main__":
    main()
