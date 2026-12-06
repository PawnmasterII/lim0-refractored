# transforms/legacy_idioms.rpy
# At-idioms written before sprite_stage.rpy. The 639 `show` lines of the scripts
# still name them, so they stay; the stage maps them onto the slot system.
#
# Position idioms (enter, slide, slide_in_*, at_pos, pl/gk/dn/cd_default) are
# SLOT ALIASES: sprite_stage.rpy resolves them to char_left / char_center /
# char_right / char_teacher and re-shows the sprite with the real slot transform,
# so the automated entrance, glide, mouth, dim and pop apply to them exactly as
# if the script had written `at char_left`.
#
# Reaction idioms (fade_in, fade_out, exit, exit_to_*, inactive, stop_anim) keep
# their original bodies. nod, sway, pop_expression and the other reactions live in
# effects.rpy. char_focus is now a no-op: speaker focus is automated.

define CHAR_YPOS = 0.06
define CHAR_XPOS = {"left": 0.20, "center": 0.50, "right": 0.80}
define CHAR_ENTER_XOFF = {"left": -700, "center": -700, "right": 700}


init -1 python:

    def _xpos(pos):
        # "left"/"center"/"right" -> relative float; float -> itself; int > 1 -> pixels.
        if pos is None:
            return 0.50
        if isinstance(pos, str):
            return CHAR_XPOS.get(pos.lower(), 0.50)
        try:
            return float(pos)
        except (TypeError, ValueError):
            xp = getattr(pos, "xpos", None)
            if xp is not None:
                try:
                    return float(xp)
                except (TypeError, ValueError):
                    pass
            return 0.50

    def _ypos(y=None):
        return CHAR_YPOS if y is None else float(y)

    def _enter_xoff(pos):
        if pos is None:
            return -700
        if isinstance(pos, str):
            return CHAR_ENTER_XOFF.get(pos.lower(), -700)
        xp = float(pos) if not hasattr(pos, "xpos") else float(getattr(pos, "xpos", 0.5))
        if xp <= 1.0:
            return 700 if xp > 0.5 else -700
        return 700 if xp >= 640 else -700

    def char_focus(tag):
        # Speaker focus is automated (sprite_stage.rpy, persistent.speaker_dim).
        return Transform(alpha=1.0)


## ---- Slot aliases: the stage swaps these for the real slot transform. ----

transform enter(pos="center", y=None):
    subpixel True
    xpos _xpos(pos) xanchor 0.5 ypos _ypos(y) yanchor 0.0
    xoffset _enter_xoff(pos)
    alpha 0.0
    ease 0.35 xoffset 0 alpha 1.0

transform slide(pos="center", y=None):
    subpixel True
    on show:
        xpos _xpos(pos) xanchor 0.5 ypos _ypos(y) yanchor 0.0
    on replace:
        ease 0.35 xpos _xpos(pos) xanchor 0.5 ypos _ypos(y) yanchor 0.0

transform slide_in_left:
    subpixel True
    xoffset -700
    alpha 0.0
    ease 0.35 xoffset 0 alpha 1.0

transform slide_in_right:
    subpixel True
    xoffset 700
    alpha 0.0
    ease 0.35 xoffset 0 alpha 1.0

transform at_pos(pos="center", y=None):
    xpos _xpos(pos) xanchor 0.5 ypos _ypos(y) yanchor 0.0

transform pl_default:
    xpos 0.20 xanchor 0.5 ypos CHAR_YPOS yanchor 0.0

transform gk_default:
    xpos 0.50 xanchor 0.5 ypos CHAR_YPOS yanchor 0.0

transform dn_default:
    xpos 0.80 xanchor 0.5 ypos CHAR_YPOS yanchor 0.0

transform cd_default:
    xpos 0.50 xanchor 0.5 ypos 0.01 yanchor 0.0


## ---- Static helpers (not slot aliases; nothing in the scripts uses them). ----

transform char_offscreen_left:
    xpos -0.2 xanchor 0.5 ypos CHAR_YPOS yanchor 0.0

transform char_offscreen_right:
    xpos 1.2 xanchor 0.5 ypos CHAR_YPOS yanchor 0.0


## ---- Reaction idioms: original bodies. ----
# exit* and slide_in_* move by xoffset so they compose under a slot transform.

transform exit(direction="left"):
    subpixel True
    linear 0.5 xoffset (-1500 if direction == "left" else 1500) alpha 0.0

transform exit_to_left:
    linear 0.5 xoffset -1500

transform exit_to_right:
    linear 0.5 xoffset 1500

transform fade_in:
    alpha 0.0
    linear 0.5 alpha 1.0

transform fade_out:
    alpha 1.0
    linear 0.5 alpha 0.0

transform inactive:
    alpha 0.5

transform stop_anim:
    xoffset 0
    yoffset 0
    zoom 1.0
    alpha 1.0
