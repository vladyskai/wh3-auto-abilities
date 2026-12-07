#!/usr/bin/env python3
"""Round 223 (2026-12-07, tuning, UI only: no cast decision changes, the roster is unchanged).

WORKSHOP FEEDBACK (2026-12): "replace the symbols with red x and green tick, more eye-catching and easier to
understand". USER: "Let's try it as an option in the MCT", "Let's see if it is possible".

1. FOURTH.badge_text(letter): what the badge shows for A / M. Letters by default. In the symbol style it is the
   game's own text picture tag around the game's own icons (ui/skins/default/icon_check_green_22px.png and
   icon_cross_red_22px.png, 22 x 22, in ui2.pack): no new file in our pack.
2. The style is read at load from smart_ability_autocast_style.txt next to the game (first line "symbols"). The
   optional MCT page writes that file. The global hook smart_ability_autocast_set_style(true / false) switches it in
   a running battle and repaints every badge.
3. write_badge_letter (the one letter write) shows FOURTH.badge_text(letter). state.last_letter keeps A / M.
4. TEST BUILD ONLY: the console command zz_badge_style(a_text, m_text). No argument flips letters / symbols, with
   arguments it shows those texts (to try another icon or a colour tag in one battle).
UNPROVEN IN GAME: that SetText draws a [[img:...]] tag on our badge. The game uses the tag with a file path in its
own texts, which is the evidence.
Backups: docs/backups/round223/pre223_{live,ann}.lua."""
import os
import shutil
import sys

LIVE = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\script\battle\mod\zz_test_deadly_onslaught.lua"
ANN = r"C:\Users\vlady\Desktop\WH3_mod\docs\WH3_auto_ability_annotated.lua"
BK = r"C:\Users\vlady\Desktop\WH3_mod\docs\backups\round223"

BLOCK = (
    "-- ============================================================================\n"
    "-- ROUND 223 - THE BADGE STYLE (Workshop feedback: a green tick and a red cross are easier to read than A and M.\n"
    "-- User 2026-12-07: \"Let's try it as an option in the MCT\"). Letters stay the default. In the symbol style the\n"
    "-- badge shows the game's own green tick for A (automatic) and the game's own red cross for M (manual), drawn\n"
    "-- with the game's text picture tag. The style is one line in a small file next to the game, written by the\n"
    "-- optional MCT page and read once when the battle loads. Nothing else changes: the click, the place, the\n"
    "-- remembered states and state.last_letter (always A or M) are the same in both styles.\n"
    "-- ============================================================================\n"
    "FOURTH.STYLE_FILE = \"smart_ability_autocast_style.txt\"\n"
    "FOURTH.BADGE_SYMBOL = {\n"
    "\tA = \"[[img:ui/skins/default/icon_check_green_22px.png]][[/img]]\",\n"
    "\tM = \"[[img:ui/skins/default/icon_cross_red_22px.png]][[/img]]\",\n"
    "}\n"
    "FOURTH.badge_symbols = false\n"
    "FOURTH.badge_seen = setmetatable({}, { __mode = \"k\" })   -- every badge state that was ever written\n"
    "\n"
    "-- what a badge shows for the letter A or M\n"
    "function FOURTH.badge_text(letter)\n"
    "\treturn FOURTH.badge_symbols and FOURTH.BADGE_SYMBOL[letter] or letter\n"
    "end\n"
    "\n"
    "-- forget what every badge shows, so the next UI tick writes each one again in the current style\n"
    "function FOURTH.style_repaint()\n"
    "\tfor state in pairs(FOURTH.badge_seen) do state.last_letter = nil end\n"
    "end\n"
    "\n"
    "function FOURTH.load_style()\n"
    "\tFOURTH.badge_symbols = false\n"
    "\tif not FOURTH.remember_on() then return end\n"
    "\tlocal ok, fh = pcall(io.open, FOURTH.STYLE_FILE, \"r\")\n"
    "\tif not ok or fh == nil then return end\n"
    "\tlocal line = nil\n"
    "\tpcall(function() line = fh:read(\"*l\") end)\n"
    "\tpcall(function() fh:close() end)\n"
    "\tFOURTH.badge_symbols = (line == \"symbols\")\n"
    "end\n"
    "\n"
    "FOURTH.load_style()\n"
    "\n"
    "-- the optional MCT page's switch, in a running battle\n"
    "function smart_ability_autocast_set_style(symbols)\n"
    "\tFOURTH.badge_symbols = (symbols == true)\n"
    "\tFOURTH.style_repaint()\n"
    "end\n"
    "\n")

CONSOLE = (
    "\n"
    "-- ROUND 223: a console command of the TEST build. zz_badge_style() flips letters / symbols. With arguments it\n"
    "-- shows those texts for A and M, e.g. zz_badge_style(\"[[img:icon_arrow_up]][[/img]]\", \"x\").\n"
    "function zz_badge_style(a_text, m_text)\n"
    "\tif a_text == nil then\n"
    "\t\tFOURTH.badge_symbols = not FOURTH.badge_symbols\n"
    "\telse\n"
    "\t\tFOURTH.BADGE_SYMBOL = { A = tostring(a_text), M = tostring(m_text or a_text) }\n"
    "\t\tFOURTH.badge_symbols = true\n"
    "\tend\n"
    "\tFOURTH.style_repaint()\n"
    "\treturn \"badge style: \" .. (FOURTH.badge_symbols and \"symbols\" or \"letters\")\n"
    "end\n")

HOOK = "-- the optional MCT page's reset, in battle: forget the remembered table and keep the file empty\n"
WHERE = "function zz_all_where()\n\treturn zz_all_set(FOURTH.ALL_OX, FOURTH.ALL_OY)\nend\n"
WRITE = "\tlocal ok_text = pcall(function() state.badge:SetText(letter) end)\n\tif ok_text then state.last_letter = letter end\n"
WRITE_NEW = ("\tFOURTH.badge_seen[state] = true   -- ROUND 223: the badge style\n"
             "\tlocal ok_text = pcall(function() state.badge:SetText(FOURTH.badge_text(letter)) end)\n"
             "\tif ok_text then state.last_letter = letter end\n")
EDITS = [("the style block", HOOK, BLOCK + HOOK), ("the console command", WHERE, WHERE + CONSOLE),
         ("the letter write", WRITE, WRITE_NEW)]


def patch(path):
    s = open(path, encoding="utf-8", newline="").read()
    assert "ROUND 223" not in s, "already patched: " + path
    for what, a, b in EDITS:
        assert s.count(a) == 1, (what, s.count(a), path)
        s = s.replace(a, b)
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("patched", path)


def main():
    os.makedirs(BK, exist_ok=True)
    for src, name in ((LIVE, "pre223_live.lua"), (ANN, "pre223_ann.lua")):
        dst = os.path.join(BK, name)
        if not os.path.exists(dst):
            shutil.copy2(src, dst)
        elif "--again" in sys.argv:
            shutil.copy2(dst, src)
    patch(LIVE)
    patch(ANN)


if __name__ == "__main__":
    main()
