#!/usr/bin/env python3
"""Round 222 (sign-off): the tracker (nine rows, section 10.99) and CLAUDE.md."""
ROOT = "C:\\Users\\vlady\\Desktop\\WH3_mod\\"
SPOT = {
    "wh2_main_character_abilities_shield_of_the_old_ones": 130,
    "wh2_dlc12_character_abilities_supreme_shield_of_the_old_ones": 130,
    "wh2_dlc10_lord_abilities_gaze_of_khaine": 80,
    "wh3_dlc24_lord_abilities_lord_of_grand_cathay": 80,
    "wh3_dlc23_bound_abilities_breath_of_hatred": 80,
    "wh3_dlc23_character_abilities_breath_of_hatred": 80,
}
ARM = {"wh_main_spell_bound_staff_of_damnation": 180, "wh3_cp1_character_abilities_offense_prayer": 80}
COD = "wh3_dlc24_character_abilities_change_or_die"
LOG = """
### 10.99 Round 222 - the look-alikes of The Liber Mortis (2026-11-29)

**Request:** after round 221 the user asked for a check of the abilities the tracker groups with The Liber Mortis
("Yes, check them"). All rode `melee_unwavering`: the caster himself in melee, cast on himself.

**Found (game data):** Shield of the Old Ones is the same case (a 35 m area placed anywhere within 150 m). A scan of
the family found six more with a cast range: Supreme Shield of the Old Ones (150 m), Gaze of Khaine, Lord of Grand
Cathay, Breath of Hatred (100 m, ground form), Staff of Damnation (200 m) and Mantra of Righteousness (100 m), the last
two cast on one of our units (no ground form). Change or Die! has no cast range, its 35 m area sits on the caster.
Scrying Stone is self only. Rot or Die! is unclear (effect range 0, yet 6 affected friendly units in the game's row).

**Options given:** per group, A the Liber Mortis rule, B round 199's ally arm, C keep. Recommended: A for the five
with a ground form, the ally arm for the two without, the aura rule for Change or Die!, Rot or Die! left alone.
**Ruling (2026-11-29):** "Yes, build them".

**Change (entries only, one line of code):**
- `ally_ground_melee_best` (now 6 entries, 7 keys): Shield of the Old Ones and Supreme Shield (bound 130 m), Gaze of
  Khaine, Lord of Grand Cathay, Breath of Hatred (bound 80 m). `start_armed` keeps their default. Gaze of Khaine still
  starts on M (a risky entry, round 167).
- `ally_value_arm = true` on Staff of Damnation (bound 180 m) and Mantra of Righteousness (bound 80 m).
- The game's ally target rules (`FOURTH.ATARGET_TEXT`) now bind an entry's ally arm too. FOUND WHILE BUILDING: the game
  only lets the Mantra target Tiger Warriors (`unit_is_not_tiger_warrior`), so its ally arm takes Tiger Warriors only.
- Change or Die! on `melee_or_wavering_aura` (`aura_real = 35`: 24 m).
`melee_unwavering` 277 -> 271.

**Consequence:** a caster fighting alone no longer fires the five placed areas.

**Proof:** harness 220 full suite **8,772 checks / 0 failures**. RED on the pre-round snapshot: no cast for each of
the five while two of our units fight 60 m from an idle caster (GREEN: one ground cast under the closer one), one cast
for the Shield's caster alone in melee (GREEN: none), no cast for Staff of Damnation, the Mantra and Change or Die!
while only an ally fights (GREEN: one each, the Mantra on Tiger Warriors only). Rebased pins: the `melee_unwavering`
count 277 -> 271, `ally_ground_melee_best` 1 -> 6, the `ally_range_real` field count 81 -> 88, the ally-arm entry
count 7 -> 9, harness 82's batch list (Change or Die! replaced by its sibling Rot or Die!). Builder: the round-199
gate 9 -> 11 entries. The cast trace matches between the test build and the release script apart from the 3 probe
casts. Workbook v88.

**Not seen in game.** Not verified: an area ability ordered at one of our units (Staff of Damnation, the Mantra).
The release pack was NOT rebuilt.
"""
ROUND222 = [
    "- ROUND 222 (2026-11-29, SIGN-OFF, TEST PACK INSTALLED: md5 83ed1dfc...; workbook v88; tracker 10.99). USER: 'Yes,",
    "  check them' (the look-alikes of The Liber Mortis), then 'Yes, build them' (the recommended trigger each). ENTRIES",
    "  ONLY: Shield of the Old Ones, Supreme Shield (150 m: 130), Gaze of Khaine, Lord of Grand Cathay, Breath of Hatred",
    "  (100 m: 80) on ally_ground_melee_best (6 entries, 7 keys; start_armed with a ROUND 222 comment; Gaze of Khaine is",
    "  risky and stays on M). Staff of Damnation (200 m) and Mantra of Righteousness (100 m) keep melee_unwavering and",
    "  get ally_value_arm = true (no ground form). Change or Die! on melee_or_wavering_aura (aura_real 35).",
    "  melee_unwavering 271. ONE CODE LINE: ability.atarget is also set for an entry with ally_value_arm (the game's",
    "  ally target rules bind the ally arm): the Mantra's rule is unit_is_not_tiger_warrior, so its ally arm takes Tiger",
    "  Warriors only (found while building, told to the user). Harness 220: 8,772 / 0, RED on the pre-round files, the",
    "  cast trace matches apart from the 3 probe casts. REBASES: melee_unwavering 277 -> 271, ally_ground_melee_best",
    "  1 -> 6, ally_range_real fields 81 -> 88, ally-arm entries 7 -> 9 (harness 198 pin, the builder's round-199 gate",
    "  9 -> 11), harness 82's batch list (Change or Die! -> Rot or Die!). NOT TOUCHED: Rot or Die! (effect range 0 but 6",
    "  affected friendly units in the game's row: ask the user what he sees), Scrying Stone (self only). NOT SEEN IN",
    "  GAME. NOT VERIFIED: an area ability ordered at one of our units. A caster fighting ALONE no longer fires the five",
    "  placed areas (told to the user, who may prefer the ally arm for the Shields). The RELEASE PACK WAS NOT REBUILT",
    "  (the data folder still holds round 220's, md5 89db1c19...), the Workshop Update is still NOT CONFIRMED. Next",
    "  battle from byte 1,213,178,998 (re-measure).",
]


def one(s, a, b):
    assert s.count(a) == 1, (a[:70], s.count(a))
    return s.replace(a, b)


def main():
    p = ROOT + "docs\\WH3_ability_tracker.md"
    s = open(p, encoding="utf-8", newline="").read()
    assert "### 10.99 Round 222" not in s
    nl = "\r\n" if "\r\n" in s else "\n"
    lines = s.split(nl)
    hit = 0
    for i, l in enumerate(lines):
        if not (l.startswith("| ") and "implemented (in-melee self)" in l):
            continue
        head = l.split("|")[1]
        cells = l.split("|")
        for k, bound in SPOT.items():
            if ("`%s`" % k) in head:
                cells[2] = " `implemented (ally_ground_melee_best, round 222)` "
                cells[3] = " ally_ground_melee_best "
                cells[4] = (" The ground under our unit in melee with the most value of our units in melee within 24 m, "
                            "two units or more, within %d m of the caster (round 222, user: \"Yes, build them\"). " % bound)
                hit += 1
        for k, bound in ARM.items():
            if ("`%s`" % k) in head:
                cells[2] = " `implemented (in-melee self + ally arm, round 222)` "
                cells[4] = (" When in melee (and not fleeing): cast on self, or on the most valuable unit of ours in melee "
                            "within %d m when it is worth more or the caster does not fight (round 222)%s. "
                            % (bound, ", Tiger Warriors only" if "offense_prayer" in k else ""))
                hit += 1
        if ("`%s`" % COD) in head:
            cells[2] = " `implemented (melee_or_wavering_aura, round 222)` "
            cells[3] = " melee_or_wavering_aura "
            cells[4] = " The caster or one of our units within 24 m of him in melee or wavering: cast on self (round 222). "
            hit += 1
        lines[i] = "|".join(cells)
    assert hit == 9, hit
    s = nl.join(lines)
    open(p, "w", encoding="utf-8", newline="").write(s.rstrip("\r\n") + nl + LOG.replace("\n", nl))
    p = ROOT + "CLAUDE.md"
    s = open(p, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in s else "\n"
    s = one(s, "- Installed build: md5 `1fd34d992cadcb55992d692bb3a6810e`" + nl
            + "  (round 221, 2026-11-28: The Liber Mortis fires on the best melee spot).",
            "- Installed build: md5 `83ed1dfc209f14ce256fb0fb4bfe2a18`" + nl
            + "  (round 222, 2026-11-29: the look-alikes of The Liber Mortis).")
    s = one(s, "20261128_liber_harness219/build_and_install221.py", "20261129_lookalikes_harness220/build_and_install222.py")
    s = one(s, "(harness219: 8,693 checks; it takes about 2 minutes)", "(harness220: 8,772 checks; it takes about 2 minutes)")
    s = one(s, "Current roster (round 221): 982 ABILITIES entries", "Current roster (round 222): 982 ABILITIES entries")
    s = one(s, "| `docs\\WH3_abilities_master_v87_2026-11-28.xlsx` | the current master spreadsheet (versioned, newest wins). "
            "Built by `tools\\make_xlsx_v87.py`, verified by `tools\\verify_xlsx_v87.py <v86 md5> <pack md5>` (v87 = v86 + ",
            "| `docs\\WH3_abilities_master_v88_2026-11-29.xlsx` | the current master spreadsheet (versioned, newest wins). "
            "Built by `tools\\make_xlsx_v88.py`, verified by `tools\\verify_xlsx_v88.py <v87 md5> <pack md5>` (v88 = v87 + "
            "the round-222 look-alikes: 6 rows on ally_ground_melee_best, Change or Die! on melee_or_wavering_aura, the "
            "ally arm sentence on 2 rows, 8 cards. v87 = v86 + ")
    a = "- ROUND 221 (2026-11-28, SIGN-OFF, TEST PACK INSTALLED: md5 1fd34d99...; workbook v87; tracker 10.98)."
    s = one(s, a, nl.join(ROUND222) + nl + a)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("tracker and CLAUDE.md updated")


if __name__ == "__main__":
    main()
