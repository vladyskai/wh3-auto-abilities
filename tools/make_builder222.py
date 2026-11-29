#!/usr/bin/env python3
"""Build the round-222 build script from the round-221 one (sign-off: the look-alikes of The Liber Mortis).
ROUND 222 GATE: the five placeable areas ride ally_ground_melee_best with the game's own ranges, the two ally arms
carry the game's cast range, the Mantra's Tiger Warrior rule is still in the game's table and bound to the ally arm,
Change or Die! rides melee_or_wavering_aura with the game's 35 m area and no cast range.
REBASES: melee_unwavering 277 -> 271, ally_ground_melee_best 1 -> 6, the ally_range_real fields 81 -> 88."""
import re

SRC = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261128_liber_harness219\build_and_install221.py"
DST = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261129_lookalikes_harness220\build_and_install222.py"
ANCHOR_HEAD = 'print("ROUND 221 GATE OK: The Liber Mortis fires on the ground under our unit in melee with the most value of our "\n'
ANCHOR_TAIL = '      "units in melee around it (two or more), within the range rule\'s bound of its 150 m")\n'
ADD = r'''# ROUND 222 (sign-off): the look-alikes of The Liber Mortis (user 2026-11-29: "Yes, check them", "Yes, build them").
_rows222 = {}
for _l222 in open(os.path.join(_gd221.GAMEDATA, "unit_spec_abil.tsv"), encoding="utf-8"):
    _c222 = _l222.rstrip("\n").split("\t")
    _rows222[_c222[0]] = _c222
_spot222 = [("shield_of_the_old_ones", ["wh2_main_character_abilities_shield_of_the_old_ones"], 150),
            ("supreme_shield_of_the_old_ones", ["wh2_dlc12_character_abilities_supreme_shield_of_the_old_ones"], 150),
            ("gaze_of_khaine", ["wh2_dlc10_lord_abilities_gaze_of_khaine"], 100),
            ("lord_of_grand_cathay", ["wh3_dlc24_lord_abilities_lord_of_grand_cathay"], 100),
            ("breath_of_hatred", ["wh3_dlc23_bound_abilities_breath_of_hatred", "wh3_dlc23_character_abilities_breath_of_hatred"], 100)]
_arm222 = [("staff_of_damnation", "wh_main_spell_bound_staff_of_damnation", 200),
           ("offense_prayer", "wh3_cp1_character_abilities_offense_prayer", 100)]
_hdr222 = open(os.path.join(_gd221.GAMEDATA, "unit_spec_abil.tsv"), encoding="utf-8-sig").readline().rstrip("\n").split("\t")
_gi222 = _hdr222.index("target_ground")
for _m222, _keys222, _rng222 in _spot222:
    for _k222 in _keys222:
        _r222 = _rows222[_k222]
        assert float(_r222[4]) == 35.0 and float(_r222[14]) == float(_rng222) and _r222[_gi222] == "true", \
            "BUILD REFUSED (round 222): the game's row of %s is not a 35 m area placed on the ground within %d m" % (_k222, _rng222)
    assert script_txt.count('trigger = "ally_ground_melee_best",\n\t\tbadge = "zz_auto_badge_%s",\n\t\tkeys = { %s },\n'
                            '\t\taura_real = 35,\n\t\tally_range_real = %d,\n'
                            '\t\tstart_armed = true,   -- ROUND 222: its old family started armed (the best melee spot)\n'
                            '\t\tox = 0, oy = 0 },\n'
                            % (_m222, ", ".join('"%s"' % _k for _k in _keys222), _rng222)) == 1, \
        "BUILD REFUSED (round 222): %s is not on ally_ground_melee_best with the game's ranges" % _m222
for _m222, _k222, _rng222 in _arm222:
    _r222 = _rows222[_k222]
    assert float(_r222[14]) == float(_rng222) and _r222[_gi222] == "false", \
        "BUILD REFUSED (round 222): the game's row of %s is not a unit-targeted cast within %d m" % (_k222, _rng222)
    assert script_txt.count('trigger = "melee_unwavering",\n\t\tbadge = "zz_auto_badge_%s",\n\t\tkeys = { "%s" },\n'
                            '\t\tally_range_real = %d,\n'
                            '\t\tally_value_arm = true,   -- ROUND 222: the ally arm (the most valuable unit in melee)\n'
                            '\t\tox = 0, oy = 0 },\n' % (_m222, _k222, _rng222)) == 1, \
        "BUILD REFUSED (round 222): %s does not carry the ally arm with the game's cast range" % _m222
assert "unit_is_not_tiger_warrior\twh3_cp1_character_abilities_offense_prayer" in open(
    os.path.join(_gd221.GAMEDATA, "special_ability_to_invalid_target_flags_tables.tsv"), encoding="utf-8").read() \
    and script_txt.count("\tability.atarget = (FOURTH.CARD_ALLY_FAMILY[ability.trigger] or ability.ally_value_arm ~= nil)\n"
                         "\t\tand FOURTH.entry_codes(ability, FOURTH.ATARGET_BY_KEY) or nil\n") == 1 \
    and "wh3_cp1_character_abilities_offense_prayer=T;" in script_txt, \
    "BUILD REFUSED (round 222): the Mantra's Tiger Warrior rule is not bound to its ally arm"
_r222 = _rows222["wh3_dlc24_character_abilities_change_or_die"]
assert float(_r222[4]) == 35.0 and float(_r222[14]) == 0.0, \
    "BUILD REFUSED (round 222): the game's row of Change or Die! is not a 35 m area around the caster any more"
assert script_txt.count('\t{ marker = "change_or_die", name = "Change or Die!", trigger = "melee_or_wavering_aura",\n'
                        '\t\tbadge = "zz_auto_badge_change_or_die",\n'
                        '\t\tkeys = { "wh3_dlc24_character_abilities_change_or_die" },\n'
                        '\t\taura_real = 35,   -- ROUND 222') == 1 \
    and script_txt.count('trigger = "ally_ground_melee_best"') == 6 \
    and script_txt.count('trigger = "melee_or_wavering_aura"') == 4, \
    "BUILD REFUSED (round 222): Change or Die! or the family counts are not as tested"
print("ROUND 222 GATE OK: five placeable areas fire on the best melee spot, Staff of Damnation and Mantra of "
      "Righteousness take the ally arm (the Mantra: Tiger Warriors only), Change or Die! fires as an aura")
'''


def main():
    src = open(SRC, encoding="utf-8").read()
    i = src.index(ANCHOR_HEAD)
    j = src.index(ANCHOR_TAIL, i) + len(ANCHOR_TAIL)
    src = src[:j] + ADD + src[j:]
    pat = r"""(script_txt\.count\('trigger = "melee_unwavering"'\) == )277(?!\d)"""
    n = len(re.findall(pat, src))
    assert n >= 4, n
    src = re.sub(pat, r"\g<1>271", src)
    print("melee_unwavering 277 -> 271:", n)
    # the round-221 gate pinned The Liber Mortis alone on its family
    old = """    and script_txt.count('trigger = "ally_ground_melee_best"') == 1, \\\n"""
    assert src.count(old) == 1, src.count(old)
    src = src.replace(old, """    and script_txt.count('trigger = "ally_ground_melee_best"') == 6, \\\n""")
    old = ('assert script_txt.count("\\t\\tally_range_real = ") == 81, "the ally_range_real fields are not 81 '
           '(80 + The Liber Mortis, round 221)"')
    new = ('assert script_txt.count("\\t\\tally_range_real = ") == 88, "the ally_range_real fields are not 88 '
           '(81 + the seven look-alikes, round 222)"')
    assert src.count(old) == 1, src.count(old)
    src = src.replace(old, new)
    for old, new in __import__("json").load(open(r"C:\Users\vlady\Desktop\WH3_mod\tools\builder222_more.json", encoding="utf-8")):
        assert src.count(old) == 1, (old, src.count(old))
        src = src.replace(old, new)
    src = src.replace("20261128_liber_harness219", "20261129_lookalikes_harness220")
    open(DST, "w", encoding="utf-8", newline="\n").write(src)
    print("wrote", DST)


if __name__ == "__main__":
    main()
