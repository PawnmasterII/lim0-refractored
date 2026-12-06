# check_trace — say-hook trace of the full test run

Source: `specs/sprite-direction/evidence/smoke_trace.json` — 1318 dialogue lines (624 with a speaker), speaker lines per character: cd 61, dn 233, gk 92, pl 240.

| Rule | Violations |
|---|---|
| R1 speaker visible | 0 |
| R2 speaker mouth Talk | 0 |
| R3 listeners closed | 0 |
| R4 listeners dimmed | 0 |

## Speaker frames with no Talk variant drawn (artist gap, not a stage fault)

- `gk wakingup yawn` — 3 speaker lines, first `game/scripts/scene_one/routes/standing/standing_scene.rpy:122`
- `gk wakingupYawn` — 2 speaker lines, first `game/scripts/scene_one/routes/khieu/khieu_arrival.rpy:103`
- `pl mad` — 2 speaker lines, first `game/scripts/scene_one/routes/phong/food_scene.rpy:188`

## Per-line expression changes

- expression pops observed: 408
- cd slots seen: char_teacher 326
- dn slots seen: char_right 488, char_center 115, char_left 5
- gk slots seen: char_center 466, char_left 156, char_right 16
- pl slots seen: char_left 580, char_center 55, char_right 5

