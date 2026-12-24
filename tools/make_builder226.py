#!/usr/bin/env python3
"""Build the round-226 build script from the round-225 one (live readiness, armour and hit points)."""

SRC = "C:/Users/vlady/Desktop/WH3_mod/mod_source/releases/20261224_ctxprobe_harness223/build_and_install225.py"
DST = "C:/Users/vlady/Desktop/WH3_mod/mod_source/releases/20261224_livereads_harness224/build_and_install226.py"
ANCHOR = 'print("ROUND 225 GATE OK: the context probe reads only and runs in the test build only")\n'
ADD = ANCHOR + '''# ROUND 226: the live reads only read, fall back to the timers and the tables, and every table use goes through def_of
_i226 = script_txt.index("-- ROUND 226 - THE GAME'S OWN ANSWER")
_p226 = script_txt[_i226:script_txt.index("-- ROUND 220 - NO EVALUATOR CALL", _i226)]
for _b226 in (":perform_special", "DevSet", "DevKill", "DevReset", "call_context_command", "PerformAbility"):
    assert _b226 not in _p226, "BUILD REFUSED (round 226): the live reads may only read: " + _b226
assert _p226.count("common.get_context_value(") == 1 and "pcall(function() return common.get_context_value(" in _p226, (
    "BUILD REFUSED (round 226): one pcall'd read")
assert script_txt.count("if FOURTH.live_lock(ui_id, ability) == true then return true end") == 1, "BUILD REFUSED (round 226)"
assert script_txt.count("FOURTH.live_note(ui_id, ability)   -- ROUND 226") == 1, "BUILD REFUSED (round 226): the note at a cast"
assert script_txt.count("FOURTH.live_recharging(id, skip)") == 1, "BUILD REFUSED (round 226): recharging_count"
for _t226 in ("UNIT_DEF[e.t]", "LARGE_DEF[e.t]", "UNIT_DEF[tgt.t]"):
    assert "FOURTH." + _t226 not in script_txt, "BUILD REFUSED (round 226): a table read beside the live one: " + _t226
print("ROUND 226 GATE OK: readiness, armour and hit points are read live, with the timers and tables as fallback")
'''


def main():
    src = open(SRC, encoding="utf-8").read()
    assert src.count(ANCHOR) == 1, src.count(ANCHOR)
    src = src.replace(ANCHOR, ADD).replace("20261224_ctxprobe_harness223", "20261224_livereads_harness224")
    open(DST, "w", encoding="utf-8", newline="\n").write(src)
    print("wrote", DST)


if __name__ == "__main__":
    main()
