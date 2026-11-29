#!/usr/bin/env python3
"""Round 222 (2026-11-29, sign-off): the look-alikes of The Liber Mortis.

The user asked for the check ("Yes, check them") and ruled on its result ("Yes, build them" = the recommended
trigger per ability). All eight rode melee_unwavering: the caster himself in melee, cast on himself.

(1) FIVE entries whose 35 m area can be placed on the ground at a distance (target_ground true) move to round 221's
    ally_ground_melee_best: Shield of the Old Ones (150 m), Supreme Shield of the Old Ones (150 m), Gaze of Khaine
    (100 m), Lord of Grand Cathay (100 m), Breath of Hatred (two keys, 100 m). They keep their default (armed).
(2) TWO entries with no ground form (cast on one of our units) get round 199's ally arm (ally_value_arm = true: the
    caster's own trigger, or the most valuable ally in melee inside the cast bound): Staff of Damnation (200 m) and
    Mantra of Righteousness (100 m: the game only lets it target Tiger Warriors, the ally picker honours that).
(3) Change or Die! (no cast range, a 35 m area around the caster) moves to melee_or_wavering_aura.
No code changes: entries only. Backups: docs/backups/round222/pre222_{live,ann}.lua."""
import os
import shutil
import sys

LIVE = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\script\battle\mod\zz_test_deadly_onslaught.lua"
ANN = r"C:\Users\vlady\Desktop\WH3_mod\docs\WH3_auto_ability_annotated.lua"
BK = r"C:\Users\vlady\Desktop\WH3_mod\docs\backups\round222"

# (marker, name, the keys line, cast range)
SPOT = [
    ("shield_of_the_old_ones", "Shield of the Old Ones",
     '\t\tkeys = { "wh2_main_character_abilities_shield_of_the_old_ones" },\n', 150),
    ("supreme_shield_of_the_old_ones", "Supreme Shield of the Old Ones",
     '\t\tkeys = { "wh2_dlc12_character_abilities_supreme_shield_of_the_old_ones" },\n', 150),
    ("gaze_of_khaine", "Gaze of Khaine", '\t\tkeys = { "wh2_dlc10_lord_abilities_gaze_of_khaine" },\n', 100),
    ("lord_of_grand_cathay", "Lord of Grand Cathay", '\t\tkeys = { "wh3_dlc24_lord_abilities_lord_of_grand_cathay" },\n', 100),
    ("breath_of_hatred", "Breath of Hatred",
     '\t\tkeys = { "wh3_dlc23_bound_abilities_breath_of_hatred", "wh3_dlc23_character_abilities_breath_of_hatred" },\n', 100),
]
ARM = [
    ("staff_of_damnation", "Staff of Damnation", '\t\tkeys = { "wh_main_spell_bound_staff_of_damnation" },\n', 200),
    ("offense_prayer", "Mantra of Righteousness", '\t\tkeys = { "wh3_cp1_character_abilities_offense_prayer" },\n', 100),
]


def old_entry(marker, name, keys):
    return ('\t{ marker = "%s", name = "%s", trigger = "melee_unwavering",\n'
            '\t\tbadge = "zz_auto_badge_%s",\n%s\t\tox = 0, oy = 0 },\n' % (marker, name, marker, keys))


def edits():
    out = []
    for marker, name, keys, rng in SPOT:
        out.append((marker, old_entry(marker, name, keys),
                    '\t{ marker = "%s", name = "%s", trigger = "ally_ground_melee_best",\n'
                    '\t\tbadge = "zz_auto_badge_%s",\n%s'
                    '\t\taura_real = 35,\n'
                    '\t\tally_range_real = %d,\n'
                    '\t\tstart_armed = true,   -- ROUND 222: its old family started armed (the best melee spot)\n'
                    '\t\tox = 0, oy = 0 },\n' % (marker, name, marker, keys, rng)))
    for marker, name, keys, rng in ARM:
        out.append((marker, old_entry(marker, name, keys),
                    '\t{ marker = "%s", name = "%s", trigger = "melee_unwavering",\n'
                    '\t\tbadge = "zz_auto_badge_%s",\n%s'
                    '\t\tally_range_real = %d,\n'
                    '\t\tally_value_arm = true,   -- ROUND 222: the ally arm (the most valuable unit in melee)\n'
                    '\t\tox = 0, oy = 0 },\n' % (marker, name, marker, keys, rng)))
    keys = '\t\tkeys = { "wh3_dlc24_character_abilities_change_or_die" },\n'
    out.append(("change_or_die", old_entry("change_or_die", "Change or Die!", keys),
                '\t{ marker = "change_or_die", name = "Change or Die!", trigger = "melee_or_wavering_aura",\n'
                '\t\tbadge = "zz_auto_badge_change_or_die",\n' + keys
                + '\t\taura_real = 35,   -- ROUND 222: the caster or one of ours inside its area in melee or wavering\n'
                '\t\tox = 0, oy = 0 },\n'))
    # the game's ally target rules also bind an entry's ally arm (Mantra of Righteousness: Tiger Warriors only)
    out.append(("atarget",
                "\tability.atarget = FOURTH.CARD_ALLY_FAMILY[ability.trigger] and FOURTH.entry_codes(ability, FOURTH.ATARGET_BY_KEY) or nil\n",
                "\t-- ROUND 222: an entry's ally arm takes the game's ally target rules too (the Mantra: Tiger Warriors only)\n"
                "\tability.atarget = (FOURTH.CARD_ALLY_FAMILY[ability.trigger] or ability.ally_value_arm ~= nil)\n"
                "\t\tand FOURTH.entry_codes(ability, FOURTH.ATARGET_BY_KEY) or nil\n"))
    return out


def patch(path):
    s = open(path, encoding="utf-8", newline="").read()
    assert "ROUND 222" not in s, "already patched: " + path
    for what, a, b in edits():
        assert s.count(a) == 1, (what, s.count(a), path)
        s = s.replace(a, b)
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("patched", path)


def main():
    os.makedirs(BK, exist_ok=True)
    for src, name in ((LIVE, "pre222_live.lua"), (ANN, "pre222_ann.lua")):
        dst = os.path.join(BK, name)
        if not os.path.exists(dst):
            shutil.copy2(src, dst)
        elif "--again" in sys.argv:
            shutil.copy2(dst, src)
    patch(LIVE)
    patch(ANN)


if __name__ == "__main__":
    main()
