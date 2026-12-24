#!/usr/bin/env python3
"""Round 226: the game's live answer replaces the counted recharge timer (readiness, the recharge reducers) and the
generated armour / hit point tables (blast and shot targets). Both copies; the reading copy gets no log line.
Always patches from the pre-round backups in docs/backups/round226."""
import os
import shutil

ROOT = r"C:\Users\vlady\Desktop\WH3_mod"
LIVE = ROOT + r"\mod_source\script\battle\mod\zz_test_deadly_onslaught.lua"
ANN = ROOT + r"\docs\WH3_auto_ability_annotated.lua"
BAK = ROOT + r"\docs\backups\round226"
BLOCK = open(ROOT + r"\tools\round226_live.lua", encoding="utf-8", newline="").read().replace("\r\n", "\n")
BAR = "-- " + "=" * 76 + "\n"
ANCHOR = BAR + "-- ROUND 220 - NO EVALUATOR CALL WHILE THE CAST CANNOT GO OUT"

LOG1 = '''			log("LIVE: the game says " .. tostring(key) .. " on unit " .. tostring(ui_id)
				.. " cannot be cast, with no recharge, no effect and uses left: the old checks decide")
'''
LOG2 = '''		if tick_count < cu[mk] then
			log("LIVE: " .. tostring(mk) .. " on unit " .. tostring(ui_id) .. " is ready, the counted timer would hold it "
				.. string.format("%.1f", (cu[mk] - tick_count) * POLL_MS / 1000) .. "s longer")
		end
'''

BOTH = [
    ("function FOURTH.locked_now(ui_id, ability)\n\tlocal mk = ability.marker\n",
     "function FOURTH.locked_now(ui_id, ability)\n\tlocal mk = ability.marker\n"
     "\tif FOURTH.live_lock(ui_id, ability) == true then return true end   -- ROUND 226: the game's own answer first\n"),
    ("\tlocal t = FOURTH.recharge_until[id]\n\tif t == nil then return 0 end\n\tlocal skip = {}\n"
     "\tfor _, k in ipairs(FOURTH.rc_self_keys or {}) do skip[k] = true end\n",
     "\tlocal skip = {}\n\tfor _, k in ipairs(FOURTH.rc_self_keys or {}) do skip[k] = true end\n"
     "\tlocal live = FOURTH.live_recharging(id, skip)   -- ROUND 226: the game's own recharge, the player's casts included\n"
     "\tif live ~= nil then return live end\n"
     "\tlocal t = FOURTH.recharge_until[id]\n\tif t == nil then return 0 end\n"),
    ("\t\t\t\t\tFOURTH.note_own_order(ready_key)   -- ROUND 209: the game will report this order back\n",
     "\t\t\t\t\tFOURTH.note_own_order(ready_key)   -- ROUND 209: the game will report this order back\n"
     "\t\t\t\t\tFOURTH.live_note(ui_id, ability)   -- ROUND 226: until the game shows that it took\n"),
    ("\tlocal def = e.t and FOURTH.UNIT_DEF[e.t]\n\tif def == nil or dmg == nil then return 1 end\n",
     "\tlocal def = FOURTH.def_of(e, FOURTH.UNIT_DEF)   -- ROUND 226: live\n\tif def == nil or dmg == nil then return 1 end\n"),
    ("\tlocal def = e.t and (FOURTH.UNIT_DEF[e.t] or FOURTH.LARGE_DEF[e.t])   -- ROUND 151: large targets too\n",
     "\tlocal def = FOURTH.def_of(e, FOURTH.UNIT_DEF) or FOURTH.def_of(e, FOURTH.LARGE_DEF)   -- ROUND 151: large targets too; ROUND 226: live\n"),
    ("\tlocal def = e.t and FOURTH.LARGE_DEF[e.t]\n",
     "\tlocal def = FOURTH.def_of(e, FOURTH.LARGE_DEF)   -- ROUND 226: live\n"),
    ("\tlocal cur = def[2] * men0 * (e.hp_frac or (e.men / men0))\n",
     "\tlocal cur = def[3] or (def[2] * men0 * (e.hp_frac or (e.men / men0)))   -- ROUND 226: the live hit points\n"),
    ("\t\t\tlocal def = e.t and FOURTH.UNIT_DEF[e.t]\n",
     "\t\t\tlocal def = FOURTH.def_of(e, FOURTH.UNIT_DEF)   -- ROUND 226: live\n"),
    ('\t\t\tif kind == "armour" and not (e.t ~= nil and FOURTH.UNIT_DEF[e.t] ~= nil) then return false end\n',
     '\t\t\tif kind == "armour" and not FOURTH.def_of(e, FOURTH.UNIT_DEF) then return false end   -- ROUND 226: live\n'),
]
LIVE_ONLY = [
    ("\tlocal def = tgt.t and FOURTH.UNIT_DEF[tgt.t]\n", "\tlocal def = FOURTH.def_of(tgt, FOURTH.UNIT_DEF)   -- ROUND 226: live\n"),
    ('def and tostring(def[1]) or "?",\n', 'def and string.format("%.0f", def[1]) or "?",\n'),
]


def patch(path, bak, live):
    if not os.path.exists(bak):
        s = open(path, encoding="utf-8", newline="").read()
        assert "ROUND 226" not in s
        shutil.copy2(path, bak)
    s = open(bak, encoding="utf-8", newline="").read()
    block = BLOCK
    if not live:
        assert block.count(LOG1) == 1 and block.count(LOG2) == 1
        block = block.replace(LOG1, "\t\t\t-- (the live script writes one log line here)\n").replace(LOG2, "")
        assert "log(" not in block
    for old, new in BOTH + (LIVE_ONLY if live else []):
        assert s.count(old) == 1, (path, s.count(old), old)
        s = s.replace(old, new)
    assert s.count(ANCHOR) == 1, s.count(ANCHOR)
    s = s.replace(ANCHOR, block + ANCHOR)
    assert "\u2014" not in block and "string.find" not in block
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("patched", path, len(s), "characters")


if __name__ == "__main__":
    os.makedirs(BAK, exist_ok=True)
    patch(LIVE, BAK + r"\pre226_live.lua", True)
    patch(ANN, BAK + r"\pre226_ann.lua", False)
