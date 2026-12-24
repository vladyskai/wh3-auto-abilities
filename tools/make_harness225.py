#!/usr/bin/env python3
"""Build harness225.lua from harness224.lua for round 227 (the arm-everything button without a wheel).
Older harnesses are never edited. Edits: the banner, run_h225 and its call, the pins in PINS.
With DEV=<path> it writes a development copy that runs ONLY run_h225 (never used as proof)."""
import os
import re

SRC = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261224_livereads_harness224\harness224.lua"
DST = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261224_allbutton_harness225\harness225.lua"
SECTION = open(r"C:\Users\vlady\Desktop\WH3_mod\tools\h225_section.lua", encoding="utf-8").read()
BANNER = """-- ============================================================================
-- HARNESS 225 - ROUND 227 (the arm-everything button without a wheel).
--   Edited vs harness224: this banner, run_h225 and its call, and the pins listed in tools/make_harness225.py.
--   RED control: H225_LIVE / H225_ANN on docs/backups/round227/pre227_*.lua.
-- ============================================================================
"""
PINS = [
    # the mock: the button asks for the panel with the game's second argument (false); that is not a HUD walk
    ("      W.hud_walks = W.hud_walks + 1\n",
     "      if assert_on_fail == false then W.panel_asks = (W.panel_asks or 0) + 1   -- HARNESS 225: the ALL button's own ask\n"
     "      else W.hud_walks = W.hud_walks + 1 end\n", 1),
]


def main():
    src = open(SRC, encoding="utf-8").read()
    anchor = "\n-- THE RUNNER. The air-drop sections always run;"
    assert src.count(anchor) == 1
    src = src.replace(anchor, "\n" + SECTION + anchor)
    assert src.count("\nrun_h224()\n") == 1
    src = src.replace("\nrun_h224()\n", "\nrun_h224()\nrun_h225()\n")
    for old, new, n in PINS:
        assert src.count(old) == n, (old, src.count(old))
        src = src.replace(old, new)
    src = BANNER + src
    assert "\u2014" not in BANNER + SECTION
    dst = DST
    dev = os.environ.get("DEV")
    if dev:
        head, tail = src.split(anchor)
        tail = re.sub(r"\nrun_h(?!225)\d+\(\)", "", tail)
        src = head + anchor + tail
        dst = dev
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "w", encoding="utf-8", newline="\n").write(src)
    print("wrote", dst, len(src), "bytes")


if __name__ == "__main__":
    main()
