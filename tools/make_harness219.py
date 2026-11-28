#!/usr/bin/env python3
"""Build harness219.lua from harness218.lua for round 221 (sign-off: The Liber Mortis on ally_ground_melee_best).
Older harnesses are never edited. Edits: the banner, run_h219 and its call, the pins in PINS / TRIG.
With DEV=<path> it writes a development copy that runs ONLY run_h219 (never used as proof)."""
import os
import re

SRC = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261128_placed_harness218\harness218.lua"
DST = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261128_liber_harness219\harness219.lua"
SECTION = open(r"C:\Users\vlady\Desktop\WH3_mod\tools\h219_section.lua", encoding="utf-8").read()
BANNER = """-- ============================================================================
-- HARNESS 219 - ROUND 221 (sign-off): The Liber Mortis leaves melee_unwavering for NEW ally_ground_melee_best (the
--   ground under our unit in melee with the most value of our units in melee around it, two units or more).
--   Edited vs harness218: this banner, run_h219 and its call, the rebased pins.
--   RED control: H219_LIVE / H219_ANN on docs/backups/round221/pre221_*.lua.
-- ============================================================================
"""
# family pins written as cp...(s, 'trigger = "<family>"') == N: The Liber Mortis left melee_unwavering (278 -> 277)
TRIG = [("melee_unwavering", "278", "277")]
# the pins rebased in this round: (old text, new text, how many times it occurs)
PINS = [
    # the roster summaries of harness 120 / 121 (EXP.mu = the melee_unwavering entry count)
    ("EXP = { entries = 982, keys = 1035, mu = 278, ush = 11, present = false }",
     "EXP = { entries = 982, keys = 1035, mu = 277, ush = 11, present = false }   -- HARNESS 219: The Liber Mortis left", 1),
    ("EXP = { entries = 982, keys = 1035, mu = 278, es = 22, gate = true, boss = false }",
     "EXP = { entries = 982, keys = 1035, mu = 277, es = 22, gate = true, boss = false }   -- HARNESS 219", 1),
    # harness 92 0h (the melee_unwavering entry count, written mu == 278)
    ("      mu == 278)   -- HARNESS 169: Foolhardiness moved out",
     "      mu == 277)   -- HARNESS 169: Foolhardiness moved out; HARNESS 219: The Liber Mortis moved out", 1),
    # ally_range_real fields 80 -> 81: The Liber Mortis now carries its real 150 m cast range
    ('cp98(s, "\\t\\tally_range_real = ") == 80)', 'cp98(s, "\\t\\tally_range_real = ") == 81)', 1),
    ('and cp99(s, "\\t\\tally_range_real = ") == 80)', 'and cp99(s, "\\t\\tally_range_real = ") == 81)', 1),
    ('cp104(s, "\\t\\tally_range_real = ") == 80)', 'cp104(s, "\\t\\tally_range_real = ") == 81)', 1),
    # harness 93 D2 / D3 (the allowed wording per trigger): the new family's line
    ('    heal_ground_best = "When armed, fires on the ground under the hurt unit (75% or less) with the most hurt units around it",\n',
     '    heal_ground_best = "When armed, fires on the ground under the hurt unit (75% or less) with the most hurt units around it",\n'
     '    ally_ground_melee_best = "When armed, fires on the ground under the unit in melee with the most value of our units in melee around it (two units or more)",   -- HARNESS 219\n',
     1),
]


def main():
    src = open(SRC, encoding="utf-8").read()
    for fam, old, new in TRIG:
        pat = r"""(\w*\(s\w*, 'trigger = "%s"'\) == )%s(?!\d)""" % (fam, old)
        got = len(re.findall(pat, src))
        assert got >= 1, fam
        src = re.sub(pat, r"\g<1>" + new, src)
        print(fam, old, "->", new, ":", got)
    anchor = "\n-- THE RUNNER. The air-drop sections always run;"
    assert src.count(anchor) == 1
    src = src.replace(anchor, "\n" + SECTION + anchor)
    assert src.count("\nrun_h218()\n") == 1
    src = src.replace("\nrun_h218()\n", "\nrun_h218()\nrun_h219()\n")
    for old, new, n in PINS:
        assert src.count(old) == n, (old, src.count(old))
        src = src.replace(old, new)
    src = BANNER + src
    assert "\u2014" not in BANNER + SECTION
    dst = DST
    dev = os.environ.get("DEV")
    if dev:
        head, tail = src.split(anchor)
        tail = re.sub(r"\nrun_h(?!219)\d+\(\)", "", tail)
        src = head + anchor + tail
        dst = dev
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "w", encoding="utf-8", newline="\n").write(src)
    print("wrote", dst, len(src), "bytes")


if __name__ == "__main__":
    main()
