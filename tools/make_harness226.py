#!/usr/bin/env python3
"""Build harness226.lua from harness225.lua for round 228 (the arm-everything button after the selection is cleared).
Older harnesses are never edited. Edits: the banner, run_h226 and its call, the pins in PINS.
With DEV=<path> it writes a development copy that runs ONLY run_h226 (never used as proof)."""
import os
import re

SRC = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261224_allbutton_harness225\harness225.lua"
DST = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261224_allbutton2_harness226\harness226.lua"
SECTION = open(r"C:\Users\vlady\Desktop\WH3_mod\tools\h226_section.lua", encoding="utf-8").read()
BANNER = """-- ============================================================================
-- HARNESS 226 - ROUND 228 (the arm-everything button after the selection is cleared).
--   Edited vs harness225: this banner, run_h226 and its call, and the pins listed in tools/make_harness226.py.
--   RED control: H226_LIVE / H226_ANN on docs/backups/round228/pre228_*.lua.
-- ============================================================================
"""
PINS = []


def main():
    src = open(SRC, encoding="utf-8").read()
    anchor = "\n-- THE RUNNER. The air-drop sections always run;"
    assert src.count(anchor) == 1
    src = src.replace(anchor, "\n" + SECTION + anchor)
    assert src.count("\nrun_h225()\n") == 1
    src = src.replace("\nrun_h225()\n", "\nrun_h225()\nrun_h226()\n")
    for old, new, n in PINS:
        assert src.count(old) == n, (old, src.count(old))
        src = src.replace(old, new)
    src = BANNER + src
    assert "\u2014" not in BANNER + SECTION
    dst = DST
    dev = os.environ.get("DEV")
    if dev:
        head, tail = src.split(anchor)
        tail = re.sub(r"\nrun_h(?!226)\d+\(\)", "", tail)
        src = head + anchor + tail
        dst = dev
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "w", encoding="utf-8", newline="\n").write(src)
    print("wrote", dst, len(src), "bytes")


if __name__ == "__main__":
    main()
