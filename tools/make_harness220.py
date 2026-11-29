#!/usr/bin/env python3
"""Build harness220.lua from harness219.lua for round 222 (sign-off: the look-alikes of The Liber Mortis).
Older harnesses are never edited. Edits: the banner, run_h220 and its call, the pins in PINS / TRIG.
With DEV=<path> it writes a development copy that runs ONLY run_h220 (never used as proof)."""
import os
import re

SRC = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261128_liber_harness219\harness219.lua"
DST = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261129_lookalikes_harness220\harness220.lua"
SECTION = open(r"C:\Users\vlady\Desktop\WH3_mod\tools\h220_section.lua", encoding="utf-8").read()
BANNER = """-- ============================================================================
-- HARNESS 220 - ROUND 222 (sign-off): the look-alikes of The Liber Mortis. Five placeable areas on
--   ally_ground_melee_best, two ally arms (Staff of Damnation, Mantra of Righteousness), Change or Die! on
--   melee_or_wavering_aura.
--   Edited vs harness219: this banner, run_h220 and its call, the rebased pins.
--   RED control: H220_LIVE / H220_ANN on docs/backups/round222/pre222_*.lua.
-- ============================================================================
"""
# family pins written as cp...(s, 'trigger = "<family>"') == N
TRIG = [("melee_unwavering", "277", "271"),          # six entries left the family
        ("ally_ground_melee_best", "1", "6"),        # five joined The Liber Mortis
        ("melee_or_wavering_aura", "3", "4")]        # Change or Die!
# the pins rebased in this round: (old text, new text, how many times it occurs)
PINS = [
    ("EXP = { entries = 982, keys = 1035, mu = 277, ush = 11, present = false }   -- HARNESS 219: The Liber Mortis left",
     "EXP = { entries = 982, keys = 1035, mu = 271, ush = 11, present = false }   -- HARNESS 220: six look-alikes left", 1),
    ("EXP = { entries = 982, keys = 1035, mu = 277, es = 22, gate = true, boss = false }   -- HARNESS 219",
     "EXP = { entries = 982, keys = 1035, mu = 271, es = 22, gate = true, boss = false }   -- HARNESS 220", 1),
    ("      mu == 277)   -- HARNESS 169: Foolhardiness moved out; HARNESS 219: The Liber Mortis moved out",
     "      mu == 271)   -- HARNESS 169: Foolhardiness moved out; HARNESS 219 / 220: The Liber Mortis and six look-alikes moved out", 1),
    # ally_range_real fields 81 -> 88: the five placeable areas and the two ally arms carry their real cast range
    ('cp98(s, "\\t\\tally_range_real = ") == 81)', 'cp98(s, "\\t\\tally_range_real = ") == 88)', 1),
    ('and cp99(s, "\\t\\tally_range_real = ") == 81)', 'and cp99(s, "\\t\\tally_range_real = ") == 88)', 1),
    ('cp104(s, "\\t\\tally_range_real = ") == 81)', 'cp104(s, "\\t\\tally_range_real = ") == 88)', 1),
    # harness 198 0zz46: the ally-arm entries 7 -> 9 (Staff of Damnation, Mantra of Righteousness)
    ("cap == 1 and wrap == 1 and arms == 7 and only == 2 and inf == 1 and nxt >= 8)   -- HARNESS 199: 8 -> 7",
     "cap == 1 and wrap == 1 and arms == 9 and only == 2 and inf == 1 and nxt >= 8)   -- HARNESS 199: 8 -> 7; HARNESS 220: 9", 1),
]
PINS += [tuple(p) for p in __import__("json").load(open(
    r"C:\Users\vlady\Desktop\WH3_mod\tools\h220_more_pins.json", encoding="utf-8"))]


def main():
    src = open(SRC, encoding="utf-8").read()
    for fam, old, new in TRIG:
        pat = r"""(\w*\(s\w*, 'trigger = "%s"'\) == )%s(?!\d)""" % (fam, old)
        got = len(re.findall(pat, src))
        src = re.sub(pat, r"\g<1>" + new, src)
        print(fam, old, "->", new, ":", got)
    anchor = "\n-- THE RUNNER. The air-drop sections always run;"
    assert src.count(anchor) == 1
    src = src.replace(anchor, "\n" + SECTION + anchor)
    assert src.count("\nrun_h219()\n") == 1
    src = src.replace("\nrun_h219()\n", "\nrun_h219()\nrun_h220()\n")
    for old, new, n in PINS:
        assert src.count(old) == n, (old, src.count(old))
        src = src.replace(old, new)
    src = BANNER + src
    assert "\u2014" not in BANNER + SECTION
    dst = DST
    dev = os.environ.get("DEV")
    if dev:
        head, tail = src.split(anchor)
        tail = re.sub(r"\nrun_h(?!220)\d+\(\)", "", tail)
        src = head + anchor + tail
        dst = dev
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "w", encoding="utf-8", newline="\n").write(src)
    print("wrote", dst, len(src), "bytes")


if __name__ == "__main__":
    main()
