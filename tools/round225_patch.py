#!/usr/bin/env python3
"""Round 225: the read-only context probe (tools/round225_probe.lua) goes into the LIVE copy only, called from the map
probe, which the release build removes. The reading copy stays log-free. Backs up the pre-round files."""
import os
import shutil

ROOT = r"C:\Users\vlady\Desktop\WH3_mod"
SRC = ROOT + r"\mod_source\script\battle\mod\zz_test_deadly_onslaught.lua"
BAK = ROOT + r"\docs\backups\round225"
PROBE = open(ROOT + r"\tools\round225_probe.lua", encoding="utf-8", newline="").read().replace("\r\n", "\n")
HEAD = "function FOURTH.map_tick(tick)\n\tpcall(FOURTH.raw_probe, tick)   -- ROUND 211: read-only\n"
MAP = "-- ============================================================================\n-- ROUND 145 - THE BATTLEFIELD MAP PROBE"
CALL = "\tpcall(FOURTH.ctx_probe, tick)   -- ROUND 225: read-only\n"
START, END = "-- ============================================================================\n-- ROUND 225 - ", HEAD


def main():
    s = open(SRC, encoding="utf-8", newline="").read()
    assert s.count(HEAD) == 1
    os.makedirs(BAK, exist_ok=True)
    pre = BAK + r"\pre225_live.lua"
    if not os.path.exists(pre):
        assert START not in s
        shutil.copy2(SRC, pre)
    s = open(pre, encoding="utf-8", newline="").read()       # always patched from the pre-round file
    assert s.count(MAP) == 1 and s.count(HEAD) == 1
    # its own block in front of the map probe: the older gates on the map probe stay as strict as they were
    s = s.replace(MAP, PROBE + MAP).replace(HEAD, HEAD + CALL)
    assert s.count(CALL) == 1 and s.count("function FOURTH.ctx_probe(tick)") == 1
    assert "\u2014" not in PROBE and "string.find" not in PROBE
    for bad in (":perform_special", "DevSet", "DevKill", "DevReset", "call_context_command", "PerformAbility"):
        assert bad not in PROBE, bad
    open(SRC, "w", encoding="utf-8", newline="").write(s)
    print("patched", SRC, len(s), "characters")


if __name__ == "__main__":
    main()
