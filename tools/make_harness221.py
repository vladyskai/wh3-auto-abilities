#!/usr/bin/env python3
"""Build harness221.lua from harness220.lua for round 223 (tuning, UI only: the badge style, letters or symbols).
Older harnesses are never edited. Edits: the banner, run_h221 and its call, the pins in PINS.
With DEV=<path> it writes a development copy that runs ONLY run_h221 (never used as proof)."""
import json
import os
import re

SRC = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261129_lookalikes_harness220\harness220.lua"
DST = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261207_badgestyle_harness221\harness221.lua"
SECTION = open(r"C:\Users\vlady\Desktop\WH3_mod\tools\h221_section.lua", encoding="utf-8").read()
BANNER = """-- ============================================================================
-- HARNESS 221 - ROUND 223 (tuning, UI only): the badge style. Letters by default, the game's green tick and red
--   cross when the optional MCT page's checkbox is ticked (a one-line file next to the game).
--   Edited vs harness220: this banner, run_h221 and its call, the rebased pins.
--   RED control: H221_LIVE / H221_ANN on docs/backups/round223/pre223_*.lua, H221_MCT on pre223_mct.lua.
-- ============================================================================
"""
# the pins rebased in this round: (old text, new text, how many times it occurs)
PINS = [tuple(p) for p in json.load(open(r"C:\Users\vlady\Desktop\WH3_mod\tools\h221_pins.json", encoding="utf-8"))]


def main():
    src = open(SRC, encoding="utf-8").read()
    anchor = "\n-- THE RUNNER. The air-drop sections always run;"
    assert src.count(anchor) == 1
    src = src.replace(anchor, "\n" + SECTION + anchor)
    assert src.count("\nrun_h220()\n") == 1
    src = src.replace("\nrun_h220()\n", "\nrun_h220()\nrun_h221()\n")
    for old, new, n in PINS:
        assert src.count(old) == n, (old, src.count(old))
        src = src.replace(old, new)
    src = BANNER + src
    assert "\u2014" not in BANNER + SECTION
    dst = DST
    dev = os.environ.get("DEV")
    if dev:
        head, tail = src.split(anchor)
        tail = re.sub(r"\nrun_h(?!221)\d+\(\)", "", tail)
        src = head + anchor + tail
        dst = dev
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "w", encoding="utf-8", newline="\n").write(src)
    print("wrote", dst, len(src), "bytes")


if __name__ == "__main__":
    main()
