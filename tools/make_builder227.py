#!/usr/bin/env python3
"""Build the round-227 build script from the round-226 one (the arm-everything button without a wheel)."""

SRC = "C:/Users/vlady/Desktop/WH3_mod/mod_source/releases/20261224_livereads_harness224/build_and_install226.py"
DST = "C:/Users/vlady/Desktop/WH3_mod/mod_source/releases/20261224_allbutton_harness225/build_and_install227.py"
ANCHOR = 'print("ROUND 226 GATE OK: readiness, armour and hit points are read live, with the timers and tables as fallback")\n'
ADD = ANCHOR + '''# ROUND 227: the ALL button asks for the battle panel itself when no ability badge has taught it yet
assert script_txt.count('core:get_ui_root():Find("hud_battle", false)') == 1, "BUILD REFUSED (round 227): one ask, in FOURTH.hud_panel"
assert script_txt.count("if own then badge_parent = FOURTH.hud_panel() end") == 1, "BUILD REFUSED (round 227): the ask in the ALL button's tick"
assert script_txt.count("local own = any and badge_parent == nil and st.own_fails < MAX_BADGE_ATTEMPTS") == 1, (
    "BUILD REFUSED (round 227): only for a selection that owns an ability of ours, with a limit")
print("ROUND 227 GATE OK: the ALL button does not wait for a wheel")
'''


def main():
    src = open(SRC, encoding="utf-8").read()
    assert src.count(ANCHOR) == 1, src.count(ANCHOR)
    src = src.replace(ANCHOR, ADD).replace("20261224_livereads_harness224", "20261224_allbutton_harness225")
    open(DST, "w", encoding="utf-8", newline="\n").write(src)
    print("wrote", DST)


if __name__ == "__main__":
    main()
