"""Content pass: make the expression on stage follow the text (spec P5 / FR-5).

For every dialogue line whose text carries a strong emotional cue (see sprite_gap_list.CUES,
EXCLUDE, STRONG_MIN) and whose speaker is on stage with a different expression, insert

    show <tag> <target>    # context-pass: "<cue>"

right before the line. Target = the character's own emotion when it is drawn, else the
closest drawn one (sprite_gap_list.closest). Weak single-word cues never drive an edit;
they stay in evidence/ARTIST_GAP_LIST.md for a human read.

Skips: speaker not on stage (voice-only lines), lines with say-attributes (`tag attr "..."`),
lines whose cue emotion already matches, lines already preceded by the same show (idempotent).

Usage: python tools/sprite_context_pass.py [--apply]   (default: dry run, prints the edits)
"""
from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path

import sprite_gap_list as gl
import sprite_palette as sp

ROOT = Path(__file__).resolve().parents[1]


def plan(pal):
    usage, wished, notes = gl.scan(pal)
    best = {}   # one expression per dialogue line: the longest cue wins, a drawn emotion breaks ties
    for who, emo, rel, ln, label, said, now, cue in wished + notes:
        if now is None or len(cue) < gl.STRONG_MIN:
            continue
        have = set(pal[who]["emotions"]) | set(pal[who]["irregular"])
        target = emo if emo in have else gl.closest(who, emo, pal, fallback=False)
        if target is None or target == now:
            continue
        rank = (len(cue), emo in have)
        if (rel, ln) not in best or rank > best[(rel, ln)][0]:
            best[(rel, ln)] = (rank, (rel, ln, who, target, cue, said, now, "drawn" if emo in have else "closest"))
    edits = [v[1] for v in best.values()]
    return edits


def target_attr(tag, target, pal):
    """Attribute to write after `show <tag>`: the bare name scripts already use (`dn neutral`),
    else the NTalk frame (`dn eatNTalk`) -- the stage opens the mouth on the line itself."""
    e = pal[tag]["emotions"].get(target)
    for cand in (e.get("ntalk") if e else None, e.get("alias") if e else None, pal[tag]["irregular"].get(target)):
        if cand and cand.startswith(tag + " ") and len(cand) > len(tag) + 1:
            return cand.split(" ", 1)[1]
    return target


def apply(edits, pal, do_apply):
    by_file = defaultdict(list)
    for rel, ln, tag, target, cue, said, now, src in edits:
        by_file[rel].append((ln, tag, target_attr(tag, target, pal), cue))
    changed = 0
    for rel, rows in sorted(by_file.items()):
        path = ROOT / rel
        lines = path.read_bytes().decode("utf-8-sig").split("\n")
        eol = "\r" if lines and lines[0].endswith("\r") else ""
        for ln, tag, target, cue in sorted(rows, reverse=True):
            i = ln - 1
            if not (0 <= i < len(lines)):
                continue
            # idempotent: same show already right above (ignoring blank lines / our comments)
            j = i - 1
            while j >= 0 and (lines[j].strip() == "" or lines[j].strip().startswith("# context-pass") or lines[j].strip().startswith("# reaction-pass")):
                j -= 1
            want = f"show {tag} {target}"
            if j >= 0 and lines[j].strip().startswith(want):
                continue
            indent = lines[i][: len(lines[i]) - len(lines[i].lstrip())]
            lines[i:i] = [f"{indent}{want}    # context-pass: \"{cue}\"{eol}"]
            changed += 1
        if do_apply:
            path.write_bytes("\n".join(lines).encode("utf-8"))
    return changed


def main():
    do_apply = "--apply" in sys.argv
    reg = sp.registry()
    pal = sp.palette(reg)
    edits = plan(pal)
    if not do_apply:
        for rel, ln, tag, target, cue, said, now, src in edits:
            print(f"{rel}:{ln}  {tag}: {now} -> {target} ({src})  cue={cue!r}  \"{said}\"")
        print(f"-- {len(edits)} candidate edits (dry run; add --apply to write)")
        return
    n = apply(edits, pal, True)
    print(f"applied {n} show lines")
    again = plan(sp.palette(sp.registry()))
    left = apply(again, pal, False)
    print(f"idempotency check: {left} edits would still apply (expected 0)")


if __name__ == "__main__":
    main()
