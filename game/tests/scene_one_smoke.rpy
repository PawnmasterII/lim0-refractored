## Automated smoke tests for Scene One.
##
## Run from the Ren'Py SDK root:
##     renpy.exe <path-to-project> test              # every testcase, then the game closes
##     renpy.exe <path-to-project> test smoke_truant # one testcase by name
##
## The game window opens, each testcase clicks Start on the main menu and plays a
## route with the harness at the bottom of this file answering the text menus and the
## name prompt. Seat picks and the game-over rewind are real mouse clicks. A testcase
## passes only when it reaches the labels and screens it waits for; otherwise it times
## out and fails. The exit code is 0 when everything passed and 1 otherwise.
##
## The harness is active ONLY when the game was launched with the `test` command.
## Picked choices and reached labels are traced to game/tests/trace.log.

## Between testcases the game is left mid-route, in the top-level context, where `run
## Start()` cannot jump out. So every testcase starts from the main menu, returning to it
## with a full restart when the previous case left the game elsewhere (the same pattern
## as the SDK's own suites), and the game closes when the run ends.

testsuite global:
    before testcase:
        if not screen "main_menu":
            run MainMenu(confirm=False)
        assert screen "main_menu"

    teardown:
        $ renpy.store._test_write_trace()
        $ renpy.store._test_write_log()
        exit

## --- Game-over cards ---------------------------------------------------------

testcase smoke_truant:
    $ renpy.store._test_policy([["Quay lưng"]])
    run Start()
    advance until label game_over_truant timeout 600
    advance until screen "game_over_card" timeout 60
    assert screen "game_over_card"
    assert eval quick_menu == False
    screenshot "smoke_truant_card.png"
    click pos (284, 891)
    advance until screen "seat_choice" timeout 600
    assert screen "seat_choice"
    assert eval quick_menu == True

testcase smoke_health:
    $ renpy.store._test_policy([["Dừng lại"]])
    run Start()
    advance until label game_over_health timeout 600
    advance until screen "game_over_card" timeout 60
    assert screen "game_over_card"
    assert eval quick_menu == False
    screenshot "smoke_health_card.png"
    click pos (284, 891)
    advance until screen "seat_choice" timeout 600
    assert screen "seat_choice"
    assert eval quick_menu == True

testcase smoke_missout:
    $ renpy.store._test_policy([["Rẽ vào con hẻm"], ["Không ngồi xuống"], ["Từ chối"]])
    run Start()
    advance until label standing_refuse_help timeout 600
    advance until screen "game_over_card" timeout 120
    assert screen "game_over_card"
    assert eval quick_menu == False
    screenshot "smoke_missout_card.png"
    click pos (284, 891)
    advance until screen "seat_choice" timeout 600
    assert screen "seat_choice"
    assert eval quick_menu == True

## --- Seated routes -----------------------------------------------------------

testcase smoke_seat1_first:
    $ renpy.store._test_policy([["Rẽ vào con hẻm"], ["Ngồi xuống"]])
    run Start()
    advance until screen "seat_choice" timeout 600
    screenshot "smoke_seat_screen.png"
    click pos (1140, 540)
    advance until label scene_end timeout 600
    assert eval seating_choice == "seat1"

testcase smoke_seat1_last:
    $ renpy.store._test_policy([["Rẽ vào con hẻm"], ["Ngồi xuống"], "last"])
    run Start()
    advance until screen "seat_choice" timeout 600
    click pos (1140, 540)
    advance until label scene_end timeout 600
    assert eval seating_choice == "seat1"

testcase smoke_seat2_first:
    $ renpy.store._test_policy([["Rẽ vào con hẻm"], ["Ngồi xuống"]])
    run Start()
    advance until screen "seat_choice" timeout 600
    click pos (1600, 540)
    advance until label scene_end timeout 600
    assert eval seating_choice == "seat2"

testcase smoke_seat2_last:
    $ renpy.store._test_policy([["Rẽ vào con hẻm"], ["Ngồi xuống"], "last"])
    run Start()
    advance until screen "seat_choice" timeout 600
    click pos (1600, 540)
    advance until label scene_end timeout 600
    assert eval seating_choice == "seat2"

testcase smoke_seat3_first:
    $ renpy.store._test_policy([["Rẽ vào con hẻm"], ["Ngồi xuống"]])
    run Start()
    advance until screen "seat_choice" timeout 600
    click pos (150, 540)
    advance until label scene_end timeout 600
    assert eval seating_choice == "seat3"

testcase smoke_seat3_last:
    $ renpy.store._test_policy([["Rẽ vào con hẻm"], ["Ngồi xuống"], "last"])
    run Start()
    advance until screen "seat_choice" timeout 600
    click pos (150, 540)
    advance until label scene_end timeout 600
    assert eval seating_choice == "seat3"

## --- Standing route ----------------------------------------------------------

testcase smoke_standing_first:
    ## Sit first, then use the seat screen's back button and choose to stand.
    $ renpy.store._test_policy([["Rẽ vào con hẻm"], ["Ngồi xuống chỗ trống"], ["Không ngồi xuống"]])
    run Start()
    advance until screen "seat_choice" timeout 600
    click pos (230, 954)
    advance until label scene_end timeout 600
    assert eval seating_choice == "standing"

testcase smoke_standing_last:
    ## "Không ngồi xuống" is picked at the seating menu, so the seat screen never opens.
    $ renpy.store._test_policy([["Rẽ vào con hẻm"], "last-safe"])
    run Start()
    advance until label scene_end timeout 600
    assert eval seating_choice == "standing"

## --- Harness -----------------------------------------------------------------

init 999 python:
    if getattr(renpy.game.args, "command", None) == "test":

        import io
        import os

        import renpy.exports as _exports

        ## `run Start()` restarts the game, which resets every store variable, so the
        ## policy state lives on this module instead.
        _exports._lim0_test = {"pick": [], "mode": "first", "choices": []}

        ## Choice texts that lead straight to a game-over card.
        _TEST_GAMEOVER_CHOICES = ("Quay lưng", "Dừng lại và đi vào", "Từ chối và nhấn mạnh")

        def _test_log(line, rewrite=False):
            path = os.path.join(renpy.config.gamedir, "tests", "trace.log")
            with io.open(path, "w" if rewrite else "a", encoding="utf-8") as f:
                f.write(line + u"\n")

        ## Menu policy: a list of entries consumed in menu order. An entry is a list of
        ## choice-text substrings (take the first choice that matches; the entry stays
        ## pending on a menu with no match), or the mode "first", "last" or "last-safe"
        ## (last choice that is not a game-over). Once the list is empty the last mode
        ## repeats, so a short policy plays a whole route.
        def _test_policy(entries):
            state = _exports._lim0_test
            state["pick"] = list(entries)
            state["mode"] = "first"
            state["choices"] = []
            _test_log(u"policy " + repr(entries), rewrite=True)

        def _test_safe_index(labels, step):
            for i in range(len(labels) - 1, -1, -1) if step < 0 else range(len(labels)):
                if not any(g in labels[i] for g in _TEST_GAMEOVER_CHOICES):
                    return i
            return 0

        def _test_choose(labels):
            state = _exports._lim0_test
            pick = state["pick"]

            while pick:
                entry = pick[0]

                if isinstance(entry, str):
                    pick.pop(0)
                    state["mode"] = entry
                    break

                for pref in entry:
                    for i, label in enumerate(labels):
                        if pref in label:
                            pick.pop(0)
                            return i

                # No match on this menu: leave the entry pending and take the default.
                break

            if state["mode"] == "last":
                return len(labels) - 1
            if state["mode"] == "last-safe":
                return _test_safe_index(labels, -1)
            return _test_safe_index(labels, 1)

        def _test_auto_menu(items, set_expr=None, args=None, kwargs=None, item_arguments=None):
            # items: (label, condition, value) triples, exactly like renpy.exports.menu.
            usable = [(i, label) for i, (label, cond, value) in enumerate(items)
                      if value is not None and renpy.python.py_eval(cond)]
            if not usable:
                return None

            positions = [i for i, label in usable]
            idx = positions[_test_choose([label for i, label in usable])]
            label = items[idx][0]
            _exports._lim0_test["choices"].append(label)
            _test_log(u"menu> " + label)
            value = items[idx][2]

            if set_expr:
                chosen_set = renpy.python.py_eval(set_expr)
                for item_label, cond, val in items:
                    if val == value:
                        try:
                            chosen_set.append(item_label)
                        except AttributeError:
                            chosen_set.add(item_label)

            return value

        _exports.menu = _test_auto_menu

        def _test_write_log():
            path = os.path.join(renpy.config.gamedir, "tests", "choices.log")
            with io.open(path, "w", encoding="utf-8") as f:
                f.write(u"\n".join(_exports._lim0_test["choices"]))

        def _test_write_trace():
            """Say-hook trace of the whole run (specs/sprite-direction: tools/check_trace.py reads it)."""
            import json
            ev = os.path.join(renpy.config.basedir, "specs", "sprite-direction", "evidence")
            if not os.path.isdir(ev):
                os.makedirs(ev)
            stage = getattr(renpy.store, "_sprite_stage", {})
            trace = list(getattr(_exports, "_sprite_trace_all", None) or stage.get("trace", []))
            with io.open(os.path.join(ev, "smoke_trace.json"), "w", encoding="utf-8") as f:
                f.write(json.dumps({"trace": trace, "log": list(stage.get("log", []))}, default=str))
            _exports._sprite_trace_all = []   # one file per suite run, not per process

        def _test_auto_input(prompt, default="", length=None, **kwargs):
            _test_log(u"input> " + prompt)
            return "Khai"

        renpy.input = _test_auto_input

        ## `until label X` depends on the test framework's label callback, which this SDK
        ## registers only on a script reload (renpy.reload_all). Register it here so the
        ## condition works from a fresh start, and trace every reached label for free.
        import renpy.test.testexecution as _testexec

        def _lim0_label_cb(name, abnormal):
            _testexec.reached_labels.add(name)
            _test_log(u"label " + name)

        if _lim0_label_cb not in renpy.config.label_callbacks:
            renpy.config.label_callbacks.append(_lim0_label_cb)
