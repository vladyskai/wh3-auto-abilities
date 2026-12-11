#!/usr/bin/env python3
"""Build the round-224 build script from the round-223 one (the game patch of 2026-12-08, Steam build 27229048).
REBASED: the round-192 gate's Moulder count 28 -> 30 (the game gave the attribute to the two Thanquol on Boneripper
variants). ROUND 224 GATE: the two new charge-hold rows are there, and every entry key with more than one use in the
game's table and its hold equal to the game's recharge for the two new rows."""

SRC = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261207_badgestyle_harness221\build_and_install223.py"
DST = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261211_patch_harness222\build_and_install224.py"
OLD192 = 'assert len(_gr192.derive_moulder()) == 28, '
NEW192 = 'assert len(_gr192.derive_moulder()) == 30, '   # round 224: + Thanquol on Boneripper x2
ANCHOR = ('print("ROUND 223 GATE OK: badges show letters by default and the game\'s green tick / red cross when the MCT page\'s "\n'
          '      "checkbox wrote \'symbols\' into the style file")\n')
ADD = ANCHOR + r'''# ROUND 224 (the game patch of 2026-12-08, Steam build 27229048): derived tables only. The generated tables are
# compared with the game data by their own gates above (reload, lock times, blob tables, contact, rule sets).
import csv as _csv224
import gamedata_paths as _gp224
with open(_gp224.GAMEDATA + r"\unit_spec_abil.tsv", encoding="utf-8-sig") as _f224:
    _rows224 = list(_csv224.reader(_f224, delimiter="\t"))
_h224 = {n: i for i, n in enumerate(_rows224[0])}
_game224 = {r[0]: r for r in _rows224[2:] if r}
for _k224 in ("wh3_dlc23_spell_bound_the_withering", "wh3_dlc23_spell_bound_enfeebling_foe"):
    _r224 = _game224[_k224]
    assert int(_r224[_h224["num_uses"]]) == 2, "BUILD REFUSED (round 224): %s no longer has 2 uses" % _k224
    _row224 = '\t\t["%s"] = %d,\n' % (_k224, int(float(_r224[_h224["recharge_time"]])))
    assert script_txt.count(_row224) == 1, "BUILD REFUSED (round 224): the hold row differs from the game's recharge: " + _k224
assert " wh3_main_lord_abilities_bloodthirst=85" in script_txt, "BUILD REFUSED (round 224): Bloodthirst's lock is not 85 s"
print("ROUND 224 GATE OK: the 2026-12-08 patch: two charge-hold rows at the game's recharge, the Moulder set 30, "
      "the generated tables match the new game data")
'''


def main():
    src = open(SRC, encoding="utf-8").read()
    assert src.count(ANCHOR) == 1, src.count(ANCHOR)
    assert src.count(OLD192) == 1
    src = src.replace(OLD192, NEW192).replace(ANCHOR, ADD)
    src = src.replace("20261207_badgestyle_harness221", "20261211_patch_harness222")
    open(DST, "w", encoding="utf-8", newline="\n").write(src)
    print("wrote", DST)


if __name__ == "__main__":
    main()
