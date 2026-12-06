"""Normalize sprite statements in game/scripts/** to the conventions (spec Phase 2).

  1. mouth suffixes: `show dn eatTalk` / `dn eatNTalk "..."` -> `dn eat` whenever the
     un-suffixed alias image exists (game/systems/sprite_alias_images.rpy or a bare frame);
  2. position idioms -> canonical slot: `enter("left")` -> char_left, `enter` -> the
     character's default slot, `pl_default/dn_default/gk_default/cd_default` ->
     char_left/char_right/char_center/char_teacher, `slide_in_*` and `char_focus(...)`
     dropped (entrance and speaker focus are automated), slot written first, reactions kept;
  3. nothing else: reactions (nod, sway, pop_expression, ...) are left exactly as written.

Deterministic and idempotent.  Usage:
  python tools/sprite_normalize.py          # rewrite, print per-file change counts
  python tools/sprite_normalize.py --check  # exit 1 if anything would change
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import sprite_palette as sp

ROOT = Path(__file__).resolve().parents[1]
TAGS = ("pl", "dn", "gk", "cd")
DEFAULT_SLOT = {"pl": "char_left", "dn": "char_right", "gk": "char_center", "cd": "char_teacher"}
IDIOM_SLOT = {"char_left": "char_left", "char_center": "char_center", "char_right": "char_right",
              "char_teacher": "char_teacher",
              "pl_default": "char_left", "dn_default": "char_right", "gk_default": "char_center",
              "cd_default": "char_teacher"}
DROP = {"slide_in_left", "slide_in_right", "slide_in", "char_focus", "inactive"}
SLOTS = set(DEFAULT_SLOT.values())

SHOW_RE = re.compile(r'^(\s*)show\s+(pl|dn|gk|cd)((?:\s+(?!at\b|with\b)-?[A-Za-z0-9_]+)+)(?:\s+at\s+(.*?))?(\s+with\s+[^#]*?)?(\s*#.*)?\s*$')
SAY_RE = re.compile(r'^(\s*)(pl|dn|gk|cd)\s+([A-Za-z0-9_]+?)(Talk|NTalk)(\s+".*)$')
ALIAS_RE = re.compile(r'^image\s+(pl|dn|gk|cd)((?:\s+[A-Za-z0-9_]+)+)\s*=', re.M)


def bare_names(reg):
    """{(tag, lowercase joined key): attributes to write after `show <tag>`} for every
    un-suffixed name a script may use (alias images first, then bare registered frames)."""
    names = {}
    for (tag, key), name in reg.items():
        names[(tag, key)] = name[len(tag) + 1:]
    text = (ROOT / "game" / "systems" / "sprite_alias_images.rpy").read_text(encoding="utf-8")
    for m in ALIAS_RE.finditer(text):
        attrs = m.group(2).split()
        names[(m.group(1), "".join(a.lower() for a in attrs))] = " ".join(attrs)
    for tag in TAGS:
        for k in ("talk", "ntalk"):
            if (tag, k) in names and (tag, "neutral") in names:
                del names[(tag, k)]
    return names


def strip_attrs(tag, attrs, bare):
    """`neutral ntalk` -> `neutral`; `eatTalk` -> `eat`; unchanged when no un-suffixed name exists."""
    toks = attrs.split()
    negatives = [a for a in toks if a.startswith("-")]
    low = [a.lower() for a in toks if not a.startswith("-")]
    joined = "".join(low)
    for suf, n in (("ntalk", 5), ("talk", 4)):
        if joined.endswith(suf) and len(joined) > n and (tag, joined[:-n]) in bare:
            return " ".join([bare[(tag, joined[:-n])]] + negatives)
    if joined in ("talk", "ntalk") and (tag, "neutral") in bare:
        # bare frame named like the suffix word (cd talk / cd ntalk) -> the neutral alias
        return " ".join([bare[(tag, "neutral")]] + negatives)
    return " ".join(toks)


def split_at(expr):
    """Split an at-list on top-level commas (idioms may contain parentheses)."""
    out, depth, cur = [], 0, ""
    for ch in expr:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out


ENTER_RE = re.compile(r'^enter(?:\(\s*"(left|right|center)"\s*\))?$')
FOCUS_RE = re.compile(r'^char_focus(?:\(.*\))?$')


def normalize_at(tag, expr):
    slot, reactions = None, []
    for tok in split_at(expr):
        t = tok.strip()
        if t in IDIOM_SLOT:
            slot = slot or IDIOM_SLOT[t]
            continue
        m = ENTER_RE.match(t)
        if m:
            slot = slot or ("char_" + m.group(1) if m.group(1) else DEFAULT_SLOT[tag])
            continue
        if t in DROP or FOCUS_RE.match(t) or t.startswith("slide_in"):
            continue
        reactions.append(t)
    parts = ([slot] if slot else []) + reactions
    return ", ".join(parts)


HIDE_RE = re.compile(r'^(\s*)hide\s+(pl|dn|gk|cd)((?:\s+(?!at\b|with\b)[A-Za-z0-9_]+)+)(\s*#.*)?\s*$')


def rewrite_file(path, bare):
    text = path.read_bytes().decode("utf-8-sig")
    crlf = "\r\n" in text
    lines = text.replace("\r\n", "\n").split("\n")
    out, n = [], 0
    for i, line in enumerate(lines):
        new = line
        m = SAY_RE.match(line)
        if m:
            new = f"{m.group(1)}{m.group(2)} {strip_attrs(m.group(2), m.group(3) + m.group(4), bare)}{m.group(5)}"
        else:
            m = SHOW_RE.match(line)
            if m:
                indent, tag, attrs, at, withc, comment = m.groups()
                attrs2 = strip_attrs(tag, attrs.strip(), bare)
                at2 = (" at " + normalize_at(tag, at)) if at else ""
                if at and not normalize_at(tag, at):
                    at2 = ""
                new = f"{indent}show {tag} {attrs2}{at2}{withc or ''}{comment or ''}"
            else:
                m = HIDE_RE.match(line)
                if m:
                    # renpy.hide ignores attributes. `hide pl x talk` directly followed by
                    # `show pl ...` is the hand-written mouth flap: drop it (the stage owns the
                    # mouth, the show replaces the expression). Otherwise it is a real exit:
                    # keep it, without the meaningless attributes.
                    indent, tag, attrs, comment = m.groups()
                    j = i + 1
                    while j < len(lines) and not lines[j].strip():
                        j += 1
                    nxt = SHOW_RE.match(lines[j]) if j < len(lines) else None
                    if nxt and nxt.group(2) == tag:
                        new = None
                    else:
                        new = f"{indent}hide {tag}{comment or ''}"
        if new != line:
            n += 1
        if new is not None:
            out.append(new)
    joined = "\n".join(out)
    return (joined.replace("\n", "\r\n") if crlf else joined), n


def main():
    check = "--check" in sys.argv
    bare = bare_names(sp.registry())
    total, changed = 0, 0
    for path in sorted((ROOT / "game" / "scripts").rglob("*.rpy")):
        new, n = rewrite_file(path, bare)
        total += n
        if n:
            changed += 1
            if not check:
                path.write_bytes(new.encode("utf-8"))
            print(f"{path.relative_to(ROOT).as_posix()}: {n} lines")
    print(f"-- {changed} files, {total} lines {'to change' if check else 'changed'}")
    if check and total:
        sys.exit(1)


if __name__ == "__main__":
    main()
