#!/usr/bin/env python3
"""Build harness222.lua from harness221.lua for round 224 (the game patch of 2026-12-08: derived tables only).
Older harnesses are never edited. Edits: the banner, run_h222 and its call, the pins in PINS.
With DEV=<path> it writes a development copy that runs ONLY run_h222 (never used as proof)."""
import json
import os
import re

SRC = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261207_badgestyle_harness221\harness221.lua"
DST = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261211_patch_harness222\harness222.lua"
SECTION = open(r"C:\Users\vlady\Desktop\WH3_mod\tools\h222_section.lua", encoding="utf-8").read()
BANNER = """-- ============================================================================
-- HARNESS 222 - ROUND 224 (the game patch of 2026-12-08, Steam build 27229048): the derived tables follow the new
--   game data (reload, lock times, hit points, the Moulder set, the contact set, two charge-hold rows).
--   Edited vs harness221: this banner, run_h222 and its call, the rebased pins.
--   RED control: H222_LIVE / H222_ANN on docs/backups/round224/pre224_*.lua.
-- ============================================================================
"""
# the pins rebased in this round: (old text, new text, how many times it occurs)
PINS = [tuple(p) for p in json.load(open(r"C:\Users\vlady\Desktop\WH3_mod\tools\h222_pins.json", encoding="utf-8"))]


def main():
    src = open(SRC, encoding="utf-8").read()
    anchor = "\n-- THE RUNNER. The air-drop sections always run;"
    assert src.count(anchor) == 1
    src = src.replace(anchor, "\n" + SECTION + anchor)
    assert src.count("\nrun_h221()\n") == 1
    src = src.replace("\nrun_h221()\n", "\nrun_h221()\nrun_h222()\n")
    for old, new, n in PINS:
        assert src.count(old) == n, (old, src.count(old))
        src = src.replace(old, new)
    src = BANNER + src
    assert "\u2014" not in BANNER + SECTION
    dst = DST
    dev = os.environ.get("DEV")
    if dev:
        head, tail = src.split(anchor)
        tail = re.sub(r"\nrun_h(?!222)\d+\(\)", "", tail)
        src = head + anchor + tail
        dst = dev
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "w", encoding="utf-8", newline="\n").write(src)
    print("wrote", dst, len(src), "bytes")


if __name__ == "__main__":
    main()
