#!/usr/bin/env python3
"""Round 227: the arm-everything button no longer waits for a wheel. Until now it was built only after an ability badge
had learned the panel it sits on (hud_battle), which needs ONE unit's wheel on screen. Both copies, the same text.
Always patches from the pre-round backups in docs/backups/round227."""
import os
import shutil

ROOT = r"C:\Users\vlady\Desktop\WH3_mod"
LIVE = ROOT + r"\mod_source\script\battle\mod\zz_test_deadly_onslaught.lua"
ANN = ROOT + r"\docs\WH3_auto_ability_annotated.lua"
BAK = ROOT + r"\docs\backups\round227"

EDITS = [
    ("function FOURTH.all_badge_tick()\n\tlocal st = FOURTH.all_state\n",
     "-- ROUND 227 (user 2026-12-24): the panel every badge sits on, asked for by name. badge_parent used to be learned only\n"
     "-- from an ability button, so a selection without a wheel (the whole army) had no ALL button until ONE unit with an\n"
     "-- ability of ours had been selected.\n"
     "function FOURTH.hud_panel()\n"
     "\tlocal ok, hud = pcall(function()\n"
     "\t\tlocal raw = core:get_ui_root():Find(\"hud_battle\", false)\n"
     "\t\tif not raw then return nil end\n"
     "\t\treturn UIComponent(raw)\n"
     "\tend)\n"
     "\tif ok then return hud end\n"
     "\treturn nil\n"
     "end\n\n"
     "function FOURTH.all_badge_tick()\n\tlocal st = FOURTH.all_state\n"),
    ("\tif st.badge == nil then\n"
     "\t\tif not any or badge_parent == nil or st.attempts >= MAX_BADGE_ATTEMPTS then return end\n",
     "\tif st.badge == nil then\n"
     "\t\tlocal own = any and badge_parent == nil and st.own_fails < MAX_BADGE_ATTEMPTS   -- ROUND 227\n"
     "\t\tif own then badge_parent = FOURTH.hud_panel() end\n"
     "\t\tif not any or badge_parent == nil or st.attempts >= MAX_BADGE_ATTEMPTS then return end\n"),
    ("\t\t\tdiscard_badge(st)\n"
     "\t\t\tFOURTH.all_said(\"ALL badge: create attempt raised: \" .. tostring(err))\n",
     "\t\t\tdiscard_badge(st)\n"
     "\t\t\tif own then   -- ROUND 227: forget the panel; an ability badge may still teach it, with its own tries\n"
     "\t\t\t\tbadge_parent, st.own_fails, st.attempts = nil, st.own_fails + 1, st.attempts - 1\n"
     "\t\t\tend\n"
     "\t\t\tFOURTH.all_said(\"ALL badge: create attempt raised: \" .. tostring(err))\n"),
    ("FOURTH.all_state = { badge = nil, attempts = 0, shown = false }\n",
     "FOURTH.all_state = { badge = nil, attempts = 0, own_fails = 0, shown = false }\n"),
]


def patch(path, bak):
    if not os.path.exists(bak):
        assert "ROUND 227" not in open(path, encoding="utf-8", newline="").read()
        shutil.copy2(path, bak)
    s = open(bak, encoding="utf-8", newline="").read()
    for old, new in EDITS:
        assert s.count(old) == 1, (path, s.count(old), old)
        assert "\u2014" not in new and "string.find" not in new
        s = s.replace(old, new)
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("patched", path, len(s), "characters")


if __name__ == "__main__":
    os.makedirs(BAK, exist_ok=True)
    patch(LIVE, BAK + r"\pre227_live.lua")
    patch(ANN, BAK + r"\pre227_ann.lua")
