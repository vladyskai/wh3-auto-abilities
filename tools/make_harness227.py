#!/usr/bin/env python3
"""Build harness227.lua from harness226.lua for round 229 (no doubled support cast).
Older harnesses are never edited. Edits: the banner, run_h227 and its call, the pins in PINS.
With DEV=<path> it writes a development copy that runs ONLY run_h227 (never used as proof)."""
import os
import re

SRC = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261224_allbutton2_harness226\harness226.lua"
DST = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261230_nodouble_harness227\harness227.lua"
SECTION = open(r"C:\Users\vlady\Desktop\WH3_mod\tools\h227_section.lua", encoding="utf-8").read()
BANNER = """-- ============================================================================
-- HARNESS 227 - ROUND 229 (no doubled support cast).
--   Edited vs harness226: this banner, run_h227 and its call, and the pins listed in tools/make_harness227.py.
--   RED control: H227_LIVE / H227_ANN on docs/backups/round229/pre229_*.lua.
-- ============================================================================
"""
PINS = [
    # harness 173 IM1: the mock knows no recharge, so the one caster repeats, and since round 229 the repeat goes to the
    # OTHER shooter (the 900 was just given it). The world now ends after the first cast: exactly one, still on the 900.
    ("{ sv = S({ [b + 1] = 300, [b + 2] = 900 }), polls = 60 } end,\n      \"inspired_marksmanship_i\", K.IM, -1, 2",
     "{ sv = S({ [b + 1] = 300, [b + 2] = 900 }), polls = 30 } end,   -- HARNESS 227: 60 -> 30, -1 -> 1\n"
     "      \"inspired_marksmanship_i\", K.IM, 1, 2", 1),
]


def main():
    src = open(SRC, encoding="utf-8").read()
    anchor = "\n-- THE RUNNER. The air-drop sections always run;"
    assert src.count(anchor) == 1
    src = src.replace(anchor, "\n" + SECTION + anchor)
    assert src.count("\nrun_h226()\n") == 1
    src = src.replace("\nrun_h226()\n", "\nrun_h226()\nrun_h227()\n")
    for old, new, n in PINS:
        assert src.count(old) == n, (old, src.count(old))
        src = src.replace(old, new)
    src = BANNER + src
    assert "\u2014" not in BANNER + SECTION
    dst = DST
    dev = os.environ.get("DEV")
    if dev:
        head, tail = src.split(anchor)
        tail = re.sub(r"\nrun_h(?!227)\d+\(\)", "", tail)
        src = head + anchor + tail
        dst = dev
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "w", encoding="utf-8", newline="\n").write(src)
    print("wrote", dst, len(src), "bytes")


if __name__ == "__main__":
    main()
