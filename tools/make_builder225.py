#!/usr/bin/env python3
"""Build the round-225 build script from the round-224 one (the read-only context probe, test build only)."""

SRC = "C:/Users/vlady/Desktop/WH3_mod/mod_source/releases/20261211_patch_harness222/build_and_install224.py"
DST = "C:/Users/vlady/Desktop/WH3_mod/mod_source/releases/20261224_ctxprobe_harness223/build_and_install225.py"
ANCHOR = ('print("ROUND 224 GATE OK: the 2026-12-08 patch: two charge-hold rows at the game\'s recharge, the Moulder set 30, "\n'
          '      "the generated tables match the new game data")\n')
ADD = ANCHOR + '''# ROUND 225: the context probe only reads, runs only in the test build, and is called once, from the map probe
_i225 = script_txt.index("-- ROUND 225 - THE CONTEXT PROBE")
_p225 = script_txt[_i225:script_txt.index("-- ROUND 145 - THE BATTLEFIELD MAP PROBE", _i225)]
for _b225 in (":perform_special", "DevSet", "DevKill", "DevReset", "call_context_command", "PerformAbility"):
    assert _b225 not in _p225, "BUILD REFUSED (round 225): the probe may only read: " + _b225
assert script_txt.count("pcall(FOURTH.ctx_probe, tick)") == 1, "BUILD REFUSED (round 225): the probe's call"
assert _p225.count("if zz_badge_set == nil or ZZ_AUTO_TEST_NO_PERF == true then return end") == 1, "BUILD REFUSED (round 225)"
print("ROUND 225 GATE OK: the context probe reads only and runs in the test build only")
'''


def main():
    src = open(SRC, encoding="utf-8").read()
    assert src.count(ANCHOR) == 1, src.count(ANCHOR)
    src = src.replace(ANCHOR, ADD).replace("20261211_patch_harness222", "20261224_ctxprobe_harness223")
    open(DST, "w", encoding="utf-8", newline="\n").write(src)
    print("wrote", DST)


if __name__ == "__main__":
    main()
