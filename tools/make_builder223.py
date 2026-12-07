#!/usr/bin/env python3
"""Build the round-223 build script from the round-222 one (tuning, UI only: the badge style).
ROUND 223 GATE: the one letter write shows FOURTH.badge_text(letter), the symbol style names two icons that exist in
the game's own UI pack list (checked by hand in round 223: ui2.pack), the style file is read only at load, the MCT page
carries the checkbox and writes the same file name the battle script reads."""

SRC = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261129_lookalikes_harness220\build_and_install222.py"
DST = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261207_badgestyle_harness221\build_and_install223.py"
ANCHOR = ('print("ROUND 222 GATE OK: five placeable areas fire on the best melee spot, Staff of Damnation and Mantra of "\n'
          '      "Righteousness take the ally arm (the Mantra: Tiger Warriors only), Change or Die! fires as an aura")\n')
ADD = ANCHOR + r'''# ROUND 223 (tuning, UI only): the badge style (letters by default, the game's tick and cross as an MCT option).
_mct223 = open(SRC_ROOT + "/script/mct/settings/smart_ability_autocast.lua", encoding="utf-8").read()
assert script_txt.count("\tlocal ok_text = pcall(function() state.badge:SetText(FOURTH.badge_text(letter)) end)\n") == 1 \
    and script_txt.count(":SetText(") == script_txt.count(":SetText(FOURTH.badge_text(letter))") + _settext223, \
    "BUILD REFUSED (round 223): a badge text is written outside the one letter write"
assert script_txt.count('FOURTH.STYLE_FILE = "smart_ability_autocast_style.txt"\n') == 1 \
    and script_txt.count("FOURTH.badge_symbols = false\n") == 2 \
    and script_txt.count('\tA = "[[img:ui/skins/default/icon_check_green_22px.png]][[/img]]",\n') == 1 \
    and script_txt.count('\tM = "[[img:ui/skins/default/icon_cross_red_22px.png]][[/img]]",\n') == 1 \
    and script_txt.count("\nFOURTH.load_style()\n") == 1, \
    "BUILD REFUSED (round 223): the badge style block is not as tested"
assert _mct223.count('local STYLE_FILE = "smart_ability_autocast_style.txt"\n') == 1 \
    and _mct223.count('mod:add_new_option("badge_symbols", "checkbox")') == 1 \
    and _mct223.count('style:set_text("Tick and cross")') == 1 and "set_tooltip_text" not in _mct223, \
    "BUILD REFUSED (round 223): the MCT page's badge option is not as tested"
print("ROUND 223 GATE OK: badges show letters by default and the game's green tick / red cross when the MCT page's "
      "checkbox wrote 'symbols' into the style file")
'''


def main():
    src = open(SRC, encoding="utf-8").read()
    assert src.count(ANCHOR) == 1, src.count(ANCHOR)
    live = open(r"C:\Users\vlady\Desktop\WH3_mod\mod_source\script\battle\mod\zz_test_deadly_onslaught.lua",
                encoding="utf-8").read()
    others = live.count(":SetText(") - live.count(":SetText(FOURTH.badge_text(letter))")
    add = ADD.replace("_settext223", str(others))
    src = src.replace(ANCHOR, add).replace("20261129_lookalikes_harness220", "20261207_badgestyle_harness221")
    open(DST, "w", encoding="utf-8", newline="\n").write(src)
    print("wrote", DST, "other SetText sites:", others)


if __name__ == "__main__":
    main()
