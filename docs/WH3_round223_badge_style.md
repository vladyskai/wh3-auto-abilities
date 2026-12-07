# Round 223: the badge style (letters, or a green tick and a red cross)

Date: 2026-12-07. Type: tuning, UI only. Test pack installed: md5 `d131f4bf86545a07c2718d3b3f499840`. Harness 221: 8,804 / 0.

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

`tools\round223_patch.py`, `tools\h221_section.lua`, `tools\make_harness221.py`, `tools\h221_pins.json`,
`tools\make_builder223.py`, `mod_source\releases\20261207_badgestyle_harness221\`, the MCT page
`mod_source\script\mct\settings\smart_ability_autocast.lua`, backups in `docs\backups\round223\`.
