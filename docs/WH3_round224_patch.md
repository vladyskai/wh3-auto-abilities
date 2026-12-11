# Round 224: the game patch of 2026-12-08 (derived tables)

Date: 2026-12-11. Type: patch fix, tables only. Test pack installed: md5 `690cb28ff87f201c0138619e083d0c08`. Harness 222: 8,806 / 0.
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
