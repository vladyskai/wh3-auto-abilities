#!/usr/bin/env python3
"""Round 221 (sign-off): the tracker (the row of The Liber Mortis, section 10.98) and CLAUDE.md."""
ROOT = "C:\\Users\\vlady\\Desktop\\WH3_mod\\"
KEY = "wh2_dlc09_lord_abilities_the_liber_mortis"
LOG = """
### 10.98 Round 221 - The Liber Mortis on the best melee spot (2026-11-28)

**Field (the user's campaign battle on the Workshop build, which writes no log):** "I think this ability does not
activate when it should". The entry rode `melee_unwavering`: Arkhan himself in melee, cast on himself (questionnaire
#344, "when in melee: cast at own feet"). Arkhan is a spellcaster who normally stands behind the line. The game's rows:
+40% physical resistance and +8 leadership for 15 s to our units within 35 m of the spot, the spot anywhere within
150 m (`target_ground` true), 3 uses, 90 s recharge.

**Options given:** A the best melee spot, B allies near Arkhan (the cast stays at his feet), C keep.
**Ruling (2026-11-28):** "A, best melee spot".

**Change:** NEW family `ally_ground_melee_best` (142 families, `melee_unwavering` 278 -> 277).
`FOURTH.evaluate_ally_ground_melee_best`: every unit of ours in melee and not routing (the caster included) is a
candidate spot when it is within 130 m of the caster (the range rule on 150 m). A spot counts our units in melee within
24 m of it (70% of 35 m, edge to edge) and needs `FOURTH.MELEE_SPOT_MIN_UNITS` = 2 of them, the chosen unit included
(the 2 is Claude's number, named to the user). The most live value wins, more units on a tie, then the closer spot.
The cast is the ground form at the chosen unit's position. Pre-cast re-check (`ah_mode` "melee_spot"): the chosen unit
still alive, still in melee, still inside 130 m. The entry keeps its default (armed).

**Consequence:** Arkhan fighting alone no longer fires it.

**Proof:** harness 219 full suite **8,693 checks / 0 failures**. RED on the pre-round snapshot: no cast while two of
our units fight 60 m from an idle caster (GREEN: one ground cast under the closer one), the old unit-form cast on a
caster in melee (GREEN: the ground form at his feet), one cast for a caster alone in melee (GREEN: none). Rebased
pins: the `melee_unwavering` count 278 -> 277 (14 family pins, harness 92 0h, the two roster summaries), the
`ally_range_real` field count 80 -> 81 (three), the allowed-wording table of harness 93 (one line added). The cast
trace matches between the test build and the release script apart from the 3 probe casts. Workbook v87.

**Not seen in game.** The release pack was NOT rebuilt: the Workshop build keeps the old rule until the user has
fought a battle on the test pack.
"""


def one(s, a, b):
    assert s.count(a) == 1, (a[:70], s.count(a))
    return s.replace(a, b)


def main():
    p = ROOT + "docs\\WH3_ability_tracker.md"
    s = open(p, encoding="utf-8", newline="").read()
    assert "### 10.98 Round 221" not in s
    nl = "\r\n" if "\r\n" in s else "\n"
    lines = s.split(nl)
    hit = 0
    for i, l in enumerate(lines):
        if l.startswith("| ") and ("`%s`" % KEY) in l.split("|")[1] and "implemented (in-melee self)" in l:
            cells = l.split("|")
            cells[2] = " `implemented (ally_ground_melee_best, round 221)` "
            cells[3] = " ally_ground_melee_best "
            cells[4] = (" The ground under our unit in melee with the most value of our units in melee within 24 m, two "
                        "units or more, within 130 m of the caster (round 221, user: \"A, best melee spot\"). ")
            lines[i] = "|".join(cells)
            hit += 1
    assert hit == 1, hit
    s = nl.join(lines)
    open(p, "w", encoding="utf-8", newline="").write(s.rstrip("\r\n") + nl + LOG.replace("\n", nl))
    p = ROOT + "CLAUDE.md"
    s = open(p, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in s else "\n"
    s = one(s, "- Installed build: md5 `a0283f3e353a894075e1a72d1317c186`" + nl
            + "  (round 220, 2026-11-28: placed effects fire on the move, no evaluator call while a cast cannot go out).",
            "- Installed build: md5 `1fd34d992cadcb55992d692bb3a6810e`" + nl
            + "  (round 221, 2026-11-28: The Liber Mortis fires on the best melee spot).")
    s = one(s, "20261128_placed_harness218/build_and_install220.py", "20261128_liber_harness219/build_and_install221.py")
    s = one(s, "(harness218: 8,646 checks; it takes about 2 minutes)", "(harness219: 8,693 checks; it takes about 2 minutes)")
    s = one(s, "Current roster (round 210): 982 ABILITIES entries / 1,035 ability keys / 141 trigger evaluator families.",
            "Current roster (round 221): 982 ABILITIES entries / 1,035 ability keys / 142 trigger evaluator families.")
    s = one(s, "| `docs\\WH3_abilities_master_v86_2026-11-28.xlsx` | the current master spreadsheet (versioned, newest wins). "
            "Built by `tools\\make_xlsx_v86.py`, verified by `tools\\verify_xlsx_v86.py <v85 md5> <pack md5>` (v86 = v85 + ",
            "| `docs\\WH3_abilities_master_v87_2026-11-28.xlsx` | the current master spreadsheet (versioned, newest wins). "
            "Built by `tools\\make_xlsx_v87.py`, verified by `tools\\verify_xlsx_v87.py <v86 md5> <pack md5>` (v87 = v86 + "
            "The Liber Mortis on NEW ally_ground_melee_best, the Numbers table 142 families, 1 card. v86 = v85 + ")
    a = "- ROUND 220 (2026-11-28, SIGN-OFF, TEST PACK INSTALLED: md5 a0283f3e...; workbook v86; tracker 10.97)."
    note = [
        "- ROUND 221 (2026-11-28, SIGN-OFF, TEST PACK INSTALLED: md5 1fd34d99...; workbook v87; tracker 10.98). FIELD (the",
        "  user's campaign battle on the WORKSHOP build, no log): The Liber Mortis 'does not activate when it should'. It",
        "  rode melee_unwavering (Arkhan himself in melee). RULING: 'A, best melee spot'. BUILT: NEW family",
        "  ally_ground_melee_best (142 families, melee_unwavering 277), FOURTH.evaluate_ally_ground_melee_best: the ground",
        "  under our unit in melee (the caster included) within the cast bound (150 m real: 130) whose area (70% of 35 m:",
        "  24 m, edge to edge) holds the most VALUE of our units in melee, FOURTH.MELEE_SPOT_MIN_UNITS 2 or more (Claude's",
        "  number, named to the user), more units on a tie, then the closer. ah_mode 'melee_spot' in the shared heal",
        "  re-check (still in melee, inside the CAST bound). Entry fields aura_real 35, ally_range_real 150, start_armed",
        "  with a comment (the plain start_armed lines stay 42: a pinned count). Arkhan ALONE in melee no longer fires",
        "  it (told to the user). Harness 219: 8,693 / 0, RED on three worlds, the cast trace matches apart from the 3",
        "  probe casts. REBASES: melee_unwavering 278 -> 277 (harness family pins, 0h, two EXP rows, the builder's 4",
        "  gates), ally_range_real fields 80 -> 81 (3 harness pins, 1 builder gate), harness 93's allowed-wording table.",
        "  MOCK: the gap between two allies A and B is answered by the unit LATER in the mod's list (its",
        "  dist_by_target[the other's uid]): give both directions. Own units have no strategic_value in the mock (set it",
        "  on unit_of(W, uid)). The harness must RUN FROM THE PROJECT ROOT (run_h186 reads a relative path). NOT SEEN IN",
        "  GAME. The RELEASE PACK WAS NOT REBUILT (only the release script was regenerated): the pack in the data folder",
        "  is still round 220's (md5 89db1c19...), and whether the user has pressed Update is NOT CONFIRMED. NOT CHECKED:",
        "  the look-alikes the tracker groups with it (Change or Die!, Rot or Die!, Scrying Stone, Shield of the Old",
        "  Ones: morale plus a combat stat, on melee_unwavering). The game's log was not written in the campaign battle,",
        "  so the next battle still starts from byte 1,213,178,998 (re-measure).",
    ]
    s = one(s, a, nl.join(note) + nl + a)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("tracker and CLAUDE.md updated")


if __name__ == "__main__":
    main()
