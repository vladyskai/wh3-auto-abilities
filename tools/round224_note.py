#!/usr/bin/env python3
"""Round 224 (the game patch of 2026-12-08): the tracker (section 10.101), the round document, CLAUDE.md and the
patch baseline. Idempotent: a second run changes nothing."""
ROOT = "C:\\Users\\vlady\\Desktop\\WH3_mod\\"
MD5 = "690cb28ff87f201c0138619e083d0c08"
OLD_MD5 = "d131f4bf86545a07c2718d3b3f499840"
BUILD = "27229048"
LOG = """
### 10.101 Round 224 - the game patch of 2026-12-08 (Steam build 27229048): derived tables (2026-12-11)

**Request:** user (2026-12-11): "New patch. Need you to check the game tables in case we need to change something
for our mod."

**Found** (`docs/DRIFT_2026-12-11_patch_build27229048.md`): 29 of 72 extracted tables changed, no header changed,
the army-bar tables did not change, no ability joined or left the wheel roster. Eight build gates refused against
the new data. What moved for the mod:
- The Withering and The Enfeebling Foe (the Chaos Dwarf bound copies): 1 use -> 2 uses. A key with more than one
  use needs a charge-hold row, or the mod re-orders the cast on an empty pool.
- Bloodthirst lasts 25 s (was 17): its lock time 77 -> 85 s.
- The game's Moulder monster attribute now also sits on the two Thanquol on Boneripper variants: 28 -> 30 units
  (Shock Collar, Remouldered).
- The Skaven Assassin and the Eshin Sorcerer now carry a contact effect on their weapon: the contact set 503 -> 505
  (Necrotic Phylactery).
- The Ataman's reload 4 -> 9 s. The hit points of 22 units in the blob tables (Bloodthirsters, Lammasu, squigs).
- No change needed: Stream of Corruption x2 and Pink Fire (bound) went from 2 uses to unlimited (their hold equals
  the recharge), Empowering Shrooms' area 35 -> 55 m (the trigger uses the 100 m cast range), the blasts of Burning
  Rage and Necrotic Explosion (same radius, same friendly fire).

**Change (tables only, no trigger, no roster change):** `tools/round224_patch.py` regenerated the reload table, the
lock-time table, the two blob tables, the rule sets and the contact set in both copies, and added two hold rows
(The Withering 90 s, The Enfeebling Foe 60 s).

**Proof:** harness 222 full suite **8,806 checks / 0 failures** (once). RED on the pre-patch files (the old values,
503 contact units). One rebased harness pin: harness 103 0zz, the hold rows 348 -> 350. One rebased builder gate:
round 192, the Moulder set 28 -> 30. Every other gate passes unchanged against the new data (run without packing by
the new `tools/offline_gates.py`). The battle HUD layout and the button template are byte-identical to the
pre-patch copies, the three game icons the mod uses still exist. The cast trace matches between the test build and
the release script apart from the 3 probe casts. NO workbook (the roster and every trigger text are unchanged).

**NOT SEEN IN GAME on the patched build.** NOT CHECKED: the game's own Lua library (a changed battle call would
show as errors in the first battle's log). The release pack was NOT rebuilt: the Workshop still carries round 223
with the pre-patch tables.
"""
DOC = """# Round 224: the game patch of 2026-12-08 (derived tables)

Date: 2026-12-11. Type: patch fix, tables only. Test pack installed: md5 `%s`. Harness 222: 8,806 / 0.
Steam build 26403568 -> 27229048. The full list of changes: `docs/DRIFT_2026-12-11_patch_build27229048.md`.

## Why

The user: "New patch. Need you to check the game tables in case we need to change something for our mod."
The standing rule: after every game patch re-extract, diff, and fix the mod's derived data before any other work.

## What the player sees

Almost nothing. No trigger changed and no ability was added or removed.

- A Chaos Dwarf caster with the bound copy of The Withering or The Enfeebling Foe now has 2 uses. The mod spends one,
  waits for the recharge (90 s and 60 s), then spends the other. Without the fix it would have kept ordering the cast
  while the ability was recharging.
- After Bloodthirst the mod waits 85 s before it looks at that ability again (the effect now lasts 25 s).
- Shock Collar and Remouldered can now pick Thanquol on Boneripper as a target (the game now counts him as a Clan
  Moulder monster).
- Necrotic Phylactery now also counts the Skaven Assassin and the Eshin Sorcerer as units that hit with a contact
  effect.
- Stream of Corruption and Pink Fire of Tzeentch (the bound copies) have unlimited uses now, so the mod keeps using
  them through the whole battle.

## How it was checked

1. The old tables were frozen in `gamedata/snapshot_2026-12-11_prepatch/`, the new ones extracted from the game.
2. `tools/diff_gamedata.py` lists every changed row and marks the ones that name a key of the mod.
3. `tools/offline_gates.py` ran all of the builder's gates against the new data without packing: 8 refused.
4. `tools/round224_patch.py` regenerated the tables. The gates then pass, after the one deliberate rebase (Moulder
   28 -> 30).
5. Harness 222: RED on the pre-patch files, then the full suite, 8,806 / 0.
6. The battle HUD layout was re-extracted: byte-identical.

## Rebased pins

| Pin | Old | New | Why |
|---|---|---|---|
| harness 103 0zz, rows in the charge-hold table | 348 | 350 | two keys went from 1 use to 2 |
| builder, round-192 gate, the Moulder set | 28 | 30 | the game added the attribute to two Thanquol variants |

## Not proven

- Nothing was seen in a battle on the patched game.
- The game's own Lua library was not compared with the pre-patch one.
- The Workshop item still carries round 223 (pre-patch tables) until the release pack is rebuilt and uploaded.

## Files

- `tools/diff_gamedata.py`, `tools/offline_gates.py`, `tools/token_diff.py` (new, reusable after the next patch)
- `tools/round224_patch.py`, `tools/h222_section.lua`, `tools/make_harness222.py`, `tools/h222_pins.json`,
  `tools/make_builder224.py`
- `mod_source/releases/20261211_patch_harness222/` (harness222.lua, the run, the RED section, the builder, its log)
- `docs/backups/round224/` (the pre-round copies)
""" % MD5

NOTE = ("- ROUND 224 (2026-12-11, THE GAME PATCH of 2026-12-08, Steam build 26403568 -> 27229048, TABLES ONLY, TEST PACK\n"
        "  INSTALLED: md5 690cb28f...; NO workbook; tracker 10.101; `docs\\WH3_round224_patch.md`, drift in\n"
        "  `docs\\DRIFT_2026-12-11_patch_build27229048.md`). 29 of 72 tables changed, no roster change, army_spec unchanged,\n"
        "  hud_battle and the button template byte-identical. 8 build gates refused. FIXED by tools\\round224_patch.py:\n"
        "  hold rows for The Withering (90 s) and The Enfeebling Foe (60 s), the dlc23 bound keys, 1 use -> 2. Lock table\n"
        "  (Bloodthirst 85 s), reload (Ataman 9 s), blob hit points (22 units), Moulder 28 -> 30 (Thanquol on Boneripper\n"
        "  x2, the round-192 gate rebased), contact 503 -> 505. Harness 222: 8,806 / 0 (once), RED on the pre-patch files,\n"
        "  one rebased pin (harness 103 0zz: 348 -> 350 hold rows), the cast trace matches apart from the 3 probe casts.\n"
        "  THE PATCH PROCEDURE NOW: copy gamedata\\wh3 to gamedata\\snapshot_<date>_prepatch, extract_gamedata.py,\n"
        "  tools\\diff_gamedata.py <old> <new> [--all] (marks rows naming a mod key), tools\\offline_gates.py <builder>\n"
        "  (EVERY gate without RPFM, packing or install: its 4 NameError lines on info / files / b are the skipped pack\n"
        "  steps), tools\\token_diff.py <old.lua> <new.lua> (what moved inside the one-line tables). NOT SEEN IN GAME on\n"
        "  the patched build, data_script.pack NOT diffed. The RELEASE PACK WAS NOT REBUILT: the Workshop carries round\n"
        "  223 with the pre-patch tables. tools\\game_build_baseline.txt = 27229048. Next battle from byte 1,213,178,998\n"
        "  (re-measure).\n")


def sub(s, old, new, n=1):
    assert s.count(old) == n, (old[:60], s.count(old))
    return s.replace(old, new)


def main():
    p = ROOT + "docs\\WH3_ability_tracker.md"
    s = open(p, encoding="utf-8", newline="").read()
    if "### 10.101 Round 224" not in s:
        s = s.rstrip("\n") + "\n" + LOG
        open(p, "w", encoding="utf-8", newline="").write(s)
    open(ROOT + "docs\\WH3_round224_patch.md", "w", encoding="utf-8", newline="\n").write(DOC)
    open(ROOT + "tools\\game_build_baseline.txt", "w", encoding="utf-8", newline="\n").write(BUILD + "\n")
    p = ROOT + "CLAUDE.md"
    s = open(p, encoding="utf-8", newline="").read()
    if "ROUND 224 (2026-12-11" not in s:
        s = sub(s, OLD_MD5, MD5)
        s = sub(s, "(round 223, 2026-12-07: the badge style, letters or the game's tick and cross)",
                "(round 224, 2026-12-11: the tables of the 2026-12-08 game patch)")
        s = sub(s, "20261207_badgestyle_harness221/build_and_install223.py", "20261211_patch_harness222/build_and_install224.py")
        s = sub(s, "(harness221: 8,804 checks;", "(harness222: 8,806 checks;")
        s = sub(s, "- MCT PAGE CONFLICT (found 2026-12-07", NOTE + "- MCT PAGE CONFLICT (found 2026-12-07")
        open(p, "w", encoding="utf-8", newline="").write(s)
    for t in (LOG, DOC):
        assert "\u2014" not in t and ";" not in t, "an em dash or a semicolon in a text for the user"
    print("tracker 10.101, round doc, baseline, CLAUDE.md written")


if __name__ == "__main__":
    main()
