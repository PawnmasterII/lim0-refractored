# Sprite Direction — spec

**Branch:** `feat/sprite-direction` (from `cleanup/scene-one`) · **Status:** Implemented — SC-4 pending decision (tasks.md T4.4)
**Scope:** every scripted scene in `game/scripts/**` — sprites enter, leave, emote and change expression on story beats.

User decisions that bound this spec (already answered — do not re-ask):

- **Missing frames:** closest existing expression + a precise gap list for the artist. No AI-generated art.
- **Liveliness:** balanced — automatic direction (entrance / exit / mouth / speaker dim / expression pop) on every line, plus scripted reaction animations on clear story beats.

## Problem (baseline on `cleanup/scene-one`)

| Finding | Count |
|---|---|
| `show` statements on sprite tags | 639 — 48 distinct `at`-list idioms, 4 position styles |
| shows with no placement at all | 141 |
| `hide` statements, all instant cuts (0 animated exits) | 252 |
| `show ... with` transitions | 2 |
| ready-made effect animations used across the whole script | ~6 uses in 442 lines |
| drawn expressions never used by any script | ~60 |
| `char_focus` speaker dim | empty placeholder (`Transform(alpha=1.0)`) |

Mouth state is hand-toggled per line on the Nghĩa route and left open forever on the Khieu route; characters pop in and vanish without motion; listeners are as bright as the speaker.

## Stories

### P1 — Characters enter and leave with motion

- **Given** animations are on, **when** a sprite is shown for the first time in a scene, **then** it starts off-screen on its slot's side at alpha 0 and eases to its slot in 0.35 s.
- **Given** a sprite on stage and another character remains, **when** it is hidden, **then** it slides off its side of the screen (0.35 s) while the remaining sprites stay put.
- **Given** sprites on different sides leave in one hide sequence, **then** a 0.35 s dissolve is used instead of a slide.
- **Given** all sprites are hidden, **then** no exit transition runs.
- **Given** a sprite on stage, **when** it is re-shown at a different slot, **then** it glides to the new slot without replaying the entrance.
- **Given** `persistent.sprite_animations` is False, **then** no sprite motion plays; placement is unchanged.

### P2 — The speaker's mouth moves; listeners' mouths are closed

- **Given** a character with Talk/NTalk frames is on stage, **when** they speak, **then** the Talk frame is displayed for that line.
- **Given** the character stops being the speaker, **then** the NTalk frame is shown.
- **Given** narration (`""`, narrator, `unknown`, `mc`), **then** every sprite on stage shows NTalk where the frame exists.
- **Given** a script shows an explicit `…Talk`/`…NTalk` frame, **then** the system's mouth state still wins (scripts are rewritten to alias names).
- **Given** an emotion has only Talk frames (e.g. `pl thinking`), **then** the mouth cannot close and the emotion is listed in the artist gap list.

### P3 — Speaker focus

- **Given** two or more sprites on stage, **when** character X speaks, **then** X is at full brightness/saturation and every other sprite is dimmed (brightness −10 %, saturation 65 %).
- **Given** a narration line, **then** no sprite is dimmed.
- **Given** `persistent.speaker_dim` is off, **then** no sprite is ever dimmed.

### P4 — Expression changes pop; listeners use static frames

- **Given** animations are on, **when** a sprite's expression changes while it is on stage, **then** the new expression plays a 0.16 s zoom pop (1 → 1.06 → 1).
- **Given** a sprite's current emotion has a drawn `…static` frame, **when** the line is narration or another character speaks, **then** the static frame is shown; the sprite's own lines show the animated frame.
- **Given** an emotion change (which triggers the pop), **then** the pop plays on the new expression regardless of static/animated choice.

### P5 — Expressions fit the context; missing frames become a gap list

- **Given** a line with a clear emotional beat, **when** the content pass assigns expressions, **then** it uses the closest drawn emotion for that character and records any wished-for emotion that is not drawn in `evidence/ARTIST_GAP_LIST.md`.
- **Given** a sprite who is speaking is not on stage, **then** the content pass adds a `show` (the audit's "speaker missing" list reaches zero).

### P6 — Reaction animations on story beats

- **Given** a clear story beat (nod, shake head, surprised, laugh, angry, flinch…), **then** the script applies the matching effect from `game/transforms/effects.rpy` to that sprite for that line.
- **Given** an ordinary exchange line, **then** no reaction plays (reactions stay special).
- Reaction is written *before* the slot in the `at` list (`at nod, char_left`), never after.

### P7 — Every choice on stage is explicit

- **Given** a choice with character sprites visible, **then** the sprites stay on stage unchanged through the menu (no auto exit).

## Functional requirements

- **FR-1 Slots.** `char_left`, `char_center`, `char_right`, `char_teacher` are the only position transforms used by scripts. Every visible sprite carries one; the system prepends the character's home slot when a script omits it.
- **FR-2 Motion.** Entrance slide+fade 0.35 s; reposition glide 0.35 s; exit slide 0.35 s; multi-direction dissolve 0.35 s; expression pop 0.16 s; scene fade 0.3 s. All suppressed when `persistent.sprite_animations` is False.
- **FR-3 Mouth.** System-owned: Talk while speaking, NTalk otherwise, wherever both frames exist.
- **FR-4 Dim.** Listener dim per P3, honoring the existing `persistent.speaker_dim` toggle.
- **FR-5 Context pass.** Every sprite line in every script file has been reviewed for emotion fit; reactions applied on beats.
- **FR-6 Gap list.** `specs/sprite-direction/evidence/ARTIST_GAP_LIST.md` lists, per character: (a) emotions with one-sided mouth sets, (b) wished-for emotions with no frames and the script locations that wanted them.
- **FR-7 Safety.** The system never raises into game play: in test mode errors propagate (so tests fail loudly); in normal play they are logged and the line still displays.

## Success criteria

- **SC-1** `tools/sprite_audit.py` reports 0 unplaced first appearances, 0 non-canonical position idioms, 0 `…Talk`/`…NTalk` names in scripts, 0 "speaker missing" lines.
- **SC-2** Automated lab (`game/tests/sprite_lab.rpy`, run with `renpy.sh lint`-free `test` command) proves entrance motion, exit transition, mouth swap, dim, pop, glide and the motionless toggle with measured numbers (evidence in `evidence/lab_*.txt`).
- **SC-3** Full test suite (`game/tests/*_test.rpy`) passes end-to-end; `renpy lint` is clean.
- **SC-4** Reaction density: the number of scripted reaction beats is reported per file and is ≥ 10× the baseline (~6).
- **SC-5** ≥ 25 previously-unused drawn expressions are now used in scripts.
