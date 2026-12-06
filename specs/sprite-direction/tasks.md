# Tasks — sprite direction

Provenance rule: a box is checked only with the command/file that proved it.

## Phase 0 — groundwork
- [x] T0.1 Branch `feat/sprite-direction` from `cleanup/scene-one`; spec + plan committed. — `git log --oneline cleanup/scene-one..feat/sprite-direction` (specs trio, palette generator, 00de21d runtime system).

## Phase 1 — runtime system
- [x] T1.1 `tools/sprite_palette.py` generates `game/systems/sprite_palette.rpy` + alias images (`sprite_alias_images.rpy`). — `python tools/sprite_palette.py` → both files committed; lab C5 mouth checks pass.
- [x] T1.2 Rewrite `game/transforms/positions.rpy`: 4 slots with `on show` entrance / on replace glide, motionless toggle. — `renpy test sprite_lab`: C1 (entrance in flight at +0.15 s, settled on slot), C3 (glide), C7 (toggle off = instant); evidence `evidence/sprite_lab.txt`, `failures: 0`.
- [x] T1.3 Exit transitions + scene fade in `game/transforms/effects.rpy`; legacy idioms kept as slot aliases in `game/transforms/legacy_idioms.rpy` (removed once scripts are normalized). — lab C7 (`sprite_exit_left` seen per frame, none with animations off), C9 (`sprite_scene_fade`), C10 (`enter("left")`, `dn_default`, `pl_default` resolve to slots).
- [x] T1.4 `game/systems/sprite_stage.rpy`: statement callback, say hook, mouth/dim/pop, auto-slot, exits, test trace. — lab C2/C4/C5/C6/C7/C9 + full suite `13 passed | 0 failed` over the real scene-one scripts (`log` empty).
- [x] T1.5 `game/tests/sprite_lab.rpy`: lab scene + testcases (enter, update, replace, no-at auto-slot, exit, dim, pop, toggle, statement names, legacy aliases). Evidence in `evidence/sprite_lab.txt` / `.json`. — `[rpytest] Status: PASSED`, `failures: 0`, commit 00de21d.

## Phase 2 — script normalization (mechanical)
- [ ] T2.1 `tools/sprite_normalize.py`: idiom table rewrite + strip `…Talk`/`…NTalk` + canonical slot insertion + `char_focus` removal + hide/with cleanup. Idempotent (second run = 0 changes).
- [ ] T2.2 Run on all `game/scripts/**`; `renpy lint` clean; full test suite green; commit.

## Phase 3 — semantic content pass (per route)
- [ ] T3.1 Nghĩa route (meet_nghia, sleeping_scene_1, meet_pl, nghia_pl_common)
- [ ] T3.2 Khieu route (khieu_arrival, pl_dn_intro_khieu, class_end_khieu)
- [ ] T3.3 Phong route (food_scene, after_food_scene)
- [ ] T3.4 Standing route (standing_scene)
- [ ] T3.5 Shared scenes (sleeping_scene_2, scene_end, enter_classroom, meet_gia_khieu, scene_eatery, prologue, setup_player, seat_screen)

## Phase 4 — audit, gap list, verification, delivery
- [ ] T4.1 `tools/sprite_audit.py` static audit; baseline + final JSON/markdown in `evidence/`.
- [ ] T4.2 Runtime trace from the full test suite (`tools/check_trace.py`): speaker visible, speaker mouth Talk, listeners closed/undim rules.
- [ ] T4.3 `evidence/ARTIST_GAP_LIST.md` (one-sided mouth sets, wished-for emotions with locations).
- [ ] T4.4 Lint + all tests + reachability check green; spec Status → Implemented; PR opened.

## Known gaps
(filled at close-out)
