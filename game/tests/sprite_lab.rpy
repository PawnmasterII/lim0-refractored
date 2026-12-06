# tests/sprite_lab.rpy -- measurement lab for the automatic sprite direction.
#
# Run:  renpy.py . test sprite_lab
#
# The testcase starts the game at the `sprite_lab` label (run Start).  The label shows
# and hides sprites with hard pauses in between and records the live state of every
# sprite after each step: slot, transform chain, image name, xoffset, alpha, pixel
# bounds, running transition.  _lab_verify() then checks the contract from
# specs/sprite-direction/spec.md against those rows and the say-hook trace, and
# the process exits with status 0 only when every check passed.
# Evidence is written to specs/sprite-direction/evidence/sprite_lab.json and .txt.

init 10 python:

    _lab_rows = []
    _lab_failures = []
    _lab_done = False

    def _lab_trans_name(tr):
        """Name a live transition by identity: the factory objects are what the
        stage queues, so comparing the object beats class names."""
        if tr is None:
            return None
        for name in ("sprite_exit_left", "sprite_exit_right", "sprite_exit_fade", "sprite_scene_fade"):
            if tr is getattr(store, name, None):
                return name
        return type(tr).__name__

    def _lab_reset():
        global _lab_rows, _lab_failures, _lab_done, _lab_frames, _lab_last_frames
        _lab_rows = []
        _lab_failures = []
        _lab_done = False
        _lab_frames = []
        _lab_last_frames = []
        s = _sprite_stage
        s["tags"] = {}
        s["pending"] = False
        s["scene"] = False
        s["log"] = []
        s["trace"] = []
        s["names"] = []
        s["queued"] = []
        # The framework's synthetic "advance" clicks would otherwise dismiss the
        # exit/scene transitions (config.dismiss_blocking_transitions) before the
        # lab can observe them; the toggle is restored in _lab_run().
        global _lab_dismiss_bak
        _lab_dismiss_bak = renpy.config.dismiss_blocking_transitions
        renpy.config.dismiss_blocking_transitions = False

    def _lab_chain(tag):
        """Live transform chain of tag, outermost first, with flags."""
        out = []
        d = renpy.display.core.displayable_by_tag("master", tag)
        seen = 0
        while d is not None and seen < 8:
            seen += 1
            nm = _sprite_name(d)
            kind = type(d).__name__
            if nm is None and getattr(d, "name", None) is not None:
                kind += "<%r>" % (d.name,)
            flags = []
            fn = getattr(d, "function", None)
            if fn is not None:
                flags.append("fn=" + getattr(fn, "__name__", "?"))
            if getattr(d, "matrixcolor", None) is not None:
                flags.append("dim")
            if getattr(d, "pop_t0", None) is not None:
                b = renpy.get_image_bounds(tag) or (0, 0, 0, 0)
                flags.append("popw=%.1f" % (b[2],))
            out.append("%s%s%s" % (kind, (":" + nm) if nm else "",
                                   ("[" + ",".join(flags) + "]") if flags else ""))
            cur = d
            d = getattr(cur, "child", None)
            if d is None and isinstance(cur, renpy.display.image.ImageReference):
                d = getattr(cur, "image", None) or cur._target()
        return out

    def _lab(note):
        global _lab_last_frames
        row = {"note": note, "sprites": {}, "frames": list(_lab_last_frames)}
        _lab_last_frames = []

        zorder = dict(renpy.display.scenelists.scene_lists().get_zorder_list("master"))
        for t in SPRITE_TAGS:
            if not renpy.showing(t):
                continue
            d = renpy.display.core.displayable_by_tag("master", t)
            row["sprites"][t] = {
                "reg": " ".join([t] + list(renpy.get_attributes(t) or ())),
                "at": [_sprite_name(a) or type(a).__name__ for a in (renpy.get_at_list(t) or ())],
                "slot": _sprite_slot(t),
                "xoffset": round(float(d.xoffset or 0.0), 1),
                "alpha": round(float(d.alpha if d.alpha is not None else 1.0), 3),
                "chain": _lab_chain(t),
                "bounds": tuple(round(v, 1) for v in (renpy.get_image_bounds(t) or ())),
                "zorder": zorder.get(t),
            }
        tr = renpy.get_ongoing_transition()
        row["transition"] = _lab_trans_name(tr)
        itf = renpy.display.interface
        pend = renpy.get_transition()
        row["diag"] = "prefs_trans=%s suppress=%s skipping=%r less_updates=%s pending=%s ongoing=%s" % (
            renpy.game.preferences.transitions, itf.suppress_transition, renpy.config.skipping,
            renpy.game.less_updates, type(pend).__name__ if pend is not None else None,
            sorted(repr(k) for k in itf.ongoing_transition))
        row["names"] = list(_sprite_stage["names"][-12:])
        row["queued"] = list(_sprite_stage["queued"])
        row["log"] = list(_sprite_stage["log"][-5:])
        _lab_rows.append(row)

    def _lab_check(cond, msg):
        if not cond:
            _lab_failures.append(msg)

    def _lab_say(who, what):
        renpy.say(who, what, interact=False)

    def _lab_probe_sample(trans, st, at):
        """Per-frame sampler: runs inside every render of the sprite_lab_probe transform.

        A top-level transition only exists while an interaction is running
        (end_transitions() drops it when the interaction ends), so the live
        transition has to be sampled per frame, not after a pause."""
        _lab_frames.append(_lab_trans_name(renpy.display.interface.ongoing_transition.get(None)))
        return 0

    def _lab_pause(t):
        """Hard pause; the per-frame transitions seen are attached to the next _lab() row."""
        global _lab_last_frames, _lab_frames
        _lab_frames = []
        renpy.pause(t, hard=True)
        _lab_last_frames = list(_lab_frames)
        _lab_frames = []

    def _lab_verify():
        """The contract, measured from the rows the label recorded."""
        global _lab_failures
        _lab_failures = []
        R = {r["note"].split()[0]: r for r in _lab_rows}

        def sp(note, tag):
            return R[note]["sprites"].get(tag, {})

        def xoff(note, tag):
            return sp(note, tag).get("xoffset")

        def alpha(note, tag):
            return sp(note, tag).get("alpha")

        def chain(note, tag):
            return sp(note, tag).get("chain", [])

        def has(note, tag, flag):
            return any(flag in c for c in chain(note, tag))

        def width(note, tag):
            b = sp(note, tag).get("bounds") or ()
            return b[2] if len(b) >= 3 else None

        # Stage facts (positions.rpy): char_right xoffset +576, char_left -576, char_center 0.
        # C1 entrance: starts off-screen (+1340) + transparent, is in flight at +0.15 s,
        # settles on the slot opaque.
        x = xoff("L1", "dn")
        _lab_check(x is not None and 576 < x < 1340, "C1 dn mid-entrance xoffset %r" % (x,))
        _lab_check(0.0 <= (alpha("L1", "dn") or 1.0) < 1.0, "C1 dn alpha during entrance %r" % (alpha("L1", "dn"),))
        _lab_check(chain("L1", "dn")[:1] == ["ATLTransform:char_right"], "C1 dn chain at entrance %r" % (chain("L1", "dn"),))
        _lab_check(xoff("L2", "dn") == 576.0 and alpha("L2", "dn") == 1.0,
                   "C1 dn settled xoffset/alpha %r/%r" % (xoff("L2", "dn"), alpha("L2", "dn")))
        _lab_check(sp("L2", "dn")["slot"] == "char_right", "C1 dn slot %r" % (sp("L2", "dn")["slot"],))
        _lab_check(sp("L2", "dn")["at"] == ["char_right"], "C1 dn at-list %r" % (sp("L2", "dn")["at"],))

        # C2 re-show without `at` keeps the slot transform (and so the position).
        _lab_check(sp("L3", "dn")["slot"] == "char_right" and xoff("L3", "dn") == 576.0,
                   "C2 slot kept on re-show: %r %r" % (sp("L3", "dn")["slot"], xoff("L3", "dn")))
        _lab_check(sp("L3", "dn")["reg"] == "dn smile", "C2 expression from the script %r" % (sp("L3", "dn")["reg"],))

        # C3 re-show with a new slot glides there (on replace); slot outermost, reaction inner.
        x = xoff("L4", "dn")
        _lab_check(x is not None and -576 < x < 576, "C3 dn mid-glide xoffset %r" % (x,))
        _lab_check(sp("L4", "dn")["slot"] == "char_left", "C3 dn slot on glide %r" % (sp("L4", "dn")["slot"],))
        _lab_check(chain("L4", "dn")[:2] == ["ATLTransform:char_left", "ATLTransform:nod"],
                   "C3 chain order slot > reaction: %r" % (chain("L4", "dn")[:2],))
        _lab_check(sp("L4", "dn")["at"] == ["nod", "char_left"], "C3 at-list kept %r" % (sp("L4", "dn")["at"],))
        _lab_check(xoff("L4b", "dn") == -576.0, "C3 dn settled at left slot xoffset %r" % (xoff("L4b", "dn"),))

        # C4 a show without slot gets one (dn holds char_left, so pl -> char_right).
        _lab_check(sp("L5b", "pl")["slot"] == "char_right" and xoff("L5b", "pl") == 576.0,
                   "C4 pl placed %r %r" % (sp("L5b", "pl")["slot"], xoff("L5b", "pl")))
        x = xoff("L5", "pl")
        _lab_check(x is not None and 576 < x < 1340, "C4 pl entrance in flight %r" % (x,))

        # C5 mouth: speaker Talk, listener NTalk, dim on listeners only; narration clears it.
        pl_row = next((r for r in _sprite_stage["trace"] if r["speakers"] == ["pl"]), None)
        dn_row = next((r for r in _sprite_stage["trace"] if r["speakers"] == ["dn"]), None)
        nm_row = next((r for r in _sprite_stage["trace"] if r["speakers"] == []), None)
        _lab_check(pl_row is not None and dn_row is not None and nm_row is not None, "C5 trace rows %r" % (len(_sprite_stage["trace"]),))

        def mouths(row):
            return dict((t, (name, mouth, dim)) for (t, name, mouth, dim, slot, pop) in row["sprites"])

        if pl_row is not None:
            m = mouths(pl_row)
            _lab_check(m.get("pl", (None, None, None))[1] == "talk", "C5 pl mouth while speaking %r" % (m.get("pl"),))
            _lab_check(m.get("dn", (None, None, None))[1] == "ntalk", "C5 dn mouth while listening %r" % (m.get("dn"),))
            _lab_check(m.get("dn", (None, None, None))[2] is True and m.get("pl", (None, None, None))[2] is False,
                       "C5 dim flags pl/dn %r %r" % (m.get("pl"), m.get("dn")))
            _lab_check(m.get("pl", (None, None, None))[0] == "pl sadTalk", "C5 pl talk image %r" % (m.get("pl"),))
        if dn_row is not None:
            m = mouths(dn_row)
            _lab_check(m.get("dn", (None, None, None))[1] == "talk" and m.get("pl", (None, None, None))[1] == "ntalk",
                       "C5 mouths swap when dn speaks %r %r" % (m.get("dn"), m.get("pl")))
            _lab_check(m.get("pl", (None, None, None))[2] is True and m.get("dn", (None, None, None))[2] is False,
                       "C5 dim swaps when dn speaks %r %r" % (m.get("pl"), m.get("dn")))
        if nm_row is not None:
            m = mouths(nm_row)
            _lab_check(m.get("pl", (None, None, None))[2] is False and m.get("dn", (None, None, None))[2] is False,
                       "C5 narration clears dim %r %r" % (m.get("pl"), m.get("dn")))
        _lab_check(sp("L6", "pl")["reg"] == "pl sadTalk" and sp("L6", "dn")["reg"] == "dn smileNTalk",
                   "C5 live images while pl speaks %r %r" % (sp("L6", "pl")["reg"], sp("L6", "dn")["reg"]))
        _lab_check(has("L7", "pl", "dim") and not has("L7", "dn", "dim"), "C5 live chain dim flags at L7 %r" % (chain("L7", "pl"),))
        _lab_check(not has("L8", "pl", "dim") and not has("L8", "dn", "dim"), "C5 dim cleared on narration %r" % (chain("L8", "pl"),))
        _lab_check(not has("L6", "pl", "fn=_sprite_pop_fn") and not has("L7", "dn", "fn=_sprite_pop_fn"),
                   "C5 no pop on the first line / on a speaker change")

        # C6 a script expression change pops once, on the next say; then the sprite is back to size.
        _lab_check(sp("L9a", "dn")["reg"] == "dn angry" and sp("L9a", "dn")["slot"] == "char_left",
                   "C6 script show keeps slot %r %r" % (sp("L9a", "dn")["reg"], sp("L9a", "dn")["slot"]))
        _lab_check(has("L9b", "dn", "fn=_sprite_pop_fn") and sp("L9b", "dn")["reg"] == "dn angryNTalk",
                   "C6 pop transform after expression change %r %r" % (chain("L9b", "dn"), sp("L9b", "dn")["reg"]))
        _lab_check(width("L9c", "dn") == 750.0 and xoff("L9c", "dn") == -576.0,
                   "C6 pop settled: width/xoffset %r %r" % (width("L9c", "dn"), xoff("L9c", "dn")))
        _lab_check(not has("L9b", "pl", "fn=_sprite_pop_fn"), "C6 pop only on the changed sprite")

        # C7 exits run a transition when animations are on, none when off.
        def seen(note):
            return sorted(set(n for n in R[note]["frames"] if n is not None))

        _lab_check(seen("L10") == ["sprite_exit_left"], "C7 exit transition seen per frame %r" % (seen("L10"),))
        _lab_check(len(R["L10"]["frames"]) >= 2, "C7 frames sampled during the exit %d" % (len(R["L10"]["frames"]),))
        _lab_check("dn" not in R["L10"]["sprites"], "C7 dn gone from the stage after hide")
        _lab_check(seen("L10b") == [], "C7 exit finished, transitions %r" % (seen("L10b"),))
        _lab_check(seen("L11") == [], "C7 no exit transition with animations off %r" % (seen("L11"),))
        _lab_check(sp("L11b", "gk")["slot"] == "char_center" and xoff("L11b", "gk") == 0.0 and alpha("L11b", "gk") == 1.0,
                   "C7 animations off: gk placed instantly %r %r %r" % (sp("L11b", "gk")["slot"], xoff("L11b", "gk"), alpha("L11b", "gk")))

        # C8 teacher slot.
        _lab_check(sp("L12", "cd")["slot"] == "char_teacher" and xoff("L12", "cd") == 0.0,
                   "C8 cd teacher slot %r %r" % (sp("L12", "cd")["slot"], xoff("L12", "cd")))
        _lab_check(sp("L12", "gk")["slot"] == "char_center", "C8 gk keeps char_center with the teacher %r" % (sp("L12", "gk")["slot"],))

        # C9 scene with sprites on stage runs the scene fade; stage is empty afterwards.
        _lab_check(seen("L13") == ["sprite_scene_fade"], "C9 scene fade seen per frame %r" % (seen("L13"),))
        _lab_check(not R["L14"]["sprites"], "C9 stage empty after scene %r" % (list(R["L14"]["sprites"]),))

        # C10 legacy position idioms are swapped for the slot transform (legacy_idioms.rpy):
        # enter("left") -> char_left with the standard entrance; dn_default/slide_in_right/
        # char_focus collapse to char_right; a reaction given next to the alias is kept.
        _lab_check(sp("L15", "gk")["slot"] == "char_left" and chain("L15", "gk")[:1] == ["ATLTransform:char_left"],
                   "C10 enter(left) -> char_left only %r %r" % (sp("L15", "gk")["slot"], chain("L15", "gk")))
        _lab_check(-1340 < (xoff("L15", "gk") or 0.0) < -576 and (alpha("L15", "gk") or 1.0) < 1.0,
                   "C10 legacy entrance in flight at +0.15 %r %r" % (xoff("L15", "gk"), alpha("L15", "gk")))
        _lab_check(sp("L16", "dn")["slot"] == "char_right" and chain("L16", "dn")[:1] == ["ATLTransform:char_right"]
                   and xoff("L16", "dn") == 576.0,
                   "C10 dn_default/slide_in_right/char_focus -> char_right %r %r %r" % (sp("L16", "dn")["slot"], chain("L16", "dn"), xoff("L16", "dn")))
        _lab_check(sp("L17", "pl")["slot"] == "char_left"
                   and chain("L17", "pl")[:2] == ["ATLTransform:char_left", "ATLTransform:nod"],
                   "C10 pl_default + nod keeps the reaction %r %r" % (sp("L17", "pl")["slot"], chain("L17", "pl")))
        _lab_check(not R["L18"]["sprites"], "C10 stage empty after the legacy scene %r" % (list(R["L18"]["sprites"]),))

        # No errors from the system.
        _lab_check(not _sprite_stage["log"], "system log %r" % (_sprite_stage["log"],))

        return len(_lab_failures)

    def _lab_write():
        import json
        import os
        ev = os.path.join(renpy.config.basedir, "specs", "sprite-direction", "evidence")
        os.makedirs(ev, exist_ok=True)
        rows = _lab_rows
        failures = list(_lab_failures)
        trace = _sprite_stage["trace"]
        log = list(_sprite_stage["log"])
        with open(os.path.join(ev, "sprite_lab.json"), "w", encoding="utf-8") as f:
            json.dump({"rows": rows, "failures": failures, "trace": trace, "log": log}, f, indent=1, default=str)
        lines = []
        for r in rows:
            lines.append("== %-45s transition=%s" % (r["note"], r["transition"]))
            if r.get("frames"):
                lines.append("      frames=%d transitions seen=%s" % (len(r["frames"]), sorted(set(n for n in r["frames"] if n is not None))))
            if r["transition"] is not None or "L10 " in r["note"] or "L13" in r["note"]:
                lines.append("      " + r["diag"])
                for q in r["queued"]:
                    lines.append("      queued %s suppress_before=%s pending=%s old_scene=%s" % (q[0], q[1], q[3], q[4]))
            for t, v in r["sprites"].items():
                lines.append("   %-3s %-24s slot=%-13s xoffset=%-8s alpha=%-5s zorder=%s" % (
                    t, v["reg"], v["slot"], v["xoffset"], v["alpha"], v["zorder"]))
                lines.append("        chain  %s" % (" > ".join(v["chain"]),))
                lines.append("        bounds %s" % (v["bounds"],))
            if r["log"]:
                lines.append("   log %s" % (r["log"],))
        lines.append("")
        lines.append("trace (say hook):")
        for row in trace:
            lines.append("   %s who=%s speakers=%s" % (row["where"], row["who"], row["speakers"]))
            for (t, name, mouth, dim, slot, pop) in row["sprites"]:
                lines.append("      %-3s -> %-24s mouth=%-5s dim=%-5s pop=%-5s slot=%s" % (t, name, mouth, dim, pop, slot))
        lines.append("")
        lines.append("failures: %d" % len(failures))
        for m in failures:
            lines.append("   " + m)
        with open(os.path.join(ev, "sprite_lab.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        return len(failures)

    def _lab_run():
        """Verify (recording any exception as a failure), write evidence, return #failures."""
        global _lab_failures
        try:
            renpy.config.dismiss_blocking_transitions = _lab_dismiss_bak
            _lab_verify()
        except Exception as e:
            _lab_failures.append("verify raised %r" % (e,))
            import traceback
            _lab_failures.append(traceback.format_exc().replace("\n", " | "))
        _lab_write()
        return len(_lab_failures)


# Per-frame probe shown for the whole label (see _lab_probe_sample).
transform sprite_lab_probe:
    function _lab_probe_sample


# The label runs as the game (started from the main menu by the testcase) and ends in
# an indefinite hard pause; the testcase verifies, writes the evidence and quits.
label sprite_lab:

    scene bg class
    show expression Null() as _labprobe at sprite_lab_probe zorder 9999
    $ _lab("L0 scene")

    show dn angry at char_right
    $ _lab_pause(0.15)
    $ _lab("L1 dn entrance +0.15")
    $ _lab_pause(0.6)
    $ _lab("L2 dn settled")

    show dn smile
    $ _lab("L3 re-show same slot, no at")

    show dn at nod, char_left
    $ _lab_pause(0.1)
    $ _lab("L4 glide +0.1")
    $ _lab_pause(0.6)
    $ _lab("L4b glide settled")

    show pl sad
    $ _lab_pause(0.15)
    $ _lab("L5 pl no slot +0.15")
    $ _lab_pause(0.6)
    $ _lab("L5b pl settled")

    $ _lab_say(pl, "Xin chào Nghĩa.")
    $ _lab("L6 pl speaks")
    $ _lab_say(dn, "Chào Phong.")
    $ _lab("L7 dn speaks")
    $ _lab_say(None, "Hai người đứng im.")
    $ _lab("L8 narration")
    $ _lab_say(pl, "Cậu giận à?")
    $ _lab("L8b pl speaks again")

    show dn angry at char_left
    $ _lab_pause(0.05)
    $ _lab("L9a dn angry shown by script")
    $ _lab_say(pl, "Sao mặt cậu thế?")
    $ _lab("L9b pop on dn")
    $ _lab_pause(0.5)
    $ _lab("L9c pop settled")

    hide dn
    $ _lab_pause(0.15)
    $ _lab("L10 hide dn +0.15")
    $ _lab_pause(0.5)
    $ _lab("L10b exit finished")

    $ persistent.sprite_animations = False
    hide pl
    $ _lab_pause(0.1)
    $ _lab("L11 animations off: hide pl")
    show gk neutral
    $ _lab_pause(0.15)
    $ _lab("L11b animations off: show gk, no slot")

    $ persistent.sprite_animations = True
    hide gk
    show cd neutral
    $ _lab_pause(0.6)
    show gk neutral
    $ _lab_pause(0.6)
    $ _lab("L12 cd teacher + gk")

    scene bg class
    $ _lab_pause(0.3)
    $ _lab("L13 scene with sprites on stage +0.3")
    $ _lab_pause(0.5)
    $ _lab("L14 settled")

    # Legacy position idioms (legacy_idioms.rpy): the stage swaps them for the slot.
    show gk neu at enter("left")
    $ _lab_pause(0.15)
    $ _lab("L15 legacy enter(left) +0.15")
    $ _lab_pause(0.6)

    show dn eat at dn_default, slide_in_right, char_focus("dn")
    $ _lab_pause(0.6)
    $ _lab("L16 legacy dn_default slide_in_right char_focus")

    show pl eating at pl_default, nod
    $ _lab_pause(0.6)
    $ _lab("L17 legacy pl_default + nod")

    scene bg class
    $ _lab_pause(0.6)
    $ _lab("L18 scene clears legacy sprites")
    $ _lab_done = True
    $ renpy.pause(hard=True)
    return


testcase sprite_lab:
    $ _lab_reset()
    run Start("sprite_lab")
    advance until eval renpy.store._lab_done timeout 300
    $ _lab_failures_n = _lab_run()
    assert eval _lab_failures_n == 0
