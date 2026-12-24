# Round 226: the game's own answer instead of the timer and the armour table

Date: 2026-12-24. Type: tuning (no trigger, roster or trigger-text change, so no workbook). Test pack installed: md5
`922bc8d06b557e9012cb01eb0c8890f5`. The release pack was NOT rebuilt: the Workshop carries round 224.

## The request

The user (2026-12-24): "Our goal is to identify all the units stats in real time during the battle instead of reading
from a table. Additionally, to identify if an ability is ready, instead of what we are doing right now with the timer."
Round 225 proved the reads. This round makes the mod use them.

## What changed

**1. Is the ability ready?** (`FOURTH.live_lock`, asked first in `FOURTH.locked_now`)

- Once per poll the mod reads every ability of a unit in one call: uses left, seconds of recharge left, may it be cast,
  is its effect running, seconds of wind-up left.
- The game says no (recharging, effect running, no use left, winding up): no order.
- The game says yes: the mod's counted recharge is dropped, even if it would have held longer.
- After an order of ours the game still says "ready" until the wind-up begins. So the mod waits until it sees the cast
  take. If nothing is seen for 5 counted seconds (8 s of battle), the cast was lost and the mod orders it again.
- A "no" without a visible reason is not believed: the old checks decide and the log says it once.
- When the read gives nothing, the old timers work exactly as before.

**2. "Another ability is recharging"** (Mad Cap Mushrooms, Scroll of Power and the like, `FOURTH.recharging_count`): the
game's own recharge, so abilities the player casts by hand count too. Spells still do not count (as before).

**3. Armour and hit points of the target** (`FOURTH.def_of`): blasts and armour-piercing shots use the unit's armour and
hit points of this moment. The generated table is only the fallback. This also closes a gap: 143 units (104 large, 39
infantry) have a battle name that differs from the table's, so the mod did not know their armour. Seen in battle: the
Steam Tank and the Demigryph Knights of the Royal Altdorf Gryphites. For all 63 units that were in the table the live
armour at the start of the battle was equal to it.

## Proof

- RED first: harness 224's section on `docs/backups/round226/pre226_*.lua` shows the old behaviour (the timer holds a
  ready ability, orders one the game says is recharging, uses the table armour).
- Harness 224, all sections: 8,858 checks / 0 failures. NEW runner `tools/run_harness_split.py`: every section runs once,
  in parallel parts, 44 s instead of about 2 minutes. Sections up to 118 stay together (they check their order).
- Every build gate passed, plus a new one. The cast trace of the release build matches apart from the 3 probe casts.

## Seen in the battle (40 v 40 Empire, An Ogre's Folly, the same armies as the round-225 battle)

Log: `archive/logs/battle_20261224_r226_live.txt` (from byte 1,237,198,814).

| | Round 225 (the timer) | Round 226 (the live read) |
|---|---|---|
| Orders the game accepted | 20 | 23 |
| Orders the game refused ("on cooldown") | 14 | 0 |
| Released before the counted timer | none possible | 7 times, 16 to 85 counted seconds earlier |
| Script errors | 0 | 0 |

- The game never answered "no" without a visible reason.
- A lost cast was seen and repaired: at 164.2 our Huntsman General ordered Oil Flask at Karl Franz, was hit in the same
  moment and no use was spent. The timer would have held the ability for 85 more counted seconds. The mod ordered it
  again at 169.5 and it went out (one use gone, recharge running).
- Cost: the polls without the test log and probes took 18.0 ms of every second, 13.2 in the round-225 battle. The two
  battles did not run the same way (one trigger that hardly cost anything before took 459 ms in this one), so how much
  of the difference comes from the new reads is not known.
- NOT seen in this battle: a decision that changed because of the live armour. The armour of every target it chose was
  equal to the table's.

## The test day (2026-12-24, 16:17 to 17:52, 18 battles run by Claude)

Skirmishes of about 40 v 40 with generated armies, 17 different races on our side (not played there: Empire, Kislev,
Slaanesh, Tomb Kings, Vampire Counts, Daemons). Log: `archive/logs/battle_20261224_r226_testday.txt`, read with
`tools/analyze_testday.py`.

| | Result |
|---|---|
| Different abilities cast | 109 |
| Orders the game accepted | 446 |
| Orders the game refused | 2 |
| Casts whose effect could be checked in the game's state afterwards | 316, of which 314 took effect |
| Released before the counted timer | 74 times |
| Script errors | 0 |
| Units whose live armour left the table's value | 536 of 1,462 |
| Polls, without the log and the probes, at normal speed | 1.6 to 10.4 ms of every second |

- The two casts without effect are Crippling Throw by Ogre Hunters. The game forbids it in melee, and the enemy reached
  them during the wind-up. No use was spent and the mod ordered it again later.
- One refusal is the same Hunter in melee, one is Potion of Foolhardiness on a Marauder Chieftain. Both fell within
  about 8 s of moments in which the game said "cannot be cast" with no recharge, no running effect and uses left. The
  mod then lets its old checks decide. That this caused the refusals is NOT PROVEN: no order was tried in any of the 37
  logged rows of that kind. A refusal costs an 8 s wait and no use. Not a bug as such, nothing built.
- One logged target choice used a live armour that differs from the table: Windblade on Phoenix Guard (83, table 110).
- The Dwarf battle was played twice: the first time the arm-everything click switched everything OFF (all was armed by
  default) and the mod correctly cast nothing.
- FOUND (older than this round, FIXED in round 227): the arm-everything button appears only after ONE unit with an ability of
  ours has been selected on its own. Selecting the whole army first shows no button.
- NOT covered: sieges, campaign battles, several armies on a side, multiplayer.

## Not done, needs a ruling

1. The mod's clock: a poll is counted as 0.25 s but takes 0.4 s of battle time. The timer no longer matters for
   readiness, but every other duration and speed the mod counts (the closing rule, the Loons, the waits after a cast)
   is still 1.6 times off. Those numbers were tuned in battles as they are.
2. `IsFiringMissiles` tells directly whether a unit is shooting, seen 2 to 34 counted seconds before our ammunition-based
   flag in most units. It could replace that flag. It is a trigger change.
3. Counting spells as "recharging" for Mad Cap Mushrooms and the like.

## Files

`tools/round226_live.lua`, `tools/round226_patch.py`, `tools/h224_section.lua`, `tools/make_harness224.py`,
`tools/make_builder226.py`, `tools/run_harness_split.py`, `tools/analyze_livelock.py` (reads a battle),
`tools/analyze_ctx_tables.py` (live armour against the table), `mod_source/releases/20261224_livereads_harness224/`,
`docs/backups/round226/`.
