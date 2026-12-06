# Phase 3 evidence — scripted reaction pass

Generated from the working tree after `tools/sprite_context_pass.py --apply` and
`tools/sprite_reaction_pass.py --apply` (both idempotent: a second dry run reports 0 candidates).

## Commands

```
python tools/sprite_context_pass.py      # dry run -> 0 candidate edits
python tools/sprite_reaction_pass.py      # dry run -> 0 candidate edits
python tools/sprite_normalize.py --check  # 0 files, 0 lines to change
python tools/sprite_audit.py              # exit 0
python tools/check_trace.py               # exit 0 (R1-R4 = 0 violations)
```

## Reaction beats per file (`# reaction-pass:` lines)

Total **52** scripted beats, plus **5** expression-only context beats (`# context-pass:`).

| File | Beats |
|---|---|
| `scene_one/routes/khieu/pl_dn_intro_khieu.rpy` | 12 |
| `scene_one/routes/phong/after_food_scene.rpy` | 12 |
| `scene_one/routes/khieu/khieu_arrival.rpy` | 9 |
| `scene_one/shared/sleeping_scene_2.rpy` | 7 |
| `scene_one/routes/khieu/class_end_khieu.rpy` | 4 |
| `scene_one/enter_classroom.rpy` | 2 |
| `scene_one/routes/nghia/sleeping_scene_1.rpy` | 2 |
| `scene_one/routes/nghia/meet_nghia.rpy` | 1 |
| `scene_one/routes/phong/food_scene.rpy` | 1 |
| `scene_one/routes/standing/standing_scene.rpy` | 1 |
| `scene_one/shared/nghia_pl_common.rpy` | 1 |

## SC-4 reaction density

Measured baseline on `52fa81e` (before this branch): 61 `show` statements carrying a reaction transform.
After the pass: 110 (49 written by the pass, +49). The spec's premise "baseline ~6" was an estimate that
the measurement does not support; 10x would mean ~610 beats for 731 dialogue blocks, i.e. a motion on
almost every line. **[PI decision]** keep SC-4 as written, or re-baseline it to "+49 beats (1.8x)".

## SC-5 previously-unused expressions now used

Drawn, non-costume expressions unused on `52fa81e`: **37**; unused now: **12**; newly used: **25** (target >= 25).

Still unused (no script beat justifies them; listed in ARTIST_GAP_LIST.md):
- **pl**: 3 ['glasthinking', 'normal', 'wowed']
- **dn**: 5 ['caughtredhanded', 'normal', 'postcry', 'sweaty', 'sweatysmile']
- **gk**: 4 ['angry', 'cringe', 'cringeandconcerned', 'flustered']
