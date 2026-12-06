# transforms/effects.rpy
# ATL animation effects (reactions, idle loops, emphasis, emotion, sleep, UI) plus the
# stage transitions used by the automatic sprite direction (systems/sprite_stage.rpy).
#
# Position slots live in positions.rpy.  Entrances are part of the slot transform and
# exits are run by the system, so scripts never need entrance / exit transforms:
#
#   show dn smile at char_right, nod          # reaction, slot last (outermost)
#   show gk neutral at char_center, breathing # idle loop
#
# Every reaction resets xoffset first: when a reaction is the outermost transform of a
# re-shown sprite it inherits the slot's xoffset from the transform it replaces.

## ============================================================
## Head movement effects
## ============================================================

transform nod:
    xoffset 0
    linear 0.1 yoffset 15
    linear 0.1 yoffset -15
    repeat 5
    linear 0.1 yoffset 0

transform nod_effect:
    xoffset 0
    linear 0.1 yoffset 15
    linear 0.1 yoffset -15
    repeat 5
    linear 0.1 yoffset 0

transform nod_slow:
    xoffset 0
    linear 0.2 yoffset 10
    linear 0.2 yoffset -10
    repeat 3
    linear 0.15 yoffset 0

transform shake_head:
    xoffset 0
    linear 0.1 xoffset 15
    linear 0.1 xoffset -15
    repeat 5
    linear 0.1 xoffset 0

## ============================================================
## Idle animations
## ============================================================

init python:

    import math

    def _sprite_breathe(trans, st, at):
        """Breathing: a 2.4 s loop that grows the sprite up to 1.2% from its
        bottom-centre (zoom + offset compensation, so the feet and the slot
        position stay put).  Runs as `at <slot>, breathing`."""
        phase = (st % 2.4) / 2.4
        z = 1.0 + 0.012 * (0.5 - 0.5 * math.cos(2.0 * math.pi * phase))
        trans.zoom = z
        trans.xoffset = -(z - 1.0) * 375.0
        trans.yoffset = -(z - 1.0) * 750.0
        return 0

transform breathing:
    function _sprite_breathe

transform sway:
    xoffset 0
    subpixel True
    ease 1.0 xoffset 5
    ease 1.0 xoffset -5
    repeat

## ============================================================
## Eating / drinking animations
## ============================================================

transform chewing:
    xoffset 0 yoffset 0
    linear 0.05 xoffset 2 yoffset 2
    linear 0.05 xoffset -2 yoffset -2
    linear 0.05 xoffset -2 yoffset 2
    linear 0.05 xoffset 2 yoffset -2
    repeat

transform drinking:
    xoffset 0
    linear 0.3 yoffset -10
    pause 0.5
    linear 0.3 yoffset 0

## ============================================================
## Emphasis effects
## ============================================================

transform pop_expression:
    xoffset 0
    zoom 1.0
    ease 0.07 zoom 1.12
    ease 0.07 zoom 1.0

transform bounce:
    xoffset 0
    linear 0.1 yoffset -20
    linear 0.1 yoffset 0
    linear 0.1 yoffset -10
    linear 0.1 yoffset 0

transform bounce_small:
    xoffset 0
    linear 0.1 yoffset -10
    linear 0.1 yoffset 0

transform jump:
    xoffset 0
    linear 0.15 yoffset -30
    linear 0.15 yoffset 0

transform shiver:
    xoffset 0
    linear 0.05 xoffset 3
    linear 0.05 xoffset -3
    repeat 10
    linear 0.05 xoffset 0

transform shake_effect:
    xoffset 0
    linear 0.05 xoffset 10
    linear 0.05 xoffset -10
    linear 0.05 xoffset 10
    linear 0.05 xoffset -10
    linear 0.05 xoffset 5
    linear 0.05 xoffset -5
    linear 0.05 xoffset 0

## ============================================================
## Emotion effects
## ============================================================

transform surprised:
    xoffset 0
    linear 0.1 yoffset -5 xoffset -5
    linear 0.1 yoffset 0 xoffset 0

transform flustered:
    xoffset 0
    linear 0.05 xoffset 3 yoffset 2
    linear 0.05 xoffset -3 yoffset -2
    linear 0.05 xoffset 3 yoffset -2
    linear 0.05 xoffset -3 yoffset 2
    repeat 5
    linear 0.05 xoffset 0 yoffset 0

transform sad_droop:
    xoffset 0
    linear 0.3 yoffset 10

transform laugh:
    xoffset 0
    linear 0.08 yoffset -8
    linear 0.08 yoffset 0
    linear 0.08 yoffset -6
    linear 0.08 yoffset 0
    linear 0.08 yoffset -6
    linear 0.08 yoffset 0

transform angry_shake:
    xoffset 0
    linear 0.06 xoffset 8
    linear 0.06 xoffset -8
    repeat 3
    linear 0.06 xoffset 0

transform flinch:
    xoffset 0
    linear 0.08 yoffset -6 xoffset -6
    linear 0.2 yoffset 0 xoffset 0

transform lean_in:
    function _sprite_lean_in

transform look_away:
    xoffset 0
    ease 0.4 xoffset 14
    pause 0.5
    ease 0.4 xoffset 0

transform sigh_drop:
    xoffset 0
    ease 0.35 yoffset 12
    pause 0.3
    linear 0.3 yoffset 0

transform wake_up:
    xoffset 0
    linear 0.1 yoffset -15
    ease 0.3 yoffset 0

init python:

    import math

    def _sprite_lean_in(trans, st, at):
        """Lean towards the listener: grow 3% from the bottom-centre for 0.4 s."""
        if st >= 0.4:
            trans.zoom = 1.0
            trans.xoffset = 0
            trans.yoffset = 0
            return None
        p = st / 0.4
        z = 1.0 + 0.03 * math.sin(math.pi * p)
        trans.zoom = z
        trans.xoffset = -(z - 1.0) * 375.0
        trans.yoffset = -(z - 1.0) * 750.0
        return 0

## ============================================================
## Sleep effects
## ============================================================

transform sleeping:
    xoffset 0
    subpixel True
    ease 0.5 yoffset 3
    ease 0.5 yoffset 0
    repeat

transform dozing:
    xoffset 0
    linear 0.5 yoffset 5
    linear 0.5 yoffset 0
    repeat

## ============================================================
## Combined effects
## ============================================================

transform nod_bounce:
    xoffset 0
    linear 0.1 yoffset -10
    linear 0.1 yoffset 5
    linear 0.1 yoffset 0

transform shake_fade:
    xoffset 0
    linear 0.1 xoffset 5
    linear 0.1 xoffset -5
    linear 0.1 alpha 0.8
    linear 0.1 xoffset 5
    linear 0.1 xoffset -5
    linear 0.1 alpha 0.6
    linear 0.1 xoffset 0
    linear 0.1 alpha 1.0

## ============================================================
## UI / game-over effects
## ============================================================

transform health_shake:
    xoffset 0 yoffset 0
    linear 0.05 xoffset 3 yoffset 3
    linear 0.05 xoffset -3 yoffset -3
    linear 0.05 xoffset -3 yoffset 3
    linear 0.05 xoffset 3 yoffset -3
    repeat

transform stamp_slam(delay_time=2.0):
    alpha 1.0
    zoom 0.01
    pause delay_time
    zoom 4.0
    linear 0.15 zoom 1.35
    linear 0.12 zoom 1.0

## ============================================================
## Scene transitions
## ============================================================

define scene_fade = Fade(0.4, 0.0, 0.4)

## ============================================================
## Speaker focus (dim non-speaking characters) -- applied by sprite_stage.rpy
## ============================================================

default persistent.speaker_dim = True

## ============================================================
## Stage exits -- run by sprite_stage.rpy through renpy.transition()
## ============================================================

init python:

    # Durations (seconds) while persistent.sprite_animations is True.
    SPRITE_EXIT_TIME = 0.30

# The leave transforms wrap the sprite's slot transform, so xoffset 0 is "where it stands".
transform sprite_leave_left:
    subpixel True
    xoffset 0 alpha 1.0
    ease (_sprite_motion(SPRITE_EXIT_TIME) + 0.001) xoffset -1340 alpha 0.0

transform sprite_leave_right:
    subpixel True
    xoffset 0 alpha 1.0
    ease (_sprite_motion(SPRITE_EXIT_TIME) + 0.001) xoffset 1340 alpha 0.0

transform sprite_leave_fade:
    alpha 1.0
    linear (_sprite_motion(SPRITE_EXIT_TIME) + 0.001) alpha 0.0

init 10 python:

    # One-side exits slide out, mixed / centred exits fade.
    sprite_exit_left = MoveTransition(SPRITE_EXIT_TIME, leave=sprite_leave_left)
    sprite_exit_right = MoveTransition(SPRITE_EXIT_TIME, leave=sprite_leave_right)
    sprite_exit_fade = MoveTransition(SPRITE_EXIT_TIME, leave=sprite_leave_fade)
    sprite_scene_fade = Fade(0.2, 0.0, 0.2)
