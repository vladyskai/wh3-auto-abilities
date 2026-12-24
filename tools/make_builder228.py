#!/usr/bin/env python3
"""Build the round-228 build script from the round-227 one (the arm-everything button after the selection is cleared)."""

SRC = "C:/Users/vlady/Desktop/WH3_mod/mod_source/releases/20261224_allbutton_harness225/build_and_install227.py"
DST = "C:/Users/vlady/Desktop/WH3_mod/mod_source/releases/20261224_allbutton2_harness226/build_and_install228.py"
ANCHOR = 'print("ROUND 227 GATE OK: the ALL button does not wait for a wheel")\n'
ADD = ANCHOR + '''# ROUND 228: the last selected unit does not count once its own card reads unselected
assert script_txt.count("FOURTH.card_states = states") == 1, "BUILD REFUSED (round 228): the card states are kept"
assert script_txt.count("if st ~= nil and FOURTH.CARD_UNSELECTED_STATES[st] == true then targets[1] = nil end") == 1, (
    "BUILD REFUSED (round 228): FOURTH.all_targets asks the card")
print("ROUND 228 GATE OK: the ALL button leaves with the selection")
'''


def main():
    src = open(SRC, encoding="utf-8").read()
    assert src.count(ANCHOR) == 1, src.count(ANCHOR)
    src = src.replace(ANCHOR, ADD).replace("20261224_allbutton_harness225", "20261224_allbutton2_harness226")
    open(DST, "w", encoding="utf-8", newline="\n").write(src)
    print("wrote", DST)


if __name__ == "__main__":
    main()
