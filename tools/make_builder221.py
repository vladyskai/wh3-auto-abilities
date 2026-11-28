#!/usr/bin/env python3
"""Build the round-221 build script from the round-220 one (sign-off: The Liber Mortis on ally_ground_melee_best).
ROUND 221 GATE: the entry rides the new family with the game's own ranges (effect range 35 m, cast range 150 m), the
evaluator is wired once, the minimum is the named constant, the re-check knows the new mode.
REBASE: the melee_unwavering entry count 278 -> 277 (The Liber Mortis left the family)."""
import re

SRC = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261128_placed_harness218\build_and_install220.py"
DST = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261128_liber_harness219\build_and_install221.py"
ANCHOR_HEAD = 'print("ROUND 220 GATE OK: %d placed effects fire on the move (the ANIM set holds %d keys, every animated projectile "\n'
ANCHOR_TAIL = "      % (len(_placed220), len(_anim220)))\n"
ADD = r'''# ROUND 221 (sign-off): The Liber Mortis on ally_ground_melee_best (user ruling 2026-11-28: "A, best melee spot").
import gamedata_paths as _gd221
_row221 = None
for _l221 in open(os.path.join(_gd221.GAMEDATA, "unit_spec_abil.tsv"), encoding="utf-8"):
    _c221 = _l221.rstrip("\n").split("\t")
    if _c221[0] == "wh2_dlc09_lord_abilities_the_liber_mortis":
        _row221 = _c221
assert _row221 is not None and float(_row221[4]) == 35.0 and float(_row221[14]) == 150.0, \
    "BUILD REFUSED (round 221): the game's row of The Liber Mortis is not effect range 35 m / cast range 150 m any more"
assert script_txt.count('\t{ marker = "the_liber_mortis", name = "The Liber Mortis", trigger = "ally_ground_melee_best",\n'
                        '\t\tbadge = "zz_auto_badge_the_liber_mortis",\n'
                        '\t\tkeys = { "wh2_dlc09_lord_abilities_the_liber_mortis" },\n'
                        '\t\taura_real = 35,\n\t\tally_range_real = 150,\n'
                        '\t\tstart_armed = true,   -- ROUND 221: its old family started armed\n'
                        '\t\tox = 0, oy = 0 },\n') == 1 \
    and script_txt.count('trigger = "ally_ground_melee_best"') == 1, \
    "BUILD REFUSED (round 221): The Liber Mortis is not on ally_ground_melee_best with the game's ranges"
assert script_txt.count("\nfunction FOURTH.evaluate_ally_ground_melee_best(unit, routing)\n") == 1 \
    and script_txt.count("\tally_ground_melee_best = FOURTH.evaluate_ally_ground_melee_best,   -- ROUND 221\n") == 1 \
    and script_txt.count("\nFOURTH.MELEE_SPOT_MIN_UNITS = 2 ") == 1 \
    and script_txt.count("\t\tif c.gap <= reach and c.n >= FOURTH.MELEE_SPOT_MIN_UNITS then\n") == 1 \
    and script_txt.count('\tFOURTH.ah_mode = "melee_spot"\n') == 1 \
    and script_txt.count('\t\tif FOURTH.ah_mode == "melee_spot" then\n\t\t\thp_ok = (FOURTH.ah_in_melee(chosen) == true)\n\t\tend\n') == 1 \
    and script_txt.count('\t\t\tif FOURTH.ah_mode == "melee_spot" then   -- ROUND 221') == 1, \
    "BUILD REFUSED (round 221): the melee-spot evaluator or its pre-cast re-check is not wired as tested"
print("ROUND 221 GATE OK: The Liber Mortis fires on the ground under our unit in melee with the most value of our "
      "units in melee around it (two or more), within the range rule's bound of its 150 m")
'''


def main():
    src = open(SRC, encoding="utf-8").read()
    i = src.index(ANCHOR_HEAD)
    j = src.index(ANCHOR_TAIL, i) + len(ANCHOR_TAIL)
    src = src[:j] + ADD + src[j:]
    pat = r"""(script_txt\.count\('trigger = "melee_unwavering"'\) == )278(?!\d)"""
    n = len(re.findall(pat, src))
    assert n >= 4, n
    src = re.sub(pat, r"\g<1>277", src)
    print("melee_unwavering 278 -> 277:", n)
    # REBASE: the ally_range_real field count 80 -> 81 (The Liber Mortis now carries its real 150 m cast range)
    old = ('assert script_txt.count("\\t\\tally_range_real = ") == 80, "the ally_range_real fields are not 80 '
           '(81 - Master Rune of Oath & Steel, round 201)"')
    new = ('assert script_txt.count("\\t\\tally_range_real = ") == 81, "the ally_range_real fields are not 81 '
           '(80 + The Liber Mortis, round 221)"')
    assert src.count(old) == 1, src.count(old)
    src = src.replace(old, new)
    src = src.replace("20261128_placed_harness218", "20261128_liber_harness219")
    open(DST, "w", encoding="utf-8", newline="\n").write(src)
    print("wrote", DST)


if __name__ == "__main__":
    main()
