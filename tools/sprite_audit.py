"""Static audit of sprite statements in game/scripts/** (spec SC-1, T4.1).

Reports, per file and in total:
  A1 unplaced first appearance  - first `show <tag>` of a label without `at` (the stage auto-slots it;
                                  informational, not a violation)
  A2 non-canonical position idiom - at-list tokens that are neither a slot nor a defined reaction transform
  A3 mouth suffix in script      - `show`/say-attribute names ending in Talk/NTalk (the stage owns the mouth)
  A4 speaker missing (label-local) - a dialogue line whose speaker has no `show` earlier in the same label
  A5 reaction density            - reaction transforms per 100 dialogue lines
  A6 unused emotions             - per character, drawn emotions never shown (via sprite_gap_list.scan)
Writes evidence/sprite_audit.json + .md; exits 1 when A2+A3+A4 > 0.

Usage: python tools/sprite_audit.py [--baseline]
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import sprite_gap_list as gl
import sprite_normalize as sn
import sprite_palette as sp

ROOT = Path(__file__).resolve().parents[1]
EV = ROOT / "specs" / "sprite-direction" / "evidence"
TAGS = ("pl", "dn", "gk", "cd")
LEGACY_POSITION = {"enter", "slide", "slide_in", "slide_in_left", "slide_in_right", "at_pos",
                   "pl_default", "dn_default", "gk_default", "cd_default", "char_focus", "inactive"}
LABEL_RE = re.compile(r'^\s*label\s+([A-Za-z0-9_]+)')
HIDE_RE = re.compile(r'^\s*hide\s+([A-Za-z0-9_]+)')
SAY_RE = gl.SAY_RE
TRANSFORM_RE = re.compile(r'^transform\s+([A-Za-z0-9_]+)', re.M)


def reactions():
    names = set()
    for p in (ROOT / "game" / "transforms").glob("*.rpy"):
        names |= set(TRANSFORM_RE.findall(p.read_text(encoding="utf-8")))
    return names - set(sn.DEFAULT_SLOT.values()) - LEGACY_POSITION


def audit():
    rx = reactions()
    res = {"files": {}, "totals": Counter()}
    for path in sorted((ROOT / "game" / "scripts").rglob("*.rpy")):
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_bytes().decode("utf-8-sig").replace("\r\n", "\n")
        shown, first_seen = set(), set()
        f = {"A1": [], "A2": [], "A3": [], "A4": [], "dialogue": 0, "shows": 0, "reactions": 0}
        for ln, line in enumerate(text.split("\n"), 1):
            if LABEL_RE.match(line):
                continue                       # labels keep the stage: file order with `scene` resets is the
            if line.strip().startswith("scene"):  # may-analysis (a jump target inherits what precedes it)
                shown, first_seen = set(), set()
                continue
            m = HIDE_RE.match(line)
            if m:
                shown.discard(m.group(1))
                continue
            m = sn.SHOW_RE.match(line)
            if m and m.group(2) in TAGS:
                tag, attrs, at = m.group(2), m.group(3), m.group(4)
                f["shows"] += 1
                shown.add(tag)
                if not at and tag not in first_seen:
                    first_seen.add(tag)
                    f["A1"].append((ln, line.strip()))
                if at:
                    toks = [t.strip() for t in sn.split_at(at)]
                    for t in toks:
                        head = t.split(" ")[0]
                        if head in sn.SLOTS or head in ("behind", "as", "onlayer", "zorder"):
                            continue
                        if re.fullmatch(r'enter(\(.*\))?', t) or t in LEGACY_POSITION or t.startswith("slide_in"):
                            f["A2"].append((ln, t))
                        elif t not in rx:
                            f["A2"].append((ln, t))
                        else:
                            f["reactions"] += 1
                joined = "".join(a.lower() for a in attrs.split() if not a.startswith("-"))
                if joined.endswith(("talk", "ntalk")) and len(joined) > 4:
                    f["A3"].append((ln, attrs.strip()))
                continue
            m = SAY_RE.match(line)
            if m:
                f["dialogue"] += 1
                who, attr = m.group(1), m.group(2)
                if attr:
                    joined = attr.lower()
                    if joined.endswith(("talk", "ntalk")):
                        f["A3"].append((ln, attr))
                if who not in shown:
                    f["A4"].append((ln, who))
        f["density"] = round(100.0 * f["reactions"] / f["dialogue"], 1) if f["dialogue"] else 0.0
        res["files"][rel] = f
        for k in ("A1", "A2", "A3", "A4"):
            res["totals"][k] += len(f[k])
        res["totals"]["dialogue"] += f["dialogue"]
        res["totals"]["shows"] += f["shows"]
        res["totals"]["reactions"] += f["reactions"]
    usage, _, _ = gl.scan(sp.palette(sp.registry()))
    pal = sp.palette(sp.registry())
    res["unused"] = {t: sorted(h for h in set(pal[t]["emotions"]) | set(pal[t]["irregular"]) if usage[t].get(h, 0) == 0) for t in TAGS}
    return res


def render(res):
    t = res["totals"]
    L = ["# sprite_audit — static audit of game/scripts", "",
         f"`tools/sprite_audit.py`. {len(res['files'])} files, {t['shows']} shows, {t['dialogue']} dialogue lines.", "",
         "| Check | Total | Status |", "|---|---|---|",
         f"| A1 unplaced first appearance (auto-slotted by the stage) | {t['A1']} | info |",
         f"| A2 non-canonical position idiom | {t['A2']} | {'PASS' if t['A2'] == 0 else 'FAIL'} |",
         f"| A3 mouth suffix written in a script | {t['A3']} | {'PASS' if t['A3'] == 0 else 'FAIL'} |",
         f"| A4 speaker missing (label-local) | {t['A4']} | {'PASS' if t['A4'] == 0 else 'FAIL'} |",
         f"| A5 reaction density (per 100 dialogue lines) | {round(100.0 * t['reactions'] / t['dialogue'], 1) if t['dialogue'] else 0} | info |",
         "", "## Per file", "", "| File | shows | dialogue | A1 | A2 | A3 | A4 | density |", "|---|---|---|---|---|---|---|---|"]
    for rel, f in res["files"].items():
        L.append(f"| `{rel}` | {f['shows']} | {f['dialogue']} | {len(f['A1'])} | {len(f['A2'])} | {len(f['A3'])} | {len(f['A4'])} | {f['density']} |")
    for key, title in (("A2", "A2 non-canonical idioms"), ("A3", "A3 mouth suffixes"), ("A4", "A4 speaker missing")):
        if any(res["files"][r][key] for r in res["files"]):
            L += ["", f"## {title}", ""]
            for rel, f in res["files"].items():
                for item in f[key]:
                    L.append(f"- `{rel}:{item[0]}` {item[1] if len(item) > 1 else ''}")
    L += ["", "## A6 unused emotions (drawn, never shown)", ""]
    for tag, emo in res["unused"].items():
        L.append(f"- **{tag}**: {len(emo)} — {', '.join(emo) or '—'}")
    L.append("")
    return "\n".join(L) + "\n"


def main():
    res = audit()
    suffix = "_baseline" if "--baseline" in sys.argv else ""
    EV.mkdir(parents=True, exist_ok=True)
    (EV / f"sprite_audit{suffix}.json").write_text(json.dumps(res, indent=1, default=list), encoding="utf-8")
    (EV / f"sprite_audit{suffix}.md").write_text(render(res), encoding="utf-8", newline="\n")
    t = res["totals"]
    print(f"A1={t['A1']} A2={t['A2']} A3={t['A3']} A4={t['A4']} files={len(res['files'])}")
    if t["A2"] or t["A3"] or t["A4"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
