# transforms/positions.rpy -- canonical stage slots (1920x1080).
#
# Every sprite is shown at one of four slots. The slot transform owns:
#   * placement -- the same screen positions as before (x = 20% / 50% / 80% of the
#     width, teacher centred and a little higher), expressed as xpos 0.5 plus an
#     xoffset so that a re-show of the same tag can ease between slots.
#   * the entrance -- on first render the sprite slides in from off-screen and fades
#     up (on show); a later re-show eases it to its new slot (on replace).
#   * a motion switch -- persistent.sprite_animations False turns every duration into
#     0.0, so the same statements play as cuts.
#
# Each "on" handler is self-contained: when an event is pending ATL jumps straight
# into the handler block, so statements written above it would be skipped.
#
# Scripts write:  show <tag> <emotion> at [reaction,] <slot>
# sprite_stage.rpy fills in a slot when a script forgets one and runs the exits.

default persistent.sprite_animations = True

init python:

    # Durations (seconds) while persistent.sprite_animations is True.
    SPRITE_ENTER_TIME = 0.30
    SPRITE_MOVE_TIME = 0.30

    def _sprite_motion(t):
        """Return t while animations are on, 0.0 when they are off."""
        if persistent.sprite_animations:
            return t
        return 0.0

# xoffset of each slot: (slot_x - 0.5) * 1920 -> left -576, centre/teacher 0, right 576.
# A sprite is 750 px wide, so an entrance starts 764 px outside its slot (fully off-screen).

transform char_left:
    on show:
        subpixel True
        xpos 0.5 xanchor 0.5 ypos 0.06 yanchor 0.0
        xoffset -1340 alpha 0.0
        ease (_sprite_motion(SPRITE_ENTER_TIME) + 0.001) xoffset -576 alpha 1.0

    on replace:
        subpixel True
        xpos 0.5 xanchor 0.5 ypos 0.06 yanchor 0.0
        ease (_sprite_motion(SPRITE_MOVE_TIME) + 0.001) xoffset -576 alpha 1.0

    subpixel True
    xpos 0.5 xanchor 0.5 ypos 0.06 yanchor 0.0
    xoffset -576 alpha 1.0

transform char_center:
    on show:
        subpixel True
        xpos 0.5 xanchor 0.5 ypos 0.06 yanchor 0.0
        xoffset -1340 alpha 0.0
        ease (_sprite_motion(SPRITE_ENTER_TIME) + 0.001) xoffset 0 alpha 1.0

    on replace:
        subpixel True
        xpos 0.5 xanchor 0.5 ypos 0.06 yanchor 0.0
        ease (_sprite_motion(SPRITE_MOVE_TIME) + 0.001) xoffset 0 alpha 1.0

    subpixel True
    xpos 0.5 xanchor 0.5 ypos 0.06 yanchor 0.0
    xoffset 0 alpha 1.0

transform char_right:
    on show:
        subpixel True
        xpos 0.5 xanchor 0.5 ypos 0.06 yanchor 0.0
        xoffset 1340 alpha 0.0
        ease (_sprite_motion(SPRITE_ENTER_TIME) + 0.001) xoffset 576 alpha 1.0

    on replace:
        subpixel True
        xpos 0.5 xanchor 0.5 ypos 0.06 yanchor 0.0
        ease (_sprite_motion(SPRITE_MOVE_TIME) + 0.001) xoffset 576 alpha 1.0

    subpixel True
    xpos 0.5 xanchor 0.5 ypos 0.06 yanchor 0.0
    xoffset 576 alpha 1.0

# Teacher (Co Duyen): centred, top edge at 1% of the screen height.
transform char_teacher:
    on show:
        subpixel True
        xpos 0.5 xanchor 0.5 ypos 0.01 yanchor 0.0
        xoffset -1340 alpha 0.0
        ease (_sprite_motion(SPRITE_ENTER_TIME) + 0.001) xoffset 0 alpha 1.0

    on replace:
        subpixel True
        xpos 0.5 xanchor 0.5 ypos 0.01 yanchor 0.0
        ease (_sprite_motion(SPRITE_MOVE_TIME) + 0.001) xoffset 0 alpha 1.0

    subpixel True
    xpos 0.5 xanchor 0.5 ypos 0.01 yanchor 0.0
    xoffset 0 alpha 1.0
