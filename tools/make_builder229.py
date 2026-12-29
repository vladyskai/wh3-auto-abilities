#!/usr/bin/env python3
"""Build the round-229 build script from the round-228 one (no doubled support cast)."""

SRC = "C:/Users/vlady/Desktop/WH3_mod/mod_source/releases/20261224_allbutton2_harness226/build_and_install228.py"
DST = "C:/Users/vlady/Desktop/WH3_mod/mod_source/releases/20261230_nodouble_harness227/build_and_install229.py"
ANCHOR = 'print("ROUND 228 GATE OK: the ALL button leaves with the selection")\n'
# round 180's gate pins the line the wavering picker had: round 229 adds a condition after it, the target rule stays
PIN_OLD = 'FOURTH.ab_atarget_ok(other) then   -- ROUND 180" in script_txt'
PIN_NEW = 'FOURTH.ab_atarget_ok(other)   -- ROUND 180\\n\\t\\t\\t\\t\\tand FOURTH.ally_free(other) then" in script_txt'
ADD = ANCHOR + '''# ROUND 229: a support cast skips a unit of ours that already has the effect or was just given it
assert script_txt.count("function FOURTH.ally_free(u)") == 1, "BUILD REFUSED (round 229): the check exists"
assert script_txt.count("FOURTH.note_given(given_to, ability)") == 1, "BUILD REFUSED (round 229): accepted orders are kept"
assert script_txt.count("FOURTH.ally_free(other)") == 5, (
    "BUILD REFUSED (round 229): every picker of one of our units asks it", script_txt.count("FOURTH.ally_free(other)"))
assert script_txt.count("FOURTH.ally_free(unit)") == 10, (
    "BUILD REFUSED (round 229): the caster's own arms ask it", script_txt.count("FOURTH.ally_free(unit)"))
print("ROUND 229 GATE OK: no doubled support cast")
'''


def main():
    src = open(SRC, encoding="utf-8").read()
    assert src.count(ANCHOR) == 1, src.count(ANCHOR)
    assert src.count(PIN_OLD) == 1, src.count(PIN_OLD)
    src = src.replace(PIN_OLD, PIN_NEW)
    src = src.replace(ANCHOR, ADD).replace("20261224_allbutton2_harness226", "20261230_nodouble_harness227")
    open(DST, "w", encoding="utf-8", newline="\n").write(src)
    print("wrote", DST)


if __name__ == "__main__":
    main()
