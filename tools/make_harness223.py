#!/usr/bin/env python3
"""Build harness223.lua from harness222.lua for round 225 (the read-only context probe).
Older harnesses are never edited. Edits: the banner, run_h223 and its call, the pins in PINS.
With DEV=<path> it writes a development copy that runs ONLY run_h223 (never used as proof)."""
import json
import os
import re

SRC = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261211_patch_harness222\harness222.lua"
DST = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261224_ctxprobe_harness223\harness223.lua"
SECTION = open(r"C:\Users\vlady\Desktop\WH3_mod\tools\h223_section.lua", encoding="utf-8").read()
BANNER = """-- ============================================================================
-- HARNESS 223 - ROUND 225 (the read-only context probe of the test build).
--   Edited vs harness222: this banner, run_h223 and its call.
--   RED control: H223_LIVE on docs/backups/round225/pre225_live.lua.
-- ============================================================================
"""
PINS = []


def main():
    src = open(SRC, encoding="utf-8").read()
    anchor = "\n-- THE RUNNER. The air-drop sections always run;"
    assert src.count(anchor) == 1
    src = src.replace(anchor, "\n" + SECTION + anchor)
    assert src.count("\nrun_h222()\n") == 1
    src = src.replace("\nrun_h222()\n", "\nrun_h222()\nrun_h223()\n")
    for old, new, n in PINS:
        assert src.count(old) == n, (old, src.count(old))
        src = src.replace(old, new)
    src = BANNER + src
    assert "\u2014" not in BANNER + SECTION
    dst = DST
    dev = os.environ.get("DEV")
    if dev:
        head, tail = src.split(anchor)
        tail = re.sub(r"\nrun_h(?!223)\d+\(\)", "", tail)
        src = head + anchor + tail
        dst = dev
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "w", encoding="utf-8", newline="\n").write(src)
    print("wrote", dst, len(src), "bytes")


if __name__ == "__main__":
    main()
