#!/usr/bin/env python3
"""Build harness228.lua from harness227.lua for round 230 (the healing limit).
Older harnesses are never edited. Edits: the banner, run_h228 and its call, the pins in PINS.
With DEV=<path> it writes a development copy that runs ONLY run_h228 (never used as proof)."""
import os
import re

SRC = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261230_nodouble_harness227\harness227.lua"
DST = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261231_heallimit_harness228\harness228.lua"
SECTION = open(r"C:\Users\vlady\Desktop\WH3_mod\tools\h228_section.lua", encoding="utf-8").read()
BANNER = """-- ============================================================================
-- HARNESS 228 - ROUND 230 (the healing limit).
--   Edited vs harness227: this banner, run_h228 and its call, and the pins listed in tools/make_harness228.py.
--   RED control: H228_LIVE / H228_ANN on docs/backups/round230/pre230_*.lua.
-- ============================================================================
"""
PINS = []


def main():
    src = open(SRC, encoding="utf-8").read()
    anchor = "\n-- THE RUNNER. The air-drop sections always run;"
    assert src.count(anchor) == 1
    src = src.replace(anchor, "\n" + SECTION + anchor)
    assert src.count("\nrun_h227()\n") == 1
    src = src.replace("\nrun_h227()\n", "\nrun_h227()\nrun_h228()\n")
    for old, new, n in PINS:
        assert src.count(old) == n, (old, src.count(old))
        src = src.replace(old, new)
    src = BANNER + src
    assert "\u2014" not in BANNER + SECTION
    dst = DST
    dev = os.environ.get("DEV")
    if dev:
        head, tail = src.split(anchor)
        tail = re.sub(r"\nrun_h(?!228)\d+\(\)", "", tail)
        src = head + anchor + tail
        dst = dev
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "w", encoding="utf-8", newline="\n").write(src)
    print("wrote", dst, len(src), "bytes")


if __name__ == "__main__":
    main()
