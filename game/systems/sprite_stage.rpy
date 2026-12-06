# systems/sprite_stage.rpy -- automatic sprite direction.
#
# Ren'Py 8.5 has no hook that can intercept `show` / `hide`, so the system rides on
# the two hooks that do exist:
#
#   * config.statement_callbacks -- hears the name of every statement before it runs.
#     show / hide / scene mark "the stage changed"; the next statement of any other
#     kind ends that sequence and runs _sprite_flush() first: forgotten slots are
#     filled in, exits and scene changes get their transition.
#   * config.say_arguments_callback -- runs before every say interaction:
#     _sprite_direct() gives every visible sprite its mouth frame (Talk while the
#     character is speaking, NTalk otherwise), dims the listeners, and pops a sprite
#     whose expression the script just changed.
#
# Scripts therefore only write:
#     show <tag> <emotion> at [reaction,] <slot>     (slot optional, system fills it)
#     show <tag> <new emotion>                        (no Talk / NTalk hand-toggling)
#     hide <tag>                                      (exit transition is automatic)
#
# Displayables are pickled into save files, so every callable used by a Transform is
# a named store function (no lambdas, no closures).  All state lives in the plain
# dict _sprite_stage (tag -> slot / emotion / last system image), which pickles fine.

init 10 python:

    import math
    import re

    SPRITE_TAGS = ("pl", "dn", "gk", "cd")
    SPRITE_SLOTS = ("char_left", "char_center", "char_right", "char_teacher")
    # Legacy position idioms -> the slot they stand for ("pos" = read the transform's
    # pos argument). sprite_stage swaps them for the real slot transform.
    SPRITE_LEGACY_SLOTS = {
        "enter": "pos", "slide": "pos", "at_pos": "pos",
        "slide_in_left": "char_left", "slide_in_right": "char_right",
        "pl_default": "char_left", "gk_default": "char_center",
        "dn_default": "char_right", "cd_default": "char_teacher",
    }
    SPRITE_HOME = {"pl": "char_left", "dn": "char_right", "gk": "char_center", "cd": "char_teacher"}
    SPRITE_POP_TIME = 0.16
    SPRITE_POP_SIZE = 1.06
    SPRITE_DIM_MATRIX = BrightnessMatrix(-0.10) * SaturationMatrix(0.65)
    SPRITE_POP_W = 750.0     # sprite canvas in pixels (1500 px art at zoom 0.5)
    SPRITE_POP_H = 750.0

    # True: dimmed listeners use the drawn `<emotion> static` frames where they exist.
    sprite_listener_static = False

    # Statements that end a show / hide / scene sequence.  Anything not listed that is
    # not show / hide / scene also ends it (see _sprite_statement).
    _STAGE_SYNC_NAMES = ("say", "menu", "pause", "call screen", "show screen", "hide screen",
                         "call", "jump", "return", "label", "python", "if", "while", "pass",
                         "window", "play", "queue", "stop", "voice", "audio", "movie",
                         "camera", "nvl", "rpy", "testcase", "with")

    _sprite_stage = {"tags": {}, "pending": False, "scene": False, "log": [], "trace": [],
                     "names": [], "dual": {}, "queued": []}

    # Characters that speak for several sprites at once have no image attribute of their
    # own (pl_dn); map them by the sprite tags in their variable name.
    for _k, _v in list(renpy.store.__dict__.items()):
        if isinstance(_v, renpy.character.ADVCharacter) and not getattr(_v, "image", None):
            _parts = set(_k.lower().split("_")) & set(SPRITE_TAGS)
            if _parts:
                _sprite_stage["dual"][id(_v)] = _parts
    try:
        del _k, _v
    except NameError:
        pass


    def _sprite_test_mode():
        return getattr(getattr(renpy.game, "args", None), "command", None) == "test"


    def _sprite_err(e):
        msg = "sprite_stage: %r" % (e,)
        if _sprite_test_mode():
            raise
        _sprite_stage["log"].append(msg)
        if len(_sprite_stage["log"]) > 50:
            del _sprite_stage["log"][0]


    def _sprite_anim_on():
        """True while entrances, exits and pops should move."""
        return bool(persistent.sprite_animations) and not getattr(renpy.game, "after_rollback", False)


    def _sprite_visible():
        return [t for t in SPRITE_TAGS if renpy.showing(t)]


    def _sprite_atl_index():
        """id(transform object) and id(its ATL block) -> transform-statement name, for
        every ATLTransform that a `transform` statement stored in the store.  A live
        sprite chain is made of copies that share the ATL block, so the block's
        identity is the only reliable name."""
        idx = _sprite_stage.get("atl_index")
        if idx is None:
            idx = {}
            for k, v in list(vars(renpy.store).items()):
                if isinstance(k, str) and isinstance(v, renpy.display.motion.ATLTransform):
                    idx[id(v)] = k
                    a = getattr(v, "atl", None)
                    if a is not None:
                        idx[id(a)] = k
            _sprite_stage["atl_index"] = idx
        return idx

    def _sprite_name(o):
        """Transform name as a string, or None when o is not a named transform."""
        n = getattr(o, "name", None)
        if isinstance(n, str):
            return n
        if isinstance(n, (tuple, list)) and len(n) == 1:
            return n[0]
        idx = _sprite_atl_index()
        if id(o) in idx:
            return idx[id(o)]
        a = getattr(o, "atl", None)
        if a is not None and id(a) in idx:
            return idx[id(a)]
        return None


    def _sprite_slot_for_x(pos):
        """Slot whose x matches pos ("left"/"center"/"right", a relative float, or pixels)."""
        if isinstance(pos, str):
            return {"left": "char_left", "center": "char_center", "right": "char_right"}.get(pos.lower(), "char_center")
        try:
            x = float(pos)
        except (TypeError, ValueError):
            xp = getattr(pos, "xpos", None)
            try:
                x = float(xp)
            except (TypeError, ValueError):
                return "char_center"
        if x > 1.0:
            x = x / 1920.0
        if x <= 0.35:
            return "char_left"
        if x >= 0.65:
            return "char_right"
        return "char_center"


    def _sprite_legacy_slot(o, n):
        """Slot a legacy position idiom stands for."""
        spec = SPRITE_LEGACY_SLOTS[n]
        if spec != "pos":
            return spec
        # ATLTransform.context.context is a RevertableDict (not a dict subclass): duck-type it.
        ctx = getattr(getattr(o, "context", None), "context", None)
        pos = ctx.get("pos", "center") if hasattr(ctx, "get") else "center"
        return _sprite_slot_for_x(pos)


    def _sprite_slot(tag):
        """Name of the slot transform in tag's chain (a real slot wins over a
        legacy alias), or None."""
        chain = list(renpy.get_at_list(tag) or ())
        chain.append(renpy.display.core.displayable_by_tag("master", tag))
        names = [_sprite_name(a) for a in chain]
        for n in names:
            if n in SPRITE_SLOTS:
                return n
        for a, n in zip(chain, names):
            if n in SPRITE_LEGACY_SLOTS:
                return _sprite_legacy_slot(a, n)
        return None


    def _sprite_legacy(tag):
        """True while tag's chain still carries a legacy position idiom."""
        for a in (renpy.get_at_list(tag) or ()):
            if _sprite_name(a) in SPRITE_LEGACY_SLOTS:
                return True
        return False


    def _sprite_chain_names(tag):
        """Names of the ATL transforms in the live chain of tag, outermost first.
        Unnamed transforms (e.g. the char_focus placeholder) appear as None."""
        out = []
        d = renpy.display.core.displayable_by_tag("master", tag)
        while d is not None and isinstance(d, renpy.display.motion.ATLTransform):
            out.append(_sprite_name(d))
            d = getattr(d, "child", None)
        return out


    def _sprite_reactions(tag):
        """Live reaction transforms of tag: named, not a slot, not a legacy alias."""
        return [getattr(renpy.store, n) for n in _sprite_chain_names(tag)
                if n and n not in SPRITE_SLOTS and n not in SPRITE_LEGACY_SLOTS
                and hasattr(renpy.store, n)]


    def _sprite_pick_slot(tag, visible):
        home = SPRITE_HOME.get(tag, "char_center")
        taken = set(_sprite_slot(t) for t in visible if t != tag)
        if home not in taken:
            return home
        for s in ("char_left", "char_right", "char_center"):
            if s not in taken:
                return s
        return home


    def _sprite_parse(tag, attrs):
        """(emotion, mouth) for the registered attributes of tag.
        mouth is "talk", "ntalk", "static" or None; emotion may be None."""
        attrs = tuple(a.lower() for a in attrs)
        if len(attrs) == 2 and attrs[1] in ("talk", "ntalk", "static"):
            return attrs[0], attrs[1]
        if len(attrs) == 1:
            a = attrs[0]
            for suffix, mouth in (("ntalk", "ntalk"), ("talk", "talk"), ("static", "static")):
                if a.endswith(suffix):
                    return a[:-len(suffix)] or None, mouth
            return a, None
        if not attrs:
            return None, None
        return "_".join(attrs), None


    def _sprite_options(tag, emotion):
        """(talk, ntalk, static) image names for a regular emotion, else None."""
        if emotion is None:
            return None
        e = SPRITE_PALETTE.get(tag, {}).get("emotions", {}).get(emotion)
        if not e:
            return None
        return e["talk"], e["ntalk"], e["static"]


    def _sprite_target(tag, emotion, mouth, reg, speaking):
        """Image name the sprite should show now, plus the mouth state it represents."""
        opts = _sprite_options(tag, emotion)
        if opts:
            talk, ntalk, static = opts
            if speaking:
                if talk:
                    return talk, "talk"
                if ntalk:
                    return ntalk, "ntalk"
                return static, None
            if sprite_listener_static and static:
                return static, None
            if ntalk:
                return ntalk, "ntalk"
            if talk:
                return talk, "talk"
            return static, None

        # Irregular or single frame: keep it, but flip a bare talk / ntalk word if the
        # twin frame exists (cd talk / cd ntalk, dn angry talk / dn angry ntalk, ...).
        if mouth in ("talk", "ntalk"):
            other = "talk" if speaking else "ntalk"
            imgs = renpy.display.image.images
            for cand in ((tag,) + ((emotion,) if emotion else ()) + (other,),
                         (tag, (emotion or "") + other.capitalize())):
                if cand in imgs:
                    return " ".join(cand), other
        return reg, mouth


    def _sprite_speakers(who):
        if who is None:
            return set()
        img = getattr(who, "image", None)
        if isinstance(img, str):
            if img in SPRITE_TAGS:
                return {img}
            parts = set(re.split(r"[_\s]+", img.lower())) & set(SPRITE_TAGS)
            if parts:
                return parts
        return set(_sprite_stage["dual"].get(id(who), ()))


    def _sprite_pop_fn(trans, st, at):
        """Expression pop: grow from the bottom-centre and settle, once."""
        t0 = getattr(trans, "pop_t0", None)
        if t0 is None:
            t0 = trans.pop_t0 = st
        t = st - t0
        if t >= SPRITE_POP_TIME or not _sprite_anim_on():
            trans.zoom = 1.0
            trans.xoffset = 0
            trans.yoffset = 0
            return None
        half = SPRITE_POP_TIME / 2.0
        p = t / half if t < half else 1.0 - (t - half) / half
        z = 1.0 + (SPRITE_POP_SIZE - 1.0) * p
        trans.zoom = z
        trans.xoffset = -(z - 1.0) * SPRITE_POP_W / 2.0
        trans.yoffset = -(z - 1.0) * SPRITE_POP_H
        return 0


    def _sprite_sync(transitions=False, scene_ran=False):
        """Bring the stage in line with the scene lists: fill forgotten slots, remember
        who left, queue the exit / scene transition."""
        s = _sprite_stage
        tags = s["tags"]
        now = _sprite_visible()
        left_slots = [(t, tags[t]["slot"]) for t in tags if t not in now]
        for t, _ in left_slots:
            del tags[t]

        for t in now:
            slot = _sprite_slot(t)
            if slot is None or _sprite_legacy(t):
                st = tags.get(t)
                if slot is None:
                    slot = (st["slot"] if st and st.get("slot") else _sprite_pick_slot(t, now))
                name = " ".join([t] + list(renpy.get_attributes(t) or ()))
                rx = _sprite_reactions(t)
                # A sprite that was never staged must not inherit the default
                # transform's state (it would copy its zoom and skip the entrance).
                if st is None:
                    renpy.hide(t)
                # at_list is applied left to right (each wraps the previous), so the
                # slot goes last to be the outermost transform, as in `at nod, char_left`.
                renpy.show(name, at_list=rx + [getattr(renpy.store, slot)])
            if t not in tags:
                tags[t] = {"slot": _sprite_slot(t), "emotion": None, "sys": None, "dim": None, "pop": False}
            tags[t]["slot"] = _sprite_slot(t) or tags[t]["slot"]

        if not transitions or not left_slots or not _sprite_anim_on():
            return
        if scene_ran:
            _sprite_queue(sprite_scene_fade)
            return
        if scene_ran:
            return
        sides = set()
        for _t, slot in left_slots:
            sides.add("left" if slot == "char_left" else "right" if slot == "char_right" else "center")
        if sides == set(["left"]):
            _sprite_queue(sprite_exit_left)
        elif sides == set(["right"]):
            _sprite_queue(sprite_exit_right)
        else:
            _sprite_queue(sprite_exit_fade)

    def _sprite_queue(trans):
        """Queue a transition for the next interaction; remember what was queued."""
        itf = renpy.game.interface
        before = itf.suppress_transition
        renpy.transition(trans, force=True)
        q = _sprite_stage["queued"]
        q.append((type(trans).__name__, before, itf.suppress_transition,
                  type(renpy.get_transition()).__name__ if renpy.get_transition() is not None else None,
                  sorted(repr(k) for k in itf.old_scene)))
        del q[:-20]


    def _sprite_flush():
        s = _sprite_stage
        if not s["pending"]:
            return
        s["pending"] = False
        scene_ran = s["scene"]
        s["scene"] = False
        _sprite_sync(transitions=True, scene_ran=scene_ran)


    def _sprite_direct(who):
        """Mouth, dim and pop for every visible sprite, right before a say."""
        s = _sprite_stage
        tags = s["tags"]
        speakers = _sprite_speakers(who)
        now = _sprite_visible()
        if not now:
            return
        dim_on = bool(persistent.speaker_dim) and bool(speakers)
        motion = _sprite_anim_on()
        test = _sprite_test_mode()
        row = {"where": "%s:%d" % renpy.get_filename_line(), "who": getattr(who, "name", None),
               "speakers": sorted(speakers), "sprites": []}

        for t in now:
            attrs = renpy.get_attributes(t) or ()
            reg = " ".join([t] + list(attrs))
            emotion, mouth = _sprite_parse(t, attrs)
            st = tags.get(t)
            if st is None:
                st = tags[t] = {"slot": _sprite_slot(t), "emotion": None, "sys": None, "dim": None, "pop": False}
            if reg != st["sys"]:
                # The script changed the image: its expression wins, and a new
                # expression pops on this line.
                # (not on the first line after an entrance: that already moved)
                if emotion is not None and st["emotion"] is not None and emotion != st["emotion"]:
                    st["pop"] = True
                st["emotion"] = emotion
            pop = st["pop"]
            st["pop"] = False

            speaking = t in speakers
            name, mouth_now = _sprite_target(t, emotion, mouth, reg, speaking)
            dim = dim_on and not speaking

            if name != st["sys"] or dim != st["dim"] or pop:
                d = renpy.displayable(name)
                if pop and motion:
                    d = Transform(d, function=_sprite_pop_fn)
                if dim:
                    d = Transform(d, matrixcolor=SPRITE_DIM_MATRIX)
                renpy.show(name, what=d)
                st["sys"] = name
                st["dim"] = dim
            if test:
                row["sprites"].append((t, name, mouth_now, dim, st["slot"], pop))

        if test:
            s["trace"].append(row)
            if len(s["trace"]) > 5000:
                del s["trace"][0]
            # The store (and so s["trace"]) is restored on every new game start; the smoke
            # suite's teardown needs the whole run, so keep a copy off the store.
            import renpy.exports as _sx
            _all = getattr(_sx, "_sprite_trace_all", None)
            if _all is None:
                _all = _sx._sprite_trace_all = []
            _all.append(row)
            if len(_all) > 20000:
                del _all[0]


    def _sprite_say_hook(who, *args, **kwargs):
        try:
            _sprite_flush()
            _sprite_direct(who)
        except Exception as e:
            _sprite_err(e)
        prev = _sprite_prev_say_hook
        if prev is not None:
            return prev(who, *args, **kwargs)
        return args, kwargs


    def _sprite_statement(name):
        s = _sprite_stage
        s["names"].append(name)
        if len(s["names"]) > 80:
            del s["names"][0]
        if getattr(renpy.context(), "init_phase", False):
            return
        try:
            if name in ("show", "hide"):
                s["pending"] = True
            elif name == "scene":
                s["pending"] = True
                s["scene"] = True
            elif name == "with":
                # The author's own transition: no automatic one on top of it.
                s["pending"] = False
                s["scene"] = False
                _sprite_sync(transitions=False)
            else:
                _sprite_flush()
        except Exception as e:
            _sprite_err(e)


    _sprite_prev_say_hook = config.say_arguments_callback
    config.say_arguments_callback = _sprite_say_hook
    config.statement_callbacks.append(_sprite_statement)
