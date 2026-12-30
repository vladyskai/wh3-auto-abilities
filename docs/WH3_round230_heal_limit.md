# Round 230: a heal skips a unit that has no healing left (2026-12-31)

User, 2026-12-31, on the healing limit ("skipping used-up units would rarely have mattered in these battles"): "Implement
it anyways please."

## The change

The game lets a unit regain only part of its health in one battle. When a unit has less than 1% of its health left to
regain, the pure heals treat it as not wounded. The next wounded unit is taken, or the heal waits.

- **24 abilities:** the ones that do nothing but heal, listed from the game's own tables
  (`tools/gen_pure_heal_keys.py`). The build refuses a list that differs from the game data.
- **Not changed:** heals that also do something else useful: restore vigour (for example Berry Wine, Bugman's XXXXXX,
  Regrowth), give armour, resistance or other stats, refill ammunition, or damage enemies.
- **The 1% line is Claude's number.**
- If the game does not answer, the heal goes out as before.

**A detail of the number.** For a unit of many soldiers the game never shows more than 100%, so an unhurt one reads
"nothing left". That is why only units at or below 75% health are asked. For those, the number was right in every row of
the four logs of 30 December (4,100 rows, the lowest was 25% left).

## Proof

- Harness 228: RED on the pre-round files (the used-up unit gets the heal), GREEN after. Full suite 9,006 checks, 0 failures.
- Test pack md5 `2f266d2857cfa8c25a10cfed129b0e94`, installed. NOT seen in a battle.
- In the next log: a line `HEAL LIMIT: unit <id> has no healing left` when it happens.
- No roster or trigger-text change, no workbook. The release pack is not built.

## Group A, corrected

Hellish Vigour Upgraded was listed in group A by mistake: it has had the ally arm since round 199. Group A is **16 keys, 15
abilities**, the whole list 27 keys. The user (2026-12-31): "I want to go group by group and within each group ability by
ability."

## Group A, ability by ability (OPEN: rulings)

Today all 15 are cast only on the caster, while it fights in melee and does not waver. **V** = the ally rule of round 199:
the caster or one of our units in melee within reach, whichever has the higher live value, the caster on a tie.

| # | Ability | Effect | Uses, recharge | Reach (bound) | Proposal |
|---|---|---|---|---|---|
| 1 | Blood Lust (2 keys) | armour-piercing damage +25%, 33 s | no limit, 60 s | 80 m | V |
| 2 | Bastion's Defenders | melee defence +24, immune to flanking, 30 s | no limit, 90 s | 80 m | V |
| 3 | Predatory Instincts | melee attack +24, damage +25%, causes fear, 25 s, Tiger Warriors only | no limit, 90 s | 80 m | V, among Tiger Warriors |
| 4 | Rune of Thungni | damage +25%, hits cut enemy armour by 30, 40 s | no limit, 120 s | 80 m | V |
| 5 | Alchemist's Elixir of Puissance | melee attack +40, 29 s | 2, 90 s | 80 m | V |
| 6 | Elixir of Might | melee attack +24, normal damage +60%, 36 s | 1 | 80 m | V |
| 7 | Hysterical Frenzy | melee attack +40, damage +25%, 28 s | 2, 43 s | 180 m | V |
| 8 | Cascading Fire Cloak | armour-piercing damage +25%, melee defence +24, 19 s | 2, 60 s | 180 m | V |
| 9 | Skavenbrew | melee attack +40, normal damage +30%, immune to psychology, armour -30, 47 s | 1 | 80 m | V |
| 10 | Enhanced Skavenbrew | melee attack +50, normal damage +50%, mass +25%, terror, armour -40, 60 s | 2, 90 s | 80 m | V |
| 11 | Pha's Protection | armour +30, melee defence +24, 22 s | 2, 60 s | 180 m | V |
| 12 | Scroll of Shielding | all damage taken -20%, 57 s | 1 | 80 m | V |
| 13 | Alchemist's Elixir of Venom | poisons what it hits, 36 s | 1 | 80 m | V (the gain is only that a hero behind the line uses it) |
| 14 | Alchemist's Elixir of Iron Skin | armour +90, 25 s | 2, 90 s | 80 m | V weighted by the armour the unit lacks |
| 15 | Flesh to Stone | physical damage taken -60%, 19 s | 3, 90 s | 180 m | V, and units under missile fire count too |

Row 14: share of normal damage that still gets through (developer's armour roll, 50 to 100% of the armour): armour 30: 78%,
with the elixir 13%. Armour 100: 25%, with the elixir 0%.
