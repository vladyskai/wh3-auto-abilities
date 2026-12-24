#!/usr/bin/env python3
"""Build harness224.lua from harness223.lua for round 226 (the live reads replace the timer and the armour table).
Older harnesses are never edited. Edits: the banner, run_h224 and its call, the pins in PINS.
With DEV=<path> it writes a development copy that runs ONLY run_h224 (never used as proof)."""
import os
import re

SRC = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261224_ctxprobe_harness223\harness223.lua"
DST = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261224_livereads_harness224\harness224.lua"
SECTION = open(r"C:\Users\vlady\Desktop\WH3_mod\tools\h224_section.lua", encoding="utf-8").read()
BANNER = """-- ============================================================================
-- HARNESS 224 - ROUND 226 (the game's own readiness, armour and hit points).
--   Edited vs harness223: this banner, run_h224 and its call, and the pins listed in tools/make_harness224.py.
--   RED control: H224_LIVE / H224_ANN on docs/backups/round226/pre226_*.lua.
-- ============================================================================
"""
PINS = []


def main():
    src = open(SRC, encoding="utf-8").read()
    anchor = "\n-- THE RUNNER. The air-drop sections always run;"
    assert src.count(anchor) == 1
    src = src.replace(anchor, "\n" + SECTION + anchor)
    assert src.count("\nrun_h223()\n") == 1
    src = src.replace("\nrun_h223()\n", "\nrun_h223()\nrun_h224()\n")
    for old, new, n in PINS:
        assert src.count(old) == n, (old, src.count(old))
        src = src.replace(old, new)
    src = BANNER + src
    assert "\u2014" not in BANNER + SECTION
    dst = DST
    dev = os.environ.get("DEV")
    if dev:
        head, tail = src.split(anchor)
        tail = re.sub(r"\nrun_h(?!224)\d+\(\)", "", tail)
        src = head + anchor + tail
        dst = dev
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "w", encoding="utf-8", newline="\n").write(src)
    print("wrote", dst, len(src), "bytes")


if __name__ == "__main__":
    main()
