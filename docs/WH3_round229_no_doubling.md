# Round 229: no doubled support casts, and the evening's explorations (2026-12-30)

User, 2026-12-30, on five improvement ideas: "1. It would be a good improvement. Build it. 2. Irrelevant. 3. Irrelevant.
4. Might be useful. We should test if this is possible. 5. Is it possible to compress all the trigger decision we made
into one single decision tree ... If yes, please create it." And: "I would also like to explore the stances now that we
can read unit stats during battle."

(2 = charges in scripted battles, 3 = measuring battles with the mod on and off. Both are closed.)

## 1. BUILT: a support ability skips a unit that already has it

**Before.** Two heroes with the same ability could both cast it on the same unit. The second cast only repeated an effect
that was already running.

**Now.** A unit is skipped while the game says the effect of this ability is on it, and for 5 counted seconds plus the
wind-up after another of our units was ordered to cast the same ability on it (the effect is not there yet). The next best
unit is taken instead. If there is none, the caster waits.

**Where.** Every trigger that picks one of our units, the self-or-ally ones and their own-caster half included.
**Not changed:** Eat da Runts!, the areas around the caster, the abilities placed on the ground, the blast placed on one of
our units, everything aimed at the enemy.

**Proof.**
- Harness 227: RED on the pre-round files (three casters, all three on unit 11), GREEN after the change (units 11 and 12).
  Full suite 8,946 checks, 0 failures. The cast trace matches apart from the 3 known probe casts.
- Test pack md5 `e425645eca12ab20bb75c004d257d5d3`, installed, unticked in the launcher.
- In battle (four skirmishes run by Claude, logs `archive/logs/battle_20261230_r229_*.txt`): 68 orders, 67 accepted, 1
  refused "on cooldown", 0 script errors. 14 casts of Cold-Blooded by 7 heroes, every one on a unit without the effect.
- **Not seen in battle:** Restock!, Blood Sacrifice and Pilgrimage of Skulls. Those armies lost before the moment came.
- No roster or trigger-text change, no workbook. The release script is regenerated, the release pack is not built.

## 2. TESTED: the healing limit is readable

`MaxHealthPercentCanReplenish` is the highest health a unit can still be healed to. So:

**healing left = that number minus the current health.**

Every unit starts with 75% of its health as healing left (for a unit of many soldiers the number never shows above 100%). Damage does not change it, only real healing uses it up. The
lowest seen in two battles was 32% (vampires after about 330 seconds). No unit was seen at 0, so what a heal does there is
not proven. Built in round 230 (`WH3_round230_heal_limit.md`).

## 3. CREATED: the trigger tree

- Page: `docs/trigger_tree.html`, also https://claude.ai/artifact/2jGqGzfRzeZAGdmBMTBWMq (private).
- Tools: `tools/trigger_tree/` (`extract_tabs.py` -> `facts.py` -> `tree.py`, then `twins.py`, `newmods.py`, `make_page.py`).
- 213 end points. For 980 of our 1,034 keys (94.8%) it gives the trigger the mod already uses. It was written with those
  answers at hand, so this is a measure of fit, not a test on unseen abilities.
- New abilities it can propose a trigger for: 174 in SFO (17 high, 97 medium, 59 low confidence, 1 to check) and 27 in
  Radious (9 high, 15 medium, 3 low). Proposals only.

### Discrepancies found (27 keys, checked against the tracker and the review documents, NOTHING changed)

| Group | Abilities | Today | Look-alikes | Proposal |
|---|---|---|---|---|
| A (16, corrected in round 230: Hellish Vigour Upgraded already had the ally arm) | Elixirs of Iron Skin, Puissance and Venom, Bastion's Defenders, Blood Lust x2, Cascading Fire Cloak, Elixir of Might, Enhanced Skavenbrew, Flesh to Stone, Hysterical Frenzy, Pha's Protection, Predatory Instincts, Rune of Thungni, Scroll of Shielding, Skavenbrew | Cast only on the caster, although the game lets them go on any ally in 100 to 200 m. The tracker says "cast on self for now (nearest-ally picker later)", and that later never came | the 11 keys with the ally arm | the ally arm: the caster or an ally in melee, the more valuable one |
| B (5) | Plaguefather's Oration, Stand or Die!, The Wintertooth Crown, Undeath Resurgent, Axe of Men | Leadership buffs that are blocked exactly while the caster wavers | Stand Your Ground, Hunter's Call | fire on wavering too |
| C (3) | Banner of Hellfire, The Bane Spear, The Nordland Runefang | 35 m damage areas that wait for the caster's own melee | the enemy_melee_near group | fire when an enemy in melee is in the area |
| D (3) | Apocalyptic Charge, Ferocious Battle Howl, Locus of Swiftness | Charge areas that look only at the caster | the aura_charge_only group | fire when any of our units in the area charges |

## 4. EXPLORED: stances

**Facts, all seen in game** (Wardancers with spears, clicks on the real buttons, `battle_20261230_r229_stances.txt`, and the
enemy's Black Orcs in the logs of 24 and 25 December):

- Casting one stance ends the other. The game allows one at a time.
- Clicking the active stance again switches it off. The base stats return.
- The live stats follow: Storm of Blades moved melee attack from 30 to 54 and melee defence from 49 to 25.
- The mod can read which stance is on. A switch costs about a second or two and nothing else.
- **Not tested:** switching a stance off from the script (a click was tested).

**Would a choice pay off?** `tools/stance_model.py` plays each stance against 1,088 enemy units with the formula of the
direct combat outcome model. Base stats, one unit against one, no charge, vigour or leadership. The figure is the change in
soldiers left, averaged over all enemies, compared with never using a stance.

| Unit | One stance always on | Chosen per enemy |
|---|---|---|
| Wardancers | +15% (worst -52%) | +23% |
| Wardancers (Asrai Spears) | -21% (worst -60%) | +3% |
| Wardancers, regiment of renown | -31% (worst -58%) | +13% |
| Bladesingers | +2% (worst -28%) | +31% |
| Black Orcs | -12% (worst -64%) | +2% |
| Black Orcs with shields | -4% (worst -51%) | +10% |
| Krimson Killerz | -27% (worst -64%) | +17% |
| Dechala | +18% (worst -40%) | +31% |

("One stance always on" is the first stance in the unit's list.) A chosen stance never loses in the model, because "none" is
one of the choices. In a real battle it can.

**Options (a ruling is needed, nothing is built):**

- **A, recommended: calculate.** In melee, take the live stats of our unit and of the enemy it fights, work out both sides'
  chance to hit and damage with each stance and with none, and switch when the gain is above 10%, at most every 10 seconds.
  First for the melee stances of the units in the table.
- **B: hit chances only.** Attack stance when it adds more to our hits than it costs us in defence. Nearly as good in the
  model, but it ignores armour, so it is wrong now and then for Krimson Killerz and Black Orcs.
- **C: leave stances manual.**

The hard part of A is knowing which enemy a unit fights. The game gives no such read that we have proven, so the nearest
enemy in melee would have to do. That is an assumption and needs a probe first.
