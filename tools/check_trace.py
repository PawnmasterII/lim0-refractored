"""Check the say-hook trace of a full test run (spec T4.2).

Reads specs/sprite-direction/evidence/smoke_trace.json (written by the smoke suite's
teardown) and verifies, for every dialogue line the game played:
  R1 speaker visible   - every speaker tag is on stage (a sprite row exists for it)
  R2 speaker mouth     - the speaker's displayed frame is the Talk frame
  R3 listeners closed  - every non-speaking sprite shows a non-Talk frame
  R4 listeners dimmed  - every non-speaking sprite carries the dim flag (animations on)
Writes evidence/check_trace.md (+ .json) and exits 1 on any violation.

Usage: python tools/check_trace.py [trace.json]
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EV = ROOT / "specs" / "sprite-direction" / "evidence"
RULES = ("R1 speaker visible", "R2 speaker mouth Talk", "R3 listeners closed", "R4 listeners dimmed")


def check(trace, reg):
    viol = {r: [] for r in RULES}
    gaps = {}
    for row in trace:
        where = row["where"]
        speakers = row.get("speakers") or []
        sprites = {s[0]: s for s in row.get("sprites", [])}
        for t in speakers:
            s = sprites.get(t)
            if s is None:
                viol[RULES[0]].append((where, t, "speaker not on stage"))
                continue
            if s[2] != "talk":
                emotion = s[1].split(" ", 1)[1] if " " in s[1] else ""
                if (t, (emotion + "talk").lower()) in reg:
                    viol[RULES[1]].append((where, t, s[1]))
                else:
                    # no Talk frame is drawn for this expression: artist gap, not a stage fault
                    gaps.setdefault(s[1], []).append(where)
        if not speakers:
            continue                      # narration: nobody speaks, nobody is dimmed (by design)
        for t, s in sprites.items():
            if t in speakers:
                continue
            if s[2] == "talk":
                viol[RULES[2]].append((where, t, s[1]))
            if not s[3]:
                viol[RULES[3]].append((where, t, s[1]))
    return viol, gaps


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else EV / "smoke_trace.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    trace = data["trace"]
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import sprite_palette as sp
    viol, gaps = check(trace, sp.registry())
    lines = sum(1 for r in trace if r.get("speakers"))
    speakers = Counter(t for r in trace for t in (r.get("speakers") or []))
    L = ["# check_trace — say-hook trace of the full test run", "",
         f"Source: `{path.relative_to(ROOT).as_posix()}` — {len(trace)} dialogue lines ({lines} with a speaker), "
         f"speaker lines per character: " + ", ".join(f"{k} {v}" for k, v in sorted(speakers.items())) + ".", "",
         "| Rule | Violations |", "|---|---|"]
    for r in RULES:
        L.append(f"| {r} | {len(viol[r])} |")
    L.append("")
    for r in RULES:
        if viol[r]:
            L += [f"## {r} — {len(viol[r])}", "", "| Where | Tag | Detail |", "|---|---|---|"]
            for where, t, d in viol[r][:200]:
                L.append(f"| `{where}` | {t} | {d} |")
            L.append("")
    L += ["## Speaker frames with no Talk variant drawn (artist gap, not a stage fault)", ""]
    for name, wheres in sorted(gaps.items()):
        L.append(f"- `{name}` — {len(wheres)} speaker lines, first `{wheres[0]}`")
    L.append("")
    L += ["## Per-line expression changes", ""]
    pops = sum(1 for r in trace for s in r.get("sprites", []) if s[5])
    L.append(f"- expression pops observed: {pops}")
    slots = defaultdict(Counter)
    for r in trace:
        for s in r.get("sprites", []):
            slots[s[0]][s[4]] += 1
    for t in sorted(slots):
        L.append(f"- {t} slots seen: " + ", ".join(f"{k or 'auto'} {v}" for k, v in slots[t].most_common()))
    L.append("")
    out_md = EV / "check_trace.md"
    out_md.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    (EV / "check_trace.json").write_text(json.dumps({"rules": RULES, "violations": {r: viol[r] for r in RULES},
                                                      "lines": len(trace)}, indent=1), encoding="utf-8")
    print("\n".join(L[4:9]))
    print(f"wrote {out_md}")
    if any(viol[r] for r in RULES):
        sys.exit(1)


if __name__ == "__main__":
    main()
