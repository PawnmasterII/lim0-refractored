# Sprite Direction — plan & design

Engine: Ren'Py 8.5.3 (Python 3.12, SDL2). Project: 1920×1080, sprite art is 1500×1500 drawn on a
`zoom=0.5` transform (750×750 canvas, lots of transparent padding).

## Engine facts this design relies on (verified against the SDK source)

1. There is **no show/hide interception hook**. The available hooks are `config.statement_callbacks`
   (called with the statement name at the start of statements that call `renpy.ast.statement_name`) and
   `config.say_arguments_callback` (called for every say, before the interaction).
2. ATL `on show` runs on the first render of a transform; `on replace` when a transform replaces another at the
   same tag; `on update` fires when the child under the transform changes (image swap) **without** replaying
   show/replace (`config.atl_multiple_events = True`).
3. `renpy.show(name, what=X, at_list=None)` swaps the image under a tag and keeps the existing at-list.
4. `renpy.transition(trans)` queues a transition for the next interaction (non-blocking `with`); it is applied
   from the old scene (the screen as last rendered) to the current scene lists, so a hide followed by a queued
   MoveTransition animates the hidden sprite out while the say screen shows.
   `config.skipping` and the "transitions" preference already suppress it; `renpy.game.after_rollback` is
   checked explicitly.
5. `renpy.get_at_list(tag)` / `renpy.get_attributes(tag)` / `renpy.showing(tag)` read live stage state.
6. Displayables in scene lists are pickled into saves → every callable passed to `Transform(function=…)` is a
   module-level named function (no lambdas/closures).
7. Renaming a say attribute (`dn angrytalk "…"` → `dn angry "…"`) is the same as a `show` + say, so the say hook
   covers it.

## Slots (authoritative)

| Transform | xalign | ypos | Home character | Enters/exits from |
|---|---|---|---|---|
| `char_left` | 0.20 | 0.06 | pl | left (xoffset −760) |
| `char_center` | 0.50 | 0.06 | gk | left (xoffset −1340) |
| `char_right` | 0.80 | 0.06 | dn | right (xoffset +760) |
| `char_teacher` | 0.50 | 0.01 | cd | left (xoffset −1340) |

`char_center` and `char_teacher` cannot both be on stage; when cd (Cô Duyên) is on stage, gk uses `char_left`
or `char_right`. Slot collision: if a home slot is occupied, the system picks the first free slot in
(left, right, center) order; if all are taken, the last-showed sprite keeps its slot (no move).

## Runtime (`game/systems/sprite_stage.rpy`)

State per sprite tag (pl, dn, gk, cd): `emotion`, `mouth`, `sys_name` (the image name the system last
registered), `slot`, `auto` (the system opened the mouth), `pop` (emotion changed since last say).

```
statement callback (names: say, menu, pause, with, call screen, jump, call, return, label, python, …)
  └─ sequence end → _stage_flush():
       • every visible sprite without a slot transform gets [home slot] + existing at-list
       • detect script shows (registry name ≠ sys_name) → parse emotion/mouth, auto=False
       • sprites that left since last sync → queue exit transition (slide if one side, dissolve if several)
       • a bare `scene` (no explicit with) that ended the sequence → queue scene fade
say hook (config.say_arguments_callback) → _stage_flush() then _stage_say(who):
       • speakers = tags behind `who` (pl_dn → {pl, dn}); narration → set()
       • for each visible sprite: parse current image → emotion; decide mouth (speaker→Talk, system-opened→NTalk,
         else keep script choice); look up frame in the palette (Talk / NTalk / alias / static);
         dim = speakers non-empty and tag not in speakers and persistent.speaker_dim
       • if the needed image ≠ sys_name or dim changed → renpy.show(name, what=wrapper) where wrapper is
         Transform(frame, matrixcolor=DIM) when dimmed, Transform(frame, function=_pop_fn) when popping, else frame
```

Palette = generated table from the image registry (`tools/sprite_palette.py`, written to
`game/systems/sprite_palette.rpy` as `SPRITE_PALETTE[emotion] = {"talk": name, "ntalk": name, "alias": name}`).
Alias images `image <tag> <emotion> = "<tag> <emotion>NTalk"` (Talk when no NTalk exists) are added for every
regular emotion so scripts can use un-suffixed names.

Timing: enter 0.35 s ease · glide 0.35 s ease · exit 0.35 s ease-in · dissolve 0.35 s · pop 0.16 s · scene fade 0.3 s.
Toggle: `default persistent.sprite_animations = True`; `persistent.speaker_dim` (already defined) drives FR-4.

## Script conventions (content pass style guide)

1. `show <tag> <alias-emotion> at <reaction>, <slot>` — reaction first, slot last; slot may be omitted on the
   first appearance only if the character is at its home slot (the normalizer inserts it anyway).
2. Never write `…Talk` / `…NTalk` in scripts. The system owns mouth state.
3. Use `hide <tag>` (no `at`, no `with`) — exits are automatic. Never `show x at fade_out` / `slide_out_*`.
4. Reactions (from effects.rpy) on clear beats only: `nod`, `shake`, `bounce`, `surprised`, `shiver`,
   `nod_happy`, `laugh`, `angry_shake`, `flinch`, `lean_in`, `look_away`, `sigh_drop`, `smug_lean`,
   `sleeping_effect`/`sleep_breath`. One reaction per beat, on the character the beat belongs to.
5. Two-character stage default: pl left, dn right; gk center; cd teacher slot (gk moves to a side).
6. Emotion choice: match the Vietnamese line's intent (tease → `smug`/`fakecute`, anger → `angry`/`rage`,
   discomfort → `awkward`/`nervoussmile`, surprise → `surprised`/`wowed`, sadness → `sad`/`disappointed`/`pout`).
   If the wanted emotion is not drawn, use the closest drawn one and add a row to the gap list.
7. Menus: nothing to do — sprites persist through `menu`; do not hide before a menu unless the scene changes.

## Tooling

- `tools/sprite_palette.py` → palette table + alias image file.
- `tools/sprite_normalize.py` → deterministic rewrite of scripts to the conventions (idiom table in the script
  header); idempotent; run before the semantic pass.
- `tools/sprite_audit.py` → static audit (unplaced shows, non-canonical idioms, mouth suffixes in scripts,
  definitely-missing speakers via label-flow may-analysis, reaction density, unused emotions) → JSON + markdown.
- `tools/run_lab.py` → runs the lab tests headless and copies logs to `evidence/`.
- `game/tests/sprite_lab.rpy` → `label sprite_lab` measurement scene + testcases.
