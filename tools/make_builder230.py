#!/usr/bin/env python3
"""Build the round-230 build script from the round-229 one (a pure heal skips a unit with no healing left)."""

SRC = "C:/Users/vlady/Desktop/WH3_mod/mod_source/releases/20261230_nodouble_harness227/build_and_install229.py"
DST = "C:/Users/vlady/Desktop/WH3_mod/mod_source/releases/20261231_heallimit_harness228/build_and_install230.py"
ANCHOR = 'print("ROUND 229 GATE OK: no doubled support cast")\n'
ADD = ANCHOR + '''# ROUND 230: a pure heal skips a unit of ours with no healing left, the list comes from the game data
import gen_pure_heal_keys as _gh230
_h230 = _gh230.derive(script_txt)
assert ('FOURTH.PURE_HEAL_TEXT = "%s"\\n' % _gh230.text(_h230)) in script_txt, \\
    "BUILD REFUSED (round 230): the pure heal list differs from the game data"
assert script_txt.count("FOURTH.heal_spent(") == 5, (
    "BUILD REFUSED (round 230): the check and its 4 places", script_txt.count("FOURTH.heal_spent("))
print("ROUND 230 GATE OK: %d pure heals skip a unit with no healing left" % len(_h230))
'''


def main():
    src = open(SRC, encoding="utf-8").read()
    assert src.count(ANCHOR) == 1, src.count(ANCHOR)
    src = src.replace(ANCHOR, ADD).replace("20261230_nodouble_harness227", "20261231_heallimit_harness228")
    open(DST, "w", encoding="utf-8", newline="\n").write(src)
    print("wrote", DST)


if __name__ == "__main__":
    main()
