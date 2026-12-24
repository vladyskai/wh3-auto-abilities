#!/usr/bin/env python3
"""Round 228: the arm-everything button leaves the screen when the selection is cleared before the game has sent any
selection event. all_targets fell back on the last selected unit without looking at its card. Both copies, the same text.
Always patches from the pre-round backups in docs/backups/round228."""
import os
import shutil

ROOT = r"C:\Users\vlady\Desktop\WH3_mod"
LIVE = ROOT + r"\mod_source\script\battle\mod\zz_test_deadly_onslaught.lua"
ANN = ROOT + r"\docs\WH3_auto_ability_annotated.lua"
BAK = ROOT + r"\docs\backups\round228"

EDITS = [
    ("\tif next(found) ~= nil then\n",
     "\tif next(found) ~= nil then\n\t\tFOURTH.card_states = states   -- ROUND 228: read by FOURTH.all_targets\n"),
    ("\tif #targets == 0 and not selection_callback_alive and selected_unit_id ~= nil then\n\t\ttargets[1] = selected_unit_id\n\tend\n",
     "\tif #targets == 0 and not selection_callback_alive and selected_unit_id ~= nil then\n\t\ttargets[1] = selected_unit_id\n"
     "\t\t-- ROUND 228 (field 2026-12-24): the tracker keeps the last unit when nothing is selected; its own card knows better\n"
     "\t\tlocal st = FOURTH.card_states ~= nil and FOURTH.card_states[tostring(selected_unit_id)] or nil\n"
     "\t\tif st ~= nil and FOURTH.CARD_UNSELECTED_STATES[st] == true then targets[1] = nil end\n\tend\n"),
]


def main():
    os.makedirs(BAK, exist_ok=True)
    for path, name in ((LIVE, "pre228_live.lua"), (ANN, "pre228_ann.lua")):
        bak = os.path.join(BAK, name)
        if not os.path.exists(bak):
            shutil.copy2(path, bak)
        src = open(bak, encoding="utf-8", newline="").read()
        assert "\r\n" not in src
        for old, new in EDITS:
            assert src.count(old) == 1, (name, src.count(old), old[:70])
            src = src.replace(old, new)
        open(path, "w", encoding="utf-8", newline="").write(src)
        print("patched", path)


if __name__ == "__main__":
    main()
