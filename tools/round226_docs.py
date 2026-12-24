#!/usr/bin/env python3
"""Round 226: the battle's numbers into the round document, the tracker entry and CLAUDE.md. Run once.
usage: python tools/round226_docs.py <field text file> <next log offset>"""
import sys

ROOT = "C:/Users/vlady/Desktop/WH3_mod/"
field = open(sys.argv[1], encoding="utf-8").read().strip()
nxt = "{:,}".format(int(sys.argv[2]))


def rw(path, pairs):
    s = open(path, encoding="utf-8", newline="").read()
    crlf = "\r\n" in s
    s = s.replace("\r\n", "\n")
    for old, new in pairs:
        assert s.count(old) == 1, (path, s.count(old), old[:80])
        s = s.replace(old, new)
    open(path, "w", encoding="utf-8", newline="").write(s.replace("\n", "\r\n") if crlf else s)


rw(ROOT + "docs/WH3_round226_live_readiness.md", [("@@FIELD@@", field)])

t = ROOT + "docs/WH3_ability_tracker.md"
s = open(t, encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in s else "\n"
assert "### 10.103" not in s
entry = """
### 10.103 Round 226 (tuning) - readiness, armour and hit points read live (2026-12-24)

**Request:** user (2026-12-24): stats in real time instead of a table, readiness from the game instead of the timer.

**Change** (`docs/WH3_round226_live_readiness.md`): an ability is held while the game says it cannot be cast and released
the moment it says it can. A cast that was lost (the caster knocked over) is ordered again after 5 counted seconds. The
abilities that fire while another one recharges see the game's own recharge, the player's casts included. Blasts and
armour-piercing shots use the target's armour and hit points of the moment. The timers and tables stay as the fallback.
No trigger, roster or trigger-text change.

**Proof:** harness 224, every section, 8,858 checks / 0 failures, RED on the pre-round files, every build gate passed, the
cast trace matches apart from the 3 probe casts. Test pack md5 922bc8d0... In battle: see the round document. NO workbook.
"""
open(t, "w", encoding="utf-8", newline="").write(s.rstrip("\r\n") + nl + entry.replace("\n", nl))

rw(ROOT + "CLAUDE.md", [
    ("- Installed build: md5 `690cb28ff87f201c0138619e083d0c08`\n  (round 224, 2026-12-11: the tables of the 2026-12-08 game patch).",
     "- Installed build: md5 `922bc8d06b557e9012cb01eb0c8890f5`\n  (round 226, 2026-12-24: readiness, armour and hit points read live)."),
    ("releases/20261211_patch_harness222/build_and_install224.py 2>&1", "releases/20261224_livereads_harness224/build_and_install226.py 2>&1"),
    ("(harness222: 8,806 checks; it takes about 2 minutes)",
     "(harness224: 8,858 checks; `uv run --with lupa python tools/run_harness_split.py <harness> <scratch dir> 5` runs every section in parallel, 44 s)"),
    ("Bomb were ready about 83 s after a cast against a 120 s table value (2026-11-03). No API read.\n"
     "- No battle API read exists for a unit's cooldown/charges, or for line of sight.\n",
     "Bomb were ready about 83 s after a cast against a 120 s table value (2026-11-03). Probably the mod's slow clock (below).\n"
     "- LIVE READS (round 225, field-proven 2026-12-24): common.get_context_value(\"CcoBattleUnit\", unique_ui_id, \"<expression>\")\n"
     "  answers for own and enemy units, selected or not, about 9 microseconds a call: every stat\n"
     "  (UnitDetailsContext.StatContextFromKey(\"stat_armour\").Value, HealthValue, FatigueState, IsFiringMissiles, IsWavering,\n"
     "  IsForceRampage, ActiveEffectList ...) and every ability (RemainingUses, RechargeTimeRemainingSecs, CanCurrentlyPerform,\n"
     "  IsActive, WindUpTimeRemainingSecs; -1 uses = no limit). JoinString(...) returns a whole list in one call. The\n"
     "  documentation ships with the game: tools\\cco_doc.py. ValueBase equals Value (it is NOT the unbuffed stat). Memreader\n"
     "  Plus is not needed. The older lines in this file that say 'no battle read' for cooldowns, charges, rampage or reload\n"
     "  are superseded. Line of sight: still no read. CanCurrentlyPerform stays TRUE during the wind-up and for up to 1 s\n"
     "  before the recharge starts, and can_perform_special_ability stays TRUE through all of it.\n"
     "- THE MOD'S CLOCK RUNS SLOW (round 225, measured): one poll is counted as 0.25 s but is 0.4 s of battle time, at normal\n"
     "  and fast speed. Every duration counted in polls lasts 1.6 times its number, speeds from positions read 1.6 times too\n"
     "  high (closing rule, Loons). NOT retuned: a ruling is needed.\n"
     "- type() of a battle unit is the main_units key: 143 units have a different land_units key and miss every table keyed on\n"
     "  land_units (Steam Tank, Royal Altdorf Gryphites).\n"),
    ("- WORKSHOP CARRIES ROUND 224 (user 2026-12-11:",
     "- ROUNDS 225-226 (2026-12-24, TUNING, TEST PACK INSTALLED: md5 922bc8d0...; NO workbook; tracker 10.102-10.103;\n"
     "  `docs\\WH3_round225_live_reads.md`, `docs\\WH3_round226_live_readiness.md`). USER: stats 'in real time ... instead of\n"
     "  reading from a table', readiness 'instead of what we are doing right now with the timer', the test battles run by\n"
     "  Claude alone. BUILT: FOURTH.live_abilities / live_lock (first line of FOURTH.locked_now), live_note at every accepted\n"
     "  order, live_recharging in recharging_count, FOURTH.def_of (live armour and hit points, the table as fallback).\n"
     "  FIELD-CONFIRMED in a 40 v 40: no refused order (14 of 34 before). The test pack is UNTICKED again in the launcher.\n"
     "  WAITING FOR RULINGS: the 1.6 clock, IsFiringMissiles for the firing flag, spells counted as recharging, the Workshop\n"
     "  update. Read a battle with tools\\analyze_livelock.py <log> --from <offset>. Claude can start the game and fight:\n"
     "  launcher through steam://rungameid/1142710, tools\\game_click.ps1 (via the screen corner), game_rel.ps1 (no camera\n"
     "  pan), game_shot.ps1. Next battle from byte " + nxt + " (re-measure).\n"
     "- WORKSHOP CARRIES ROUND 224 (user 2026-12-11:"),
])
print("documents updated")
