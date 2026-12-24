# Round 225: the live reads, proven in a battle

Date: 2026-12-24. Type: read-only probe in the test build. Test pack: md5 `1014b88dacef8c67190e5dc07d048db3`.
Harness 223: 8,812 / 0 (full suite, once). No trigger, roster or cast change. No workbook.

## Why

The user: "I would like to proceed to expand our mod using memreader plus ... Our goal is to identify all the units
stats in real time during the battle instead of reading from a table. Additionally, to identify if an ability is ready,
instead of what we are doing right now with the timer."

## The answer

Memreader Plus is not needed for either goal. The game's own interface objects answer both, through the call the mod has
used for health since round 83: `common.get_context_value("CcoBattleUnit", <unit id>, "<expression>")`. The list of
everything they offer ships with the game (data.pack, `documentation/ui/documentation.html`,
`tools/cco_doc.py show CcoBattleUnit`).

Two of the subscribed mods already read stats and cooldowns this way (the SBR recorder and Proactive Battle AI). The
others that need Memreader Plus change the engine's own code (secondary weapons, melee contact, battle control, splash
targets, Legendary unlocked, Altius), which neither goal requires.

## Seen in the battle (2026-12-24, 40 v 40 Empire, An Ogre's Folly, game 9.0.6)

| What | Unit card on screen | The read |
|---|---|---|
| Huntsman General, Leadership | 78 | 78 |
| Huntsman General, arrow recharge and uses | 89 s, 2 uses | 89.8 s, 2 uses |
| Engineer, Leadership | 76 | 76 |
| Own Greatswords, tired, 16 men: Melee Attack, Leadership | 39, -3 | 38.95, -3 |
| Enemy Hergig Jaegerkorps: Ammunition, Leadership, Speed | 17, 82, 36 | 17, 82, 36.3 |
| Enemy Karl Franz with Foe-Seeker: Speed, Melee Attack | 46, 65 | 45.9, 65 |

- It answers for our units and the enemy's, selected or not. 0 errors in about 15,000 to 20,000 calls per 10 s.
- One call costs about 9 microseconds.
- One expression returns every ability of a unit at once:
  `BattleAbilityList.JoinString(SetupAbilityContext.RecordKey + "=" + RemainingUses + "/" + RechargeTimeRemainingSecs + "/" + CanCurrentlyPerform, ";")`
  and one returns every stat: `UnitDetailsContext.StatList.JoinString(Key + "=" + Value, ";")`.
- `CanCurrentlyPerform` in the first 25 orders: "cannot" before all 10 orders the game then refused, "can" before all 15
  it accepted. It is "cannot" while the effect runs, while the ability recharges and when no use is left. In the same
  moments the script call `can_perform_special_ability` answered true.
- After an order there is a delay. The arrow was ordered at 46.75 and its wind-up began between 48.5 and 49.0. Between the
  end of the wind-up and the start of the recharge the ability reads ready for up to 1 s.

## Found on the way: the mod's clock runs slow

A poll is counted as 0.25 s, but the game runs it every 0.4 s of battle time (137 of 151 measured steps gave exactly
1.6, at normal and at fast speed). Every duration the mod counts in polls is 1.6 times longer than its number says.

- "More Powder!" was ready again at 115.0 and the mod's timer released it at 130.5: about 25 s of battle lost.
- It most likely explains the note of 2026-11-03 ("ready about 83 s after a cast against a 120 s table value").
  Not re-tested on that unit.
- Speeds the mod works out from positions are 1.6 times too high for the same reason (the closing rule, the Loons).
  Those numbers were tuned in battles as they are, so nothing was changed: a ruling is needed.

## Files

- `tools/round225_probe.lua`, `tools/round225_patch.py`, `tools/h223_section.lua`, `tools/make_harness223.py`,
  `tools/make_builder225.py`, `tools/analyze_ctx.py` (reads the probe's log lines)
- `tools/cco_doc.py` (the game's interface documentation), `tools/unpack_pfh.py` (reads a pack without RPFM)
- `mod_source/releases/20261224_ctxprobe_harness223/`, `docs/backups/round225/`
