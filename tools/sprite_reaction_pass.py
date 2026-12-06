"""Phase 3 — scripted story-beat reactions (spec FR-3).

A keyword pass over `game/scripts/**` that inserts a `show <tag> <emotion> at <slot>, <reaction>`
line right before the dialogue / narration line that calls for it.  Everything the automatic
stage already does (mouth on the speaker, closed mouths on listeners, dimming, breathing) is
left alone; this only adds the one-shot reaction transforms from `game/transforms/effects.rpy`
at story beats, and swaps in a drawn expression the beat asks for when the character has it.

Each inserted line ends with `# reaction-pass: "<cue>"` so a reader can check the cue against
the line, and the pass is idempotent (a line that already has a reaction right above it is
skipped).  Reactions are spaced out (COOLDOWN dialogue lines per character).

Usage: python tools/sprite_reaction_pass.py            (dry run: lists candidates)
       python tools/sprite_reaction_pass.py --apply    (writes, CRLF/LF preserved per file)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import sprite_gap_list as gl
import sprite_normalize as nm
import sprite_palette as sp

ROOT = gl.ROOT
COOLDOWN = 4
HOME = nm.DEFAULT_SLOT
NARR_RE = re.compile(r'^\s*"(.*)"\s*(?:#.*)?$')
SHOW_RE = re.compile(r'^\s*show\s+(pl|dn|gk|cd)\s+([A-Za-z0-9_]+)(.*)$')
AT_RE = re.compile(r"\bat\s+(.*?)(?=\s+with\b|\s*#|$)")
WITH_RE = re.compile(r"\s+(with\b.*)$")
REACTIONS = {
    "nod", "nod_effect", "nod_slow", "nod_bounce", "shake_head", "breathing", "sway", "chewing",
    "drinking", "pop_expression", "bounce", "bounce_small", "jump", "shiver", "shake_effect",
    "surprised", "flustered", "sad_droop", "laugh", "angry_shake", "flinch", "lean_in", "look_away",
    "sigh_drop", "wake_up", "sleeping", "dozing", "shake_fade", "health_shake", "stamp_slam",
}
NAMES = {"pl": ["phong"], "dn": ["nghĩa", "nghia"], "gk": ["khiếu", "khieu"]}

# (regex over the lowercased line, reaction, emotion)  emotion None = keep what is on stage;
# a name = switch to that expression when the character has it (else the closest drawn one).
DIALOGUE = [
    (r"\(gật đầu\)|gật đầu|gật gù", "nod", None),
    (r"lắc đầu", "shake_head", None),
    (r"\(né tránh ánh nhìn\)|né tránh|quay đi|lảng tránh|tránh né", "look_away", "avoidant"),
    (r"\(cười\)|\blol\b|=\)\)|:\)\)|khặc khặc|cười lớn|cười phá|cười ầm", "laugh", "laugh"),
    (r"haha|ha ha|hihi|\bkhọt\b", "laugh", "laugh"),
    (r"\(gật gù\)", "bounce", None),
    (r"\(giơ tay ok lên\)|giơ tay ok", "bounce", "smile"),
    (r"\(hơi nhướn mày\)|nhướn mày|phàn nàn|than phiền", "look_away", "annoyed"),
    (r"khó chịu|bực mình|đứt tay", "look_away", "annoyed"),
    (r"giật mình|hoảng cả người|đứng hình", "flinch", "surprised"),
    (r"trời ơi|ơ kìa|ơ kỳa|sao lại|không thể tin|ngạc nhiên|á\?\?|hả\?\?", "surprised", "surprised"),
    (r"rùng mình|run rẩy|lạnh gáy|gai người|ởn góc", "shiver", "scared"),
    (r"giận|tức |bực|máu quá|đổ lửa|nổi cáu|phát cuồng|đứt tay", "angry_shake", "angry"),
    (r"vui quá|phấn khích|\byay\b|nhảy cẫng|hay quá|tuyệt vời|đỉnh của chóp|xịn xò", "bounce", "enthusiast"),
    (r"lại đây|nói nhỏ|thì thầm|ghé tai|bí mật", "lean_in", None),
    (r"thở dài|\bhaiz\b|uổng phì|mệt thật|thôi thôi", "sigh_drop", None),
    (r"ủ rũ|tủi thân|mếu máo|chán quá|tấm tức", "sad_droop", "sad"),
    (r"\(gượng gạo\)|gượng gạo|cười gượng", "sigh_drop", "sweatylaugh"),
    (r"cười trừ|gượng cười", "sigh_drop", "sweatysmile"),
    (r"^thôi trêu|trêu nhiều|thôi đi|đừng trêu", "look_away", "annoyed"),
    (r"ngượng|đỏ mặt|bối rối|lúng túng|khó xử|xấu hổ|ấp úng", "flustered", "flustered"),
    (r"đổ mồ hôi|toát mồ hôi|mồ hôi", "flustered", "sweaty"),
    (r"đập bàn|nện bàn|dập bàn", "angry_shake", "angry"),
    (r"\(nhai\)|\bnhai\b", "chewing", None),
    (r"(?:^|\s)ừm+[.,…]|^ừm+$|\bmình nghĩ\b|\btao nghĩ\b|để xem|để coi|\bhmm\b", None, "thinking"),
    (r"\(mắt lờ đờ\)|\(vẫn nằm trên bàn|ngáy|ngủ gật|buồn ngủ|\bngáp\b", "wake_up", "wakingup"),
    (r"lau vội bằng tay áo|lau nước mắt", "sad_droop", "postcry"),
]
# (regex, reaction, emotion, who)  who: "named" = the single character named in the line AND
# acting (a line whose subject is the player "bạn" is skipped unless the beat is "của <name>"),
# "both" = pl + dn when both are on stage (the two friends), or a tag for a fixed character;
# "player" = the player's own reaction on a narration line that names "bạn" (the guard below
# does not apply, because here the player IS the actor).
NARRATION = [
    (r"cả nghĩa cũng thế|nghĩa.*cũng cười", "laugh", "laugh", "dn"),
    (r"phong[^.]{0,40}xấu hổ|phong[^.]{0,30}ngượng", "flustered", "flustered", "pl"),
    (r"xì hơi|ươn ướt|khóe mắt[^.]{0,20}ướt", "sad_droop", "sad", "named"),
    (r"gật đầu|gật gù", "nod", None, "named"),
    (r"lắc đầu", "shake_head", None, "named"),
    (r"cãi nhau|chí chóe|đấu đá|đánh nhau|tuần hành|trêu chọc", "angry_shake", None, "both"),
    (r"bật cười|cười trước|cười lớn|nhoẻn miệng cười|chọc cười", "laugh", "laugh", "named"),
    (r"xấu hổ|ngượng|đỏ mặt", "flustered", "flustered", "named"),
    (r"(?:phong|nghĩa|nghia|khiếu|khieu)[^.()]{0,30}(?:quay sang phía|quay qua phía|quay lại phía|nhìn sang)", "lean_in", None, "named"),
    (r"ngáy|ngủ gật|đổ gục|gục xuống|nằm lên bàn|nằm ra", "dozing", "sleeping", "gk"),
    (r"ngạc nhiên|bất ngờ|ồ một cái|ơ è", "surprised", "surprised", "named"),
    (r"giận|tức giận|sắp đánh|nổi cáu|đổ lửa", "angry_shake", "angry", "named"),
    (r"thở dài|uổng phì", "sigh_drop", None, "named"),
    (r"trở lại trạng thái vui vẻ|vui vẻ lại|cười tươi", "bounce", "smile", "named"),
    (r"nhướn mày|khó chịu|phàn nàn", "look_away", "annoyed", "named"),
    (r"tự nhiên có một bàn tay|bàn tay khác cũng đang với", "flinch", "shit", "player"),
    (r"suy nghĩ trong bạn|trong đầu bạn", None, "thinking", "player"),
]
COMPILED = [(re.compile(p), r, e) for p, r, e in DIALOGUE]
COMPILED_N = [(re.compile(p), r, e, w) for p, r, e, w in NARRATION]
NAME_RX = r"phong|nghĩa|nghia|khiếu|khieu"


def player_is_actor(said, m):
    """True when the cue's subject is the player (the narration's 'Bạn'), not a named sprite."""
    pre = said[max(0, m.start() - 14):m.start()]
    if "bạn" in pre and not re.search(NAME_RX, pre):
        return not re.search(r"của (?:%s)" % NAME_RX, said[m.end():m.end() + 30])
    return False


def same_group(a, b):
    return a == b or any(a in g and b in g for g in gl.GROUPS)


def _named(said):
    return [t for t, names in NAMES.items() if any(n in said for n in names)]


def plan(pal):
    have = {t: set(pal[t]["emotions"]) | set(pal[t]["irregular"]) for t in sp.TAGS}
    edits = []   # (rel, ln, tag, emotion, reaction, slot, cue, kind, text)
    for path in gl.scripts():
        lines = path.read_bytes().decode("utf-8-sig", "replace").replace("\r\n", "\n").split("\n")
        stage, last = {}, {}
        rel = path.relative_to(ROOT).as_posix()
        for i, line in enumerate(lines):
            s = line.strip()
            if s.startswith("scene ") or re.match(r"^scene\b", s):
                stage.clear()
                continue
            m = SHOW_RE.match(line)
            if m:
                tag, emo, rest = m.group(1), m.group(2), m.group(3)
                slot = None
                am = AT_RE.search(rest)
                if am:
                    for tok in nm.split_at(am.group(1)):
                        if tok in nm.SLOTS or tok in ("char_left", "char_center", "char_right", "char_teacher"):
                            slot = tok
                        elif tok.startswith("enter"):
                            slot = HOME[tag]
                if "reaction-pass" in rest or "context-pass" in rest:
                    # keep tracking, but never edit on top of a pass comment
                    pass
                stage[tag] = {"emo": emo, "slot": slot or stage.get(tag, {}).get("slot") or HOME[tag],
                              "reacted": "reaction-pass" in rest}
                continue
            hm = gl.HIDE_RE.match(line)
            if hm:
                stage.pop(hm.group(1), None)
                continue
            m = gl.SAY_RE.match(line)
            rules, who, kind = (COMPILED, None, "dialogue")
            if m:
                tag, said = m.group(1), m.group(3).lower()
            else:
                nm_ = NARR_RE.match(line)
                if not nm_:
                    continue
                rules, who, kind = COMPILED_N, None, "narration"
                said = nm_.group(1).lower()
                for rx, r, e, w in rules:
                    mt = rx.search(said)
                    if not mt:
                        continue
                    if w == "player":                 # the player's own beat: "bạn" is the actor
                        if "pl" in stage and re.search(r"\bbạn\b", said):
                            _add(edits, rel, i, "pl", e, r, stage, last, lines, have, mt.group(0), kind)
                        continue
                    if player_is_actor(said, mt):
                        continue
                    tags = []
                    if w == "named":
                        n = _named(said)
                        tags = n if len(n) == 1 else []
                    elif w == "both":
                        tags = [t for t in ("pl", "dn") if t in stage]
                        if len(tags) != 2:
                            tags = []
                    elif w in stage:
                        tags = [w]
                    for t in tags:
                        _add(edits, rel, i, t, e, r, stage, last, lines, have, mt.group(0), kind)
                continue
            for rx, r, e in rules:
                mt = rx.search(said)
                if not mt:
                    continue
                if tag not in stage:
                    break
                _add(edits, rel, i, tag, e, r, stage, last, lines, have, mt.group(0), kind)
                break
    return edits


def _add(edits, rel, i, tag, emo, reaction, stage, last, lines, have, cue, kind):
    cur = stage.get(tag)
    if cur is None:
        return
    if i - last.get(tag, -99) < COOLDOWN:
        return
    # idempotent: a reaction already sits right above this line (possibly after the other
    # character's reaction on the same narration line)
    for k in range(i - 1, max(-1, i - 4), -1):
        t = lines[k].strip()
        if t == "" or t.startswith("#"):
            continue
        pm = SHOW_RE.match(t)
        if not pm:
            break
        if "reaction-pass" in t:
            if pm.group(1) == tag:
                return
            continue
        if pm.group(1) == tag:
            am = AT_RE.search(pm.group(3))
            items = nm.split_at(am.group(1)) if am else []
            if any(it in REACTIONS and it != "breathing" for it in items):
                return
        break
    target = cur["emo"]
    source = "keep"
    if emo and emo != cur["emo"]:
        if emo in have.get(tag, ()):
            # a more specific frame already on stage (sleepingdrooling vs sleeping) stays
            if not cur["emo"].startswith(emo):
                target, source = emo, "drawn"
        else:
            c = gl.closest(tag, emo, _PAL[0], fallback=False)
            if c and c != cur["emo"]:
                target, source = c, f"closest:{emo}"
    if not reaction and target == cur["emo"]:
        return
    # irregular frames: the canonical image attribute (gk wakingupyawn -> wakingupYawn, palette
    # value "gk wakingupYawn"); regular emotions: the bare name, which sprite_alias_images.rpy
    # defines when no bare frame exists
    canon = _PAL[0][tag]["irregular"].get(target)
    if canon and canon.startswith(tag + " ") and len(canon) > len(tag) + 1:
        target = canon.split(" ", 1)[1]
    # only ever write a name the game can resolve: a registered image (canonical casing,
    # gk sleepingDrooling) or an alias image generated in sprite_alias_images.rpy
    res = _registered(tag, target)
    if res is None:
        return
    target = res
    text = lines[i].strip()[:72]
    edits.append((rel, i + 1, tag, target, reaction, cur["slot"], cue, kind, source, text))
    last[tag] = i


_PAL: list = [None]   # palette for the closest-drawn fallback, set by main()
_REG: list = [None, None]   # [registry {(tag, key): name}, {(tag, key)} alias-image keys]


def _registered(tag, attr):
    if _REG[0] is None:
        _REG[0] = sp.registry()
        alias = set()
        p = sp.GAME / "systems" / "sprite_alias_images.rpy"
        if p.exists():
            for m in re.finditer(r"^image\s+(\w+)\s+(\S+)\s*=", p.read_text(encoding="utf-8"), re.M):
                alias.add((m.group(1), m.group(2).lower()))
        _REG[1] = alias
    key = (tag, attr.lower())
    if key in _REG[0]:
        return _REG[0][key].split(" ", 1)[1]
    return attr if key in _REG[1] else None


def apply(edits):
    by = {}
    for e in edits:
        by.setdefault(e[0], []).append(e)
    for rel, rows in by.items():
        path = ROOT / rel
        raw = path.read_bytes().decode("utf-8-sig")
        eol = "\r\n" if "\r\n" in raw else "\n"
        lines = raw.replace("\r\n", "\n").split("\n")
        for _rel, ln, tag, emo, reaction, slot, cue, kind, source, _t in sorted(rows, reverse=True):
            i = ln - 1
            indent = lines[i][: len(lines[i]) - len(lines[i].lstrip())]
            j = i - 1
            while j >= 0 and (lines[j].strip() == "" or lines[j].strip().startswith("#")):
                j -= 1
            new = (f"show {tag} {emo} at {slot}, {reaction}" if reaction else f"show {tag} {emo} at {slot}") \
                + f"    # reaction-pass: \"{cue}\""
            pm = SHOW_RE.match(lines[j]) if j >= 0 else None
            if pm and pm.group(1) == tag and "reaction-pass" not in lines[j] and not any(
                    it in REACTIONS for it in (nm.split_at(AT_RE.search(pm.group(3)).group(1)) if AT_RE.search(pm.group(3)) else [])):
                ind = lines[j][: len(lines[j]) - len(lines[j].lstrip())]
                wm = WITH_RE.search(lines[j])
                new = ((f"show {tag} {emo} at {slot}, {reaction}" if reaction else f"show {tag} {emo} at {slot}")
                       + (f" {wm.group(1)}" if wm else "") + f"    # reaction-pass: \"{cue}\"")
                lines[j] = ind + new          # the show right above is this character's: add the reaction there
            else:
                lines[i:i] = [indent + new]
        path.write_bytes(("\r\n" if eol == "\r\n" else "\n").join(lines).encode("utf-8"))
    return len(by)


def main():
    pal = sp.palette(sp.registry())
    _PAL[0] = pal
    edits = plan(pal)
    if "--apply" in sys.argv:
        n = apply(edits)
        print(f"applied {len(edits)} edits in {n} files")
        rest = plan(pal)
        print(f"after apply: {len(rest)} remaining candidates (expected 0)")
    else:
        for rel, ln, tag, emo, reaction, slot, cue, kind, source, text in edits:
            print(f"{rel}:{ln}  {kind:9} {tag} {emo}{' -> ' + reaction if reaction else ''}  "
                  f"cue='{cue}' ({source})  \"{text}\"")
        print(f"-- {len(edits)} candidate edits (dry run; add --apply to write)")


if __name__ == "__main__":
    main()
