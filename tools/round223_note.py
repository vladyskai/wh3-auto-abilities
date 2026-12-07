#!/usr/bin/env python3
"""Round 223 (tuning, UI only): the tracker (section 10.100), the round document and CLAUDE.md."""
ROOT = "C:\\Users\\vlady\\Desktop\\WH3_mod\\"
MD5 = "d131f4bf86545a07c2718d3b3f499840"
LOG = """
### 10.100 Round 223 - the badge style: letters, or a green tick and a red cross (2026-12-07)

**Request:** Workshop feedback (2026-12): "replace the symbols with red x and green tick, which will be more
eye-catching and easier to understand". User (2026-12-07): "Let's try it as an option in the MCT", "Let's see if it
is possible".

**Found:** the badge is text only (the letter is written with SetText, there is no text colour call, the badge
template draws no image). The game's own texts use a picture tag with a file path, and the game ships
`ui/skins/default/icon_check_green_22px.png` and `icon_cross_red_22px.png` (22 x 22, ui2.pack). So the symbol style
needs no new file in our pack.

**Change (UI only, no cast decision, the roster unchanged):**
- `FOURTH.badge_text(letter)`: A or M by default. In the symbol style the picture tag of the green tick (A) or the red
  cross (M). The one letter write shows it. `state.last_letter` keeps A / M, so every other path is untouched.
- The style is the first line of `smart_ability_autocast_style.txt` next to the game ("symbols"), read once when the
  battle loads (`FOURTH.load_style`). Anything else, or no file, means letters.
- The optional MCT page: a section "Badges" with a checkbox "Tick and cross" (off by default, one line, no tooltip).
  Its listener writes the file and calls `smart_ability_autocast_set_style(true / false)`, which repaints every badge
  in a running battle.
- TEST BUILD ONLY: the console command `zz_badge_style()` flips the style in battle. With two texts it shows those
  (to try another icon or tag).

**Proof:** harness 221 full suite **8,804 checks / 0 failures** (once). RED on the pre-round files: the style file
is ignored, there is no hook, the page has one option. One rebased pin: harness 193 MC2 counted one MCT option, now
two. `build_release.py`: the console list gained `zz_badge_style`, the file-open gate 2 -> 3 (the style file, read
only). The cast trace matches between the test build and the release script apart from the 3 probe casts (2,322
worlds). Tuning round: NO workbook (the roster and every trigger text are unchanged).

**NOT SEEN IN GAME.** UNPROVEN: that SetText draws the picture tag on our badge (if it does not, the badge would show
the tag's raw text), the size and place of the 22 px icon on the 24 px badge, and MCT sending
MctOptionSettingFinalized for this checkbox. The release pack was NOT rebuilt: the Workshop still carries round 222.
"""
DOC = """# Round 223: the badge style (letters, or a green tick and a red cross)

Date: 2026-12-07. Type: tuning, UI only. Test pack installed: md5 `%s`. Harness 221: 8,804 / 0.

## Why

Workshop feedback: "replace the symbols with red x and green tick, more eye-catching and easier to understand".
The user: "Let's try it as an option in the MCT", "Let's see if it is possible".

## What the player sees

- Nothing changes by default: M and A.
- With the Mod Configuration Tool, the mod's page has a new checkbox "Tick and cross" under "Badges". Ticked, a badge
  shows the game's green tick where it showed A (automatic) and the game's red cross where it showed M (manual).
- The click, the place of the badge, the hover card and the remembered choices are the same in both styles.

## How it works, in plain words

1. The MCT checkbox writes one word ("symbols" or "letters") into a small file next to the game,
   `smart_ability_autocast_style.txt`.
2. When a battle loads, the mod reads that word once.
3. Every badge text goes through one function. It used to write the letter. Now it asks "letters or symbols?" and
   writes either the letter or a picture tag that names one of the game's own icons.
4. If the checkbox is changed during a battle, the page tells the battle script and every badge is redrawn.

## How to test it in one battle

- With MCT: tick "Tick and cross", start a battle, select a unit with an ability.
- Without going through MCT (test build, Lua console): `zz_badge_style()` flips the style on the spot.
- If the badge shows raw text like `[[img:...` the game does not draw the tag on this kind of text, and the next
  attempt is an image slot on our own badge layout.

## Not proven

- SetText drawing the picture tag on our badge. Evidence only: the game's own texts use the same tag with a path.
- The icon's size and place on the badge (22 px icon, 24 px badge).
- MCT firing its "setting finalized" event for this checkbox.

## Files

`tools\\round223_patch.py`, `tools\\h221_section.lua`, `tools\\make_harness221.py`, `tools\\h221_pins.json`,
`tools\\make_builder223.py`, `mod_source\\releases\\20261207_badgestyle_harness221\\`, the MCT page
`mod_source\\script\\mct\\settings\\smart_ability_autocast.lua`, backups in `docs\\backups\\round223\\`.
""" % MD5
ROUND223 = [
    "- ROUND 223 (2026-12-07, TUNING, UI ONLY, TEST PACK INSTALLED: md5 d131f4bf...; NO workbook; tracker 10.100;",
    "  `docs\\WH3_round223_badge_style.md`). WORKSHOP FEEDBACK: green tick / red cross instead of A / M. USER: \"Let's try",
    "  it as an option in the MCT\". BUILT: FOURTH.badge_text(letter) inside the one letter write (state.last_letter",
    "  stays A / M), the symbol style = the game's picture tag around the game's OWN icons",
    "  ([[img:ui/skins/default/icon_check_green_22px.png]][[/img]] and icon_cross_red_22px.png, ui2.pack: no new pack",
    "  file), FOURTH.load_style reads the first line of smart_ability_autocast_style.txt next to the game ('symbols')",
    "  at load (behind FOURTH.remember_on, so old harness worlds never read it), the global hook",
    "  smart_ability_autocast_set_style(bool) repaints (FOURTH.badge_seen, weak keys, FOURTH.style_repaint). MCT page:",
    "  section 'Badges', checkbox badge_symbols 'Tick and cross', its MctOptionSettingFinalized listener is registered",
    "  ABOVE the reset control (harness 193 MC3 keeps the LAST listener) and writes the file + calls the hook. TEST",
    "  BUILD: console zz_badge_style() flips, zz_badge_style(a_text, m_text) shows any texts. build_release:",
    "  DEBUG_GLOBALS + zz_badge_style, the io.open gate 2 -> 3. Harness 221: 8,804 / 0 (once), RED on the pre-round",
    "  files and page, one rebased pin (harness 193 MC2: 1 -> 2 options), the cast trace matches apart from the 3",
    "  probe casts. NOT SEEN IN GAME. UNPROVEN: SetText drawing a [[img:]] tag on the badge (raw text on the badge =",
    "  it does not: next try an image slot in our own template's state), the icon's size / place, MCT firing the",
    "  finalize event for a checkbox. The RELEASE PACK WAS NOT REBUILT: the Workshop carries round 222. WAITING: the",
    "  user's battle. Next battle from byte 1,213,178,998 (re-measure).",
]


def one(s, a, b):
    assert s.count(a) == 1, (a[:70], s.count(a))
    return s.replace(a, b)


def main():
    p = ROOT + "docs\\WH3_ability_tracker.md"
    s = open(p, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in s else "\n"
    if "### 10.100 Round 223" not in s:
        open(p, "w", encoding="utf-8", newline="").write(s.rstrip("\r\n") + nl + LOG.replace("\n", nl))
    open(ROOT + "docs\\WH3_round223_badge_style.md", "w", encoding="utf-8", newline="\n").write(DOC)
    p = ROOT + "CLAUDE.md"
    s = open(p, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in s else "\n"
    s = one(s, "- Installed build: md5 `83ed1dfc209f14ce256fb0fb4bfe2a18`" + nl
            + "  (round 222, 2026-11-29: the look-alikes of The Liber Mortis).",
            "- Installed build: md5 `" + MD5 + "`" + nl
            + "  (round 223, 2026-12-07: the badge style, letters or the game's tick and cross).")
    s = one(s, "20261129_lookalikes_harness220/build_and_install222.py", "20261207_badgestyle_harness221/build_and_install223.py")
    s = one(s, "(harness220: 8,772 checks; it takes about 2 minutes)", "(harness221: 8,804 checks; it takes about 2 minutes)")
    a = "- ROUND 222 (2026-11-29, SIGN-OFF, TEST PACK INSTALLED: md5 83ed1dfc...; workbook v88; tracker 10.99)."
    s = one(s, a, nl.join(ROUND223) + nl + a)
    for t in (LOG, DOC):   # the CLAUDE.md note keeps the notes' own style
        assert "\u2014" not in t and ";" not in t.replace("[[/img]];", ""), "em dash or semicolon"
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("tracker, round doc and CLAUDE.md updated")


if __name__ == "__main__":
    main()
