# sprite_audit — static audit of game/scripts

`tools/sprite_audit.py`. 26 files, 660 shows, 406 dialogue lines.

| Check | Total | Status |
|---|---|---|
| A1 unplaced first appearance (auto-slotted by the stage) | 22 | info |
| A2 non-canonical position idiom | 0 | PASS |
| A3 mouth suffix written in a script | 0 | PASS |
| A4 speaker missing (label-local) | 0 | PASS |
| A5 reaction density (per 100 dialogue lines) | 38.4 | info |

## Per file

| File | shows | dialogue | A1 | A2 | A3 | A4 | density |
|---|---|---|---|---|---|---|---|
| `game/scripts/scene_one/enter_classroom.rpy` | 19 | 1 | 2 | 0 | 0 | 0 | 700.0 |
| `game/scripts/scene_one/game_over/game_over_screen.rpy` | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| `game/scripts/scene_one/game_over/health.rpy` | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| `game/scripts/scene_one/game_over/truant.rpy` | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| `game/scripts/scene_one/meet_gia_khieu.rpy` | 5 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| `game/scripts/scene_one/prologue.rpy` | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| `game/scripts/scene_one/routes/khieu/class_end_khieu.rpy` | 47 | 28 | 2 | 0 | 0 | 0 | 14.3 |
| `game/scripts/scene_one/routes/khieu/khieu_arrival.rpy` | 40 | 21 | 0 | 0 | 0 | 0 | 33.3 |
| `game/scripts/scene_one/routes/khieu/pl_dn_intro_khieu.rpy` | 91 | 61 | 2 | 0 | 0 | 0 | 19.7 |
| `game/scripts/scene_one/routes/khieu/route_init.rpy` | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| `game/scripts/scene_one/routes/nghia/meet_nghia.rpy` | 32 | 23 | 1 | 0 | 0 | 0 | 65.2 |
| `game/scripts/scene_one/routes/nghia/meet_pl.rpy` | 27 | 21 | 2 | 0 | 0 | 0 | 47.6 |
| `game/scripts/scene_one/routes/nghia/route_init.rpy` | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| `game/scripts/scene_one/routes/nghia/sleeping_scene_1.rpy` | 27 | 41 | 3 | 0 | 0 | 0 | 4.9 |
| `game/scripts/scene_one/routes/phong/after_food_scene.rpy` | 86 | 54 | 2 | 0 | 0 | 0 | 44.4 |
| `game/scripts/scene_one/routes/phong/food_scene.rpy` | 79 | 43 | 3 | 0 | 0 | 0 | 27.9 |
| `game/scripts/scene_one/routes/phong/route_init.rpy` | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| `game/scripts/scene_one/routes/standing/route_init.rpy` | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| `game/scripts/scene_one/routes/standing/standing_scene.rpy` | 91 | 38 | 2 | 0 | 0 | 0 | 78.9 |
| `game/scripts/scene_one/scene_eatery.rpy` | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| `game/scripts/scene_one/scene_one_init.rpy` | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| `game/scripts/scene_one/seat_screen.rpy` | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| `game/scripts/scene_one/setup_player.rpy` | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| `game/scripts/scene_one/shared/nghia_pl_common.rpy` | 35 | 19 | 0 | 0 | 0 | 0 | 68.4 |
| `game/scripts/scene_one/shared/scene_end.rpy` | 8 | 8 | 0 | 0 | 0 | 0 | 50.0 |
| `game/scripts/scene_one/shared/sleeping_scene_2.rpy` | 73 | 48 | 3 | 0 | 0 | 0 | 25.0 |

## A6 unused emotions (drawn, never shown)

- **pl**: 9 — glassannoyed, glassfocused, glasslaugh, glassneutral, glassragebaited, glasssmile, glasthinking, normal, wowed
- **dn**: 5 — caughtredhanded, normal, postcry, sweaty, sweatysmile
- **gk**: 4 — angry, cringe, cringeandconcerned, flustered
- **cd**: 2 — ntalk, talk

