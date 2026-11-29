#!/usr/bin/env python3
"""Build WH3_abilities_master_v88_2026-11-29.xlsx from v87 - round 222 (the look-alikes of The Liber Mortis, user
2026-11-29: "Yes, check them", then "Yes, build them").

(1) Abilities: 6 rows (5 entries) move from melee_unwavering to ally_ground_melee_best, Change or Die! moves to
    melee_or_wavering_aura, Staff of Damnation and Mantra of Righteousness keep melee_unwavering and gain the ally arm
    sentence.
(2) Numbers: the trigger table re-counted (still 142 families), the date line, the line above the table.
(3) Cards: the eight cards that changed between the harness-219 and harness-220 runs, and their families.
(4) Definitions: title v88, section 85. Changelog: a v88 row. v1-v87 are never opened for writing."""
import collections
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import openpyxl  # noqa: E402

import build_ability_database as bd  # noqa: E402

SRC = r"C:\Users\vlady\Desktop\WH3_mod\docs\WH3_abilities_master_v87_2026-11-28.xlsx"
DST = r"C:\Users\vlady\Desktop\WH3_mod\docs\WH3_abilities_master_v88_2026-11-29.xlsx"
REL = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261129_lookalikes_harness220"
RUN = REL + r"\h220_run1.txt"
OLD_RUN = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261128_liber_harness219\h219_run1.txt"
SPOT_FAMILY = "ally_ground_melee_best"
AURA_FAMILY = "melee_or_wavering_aura"
OLD_FAMILY = "melee_unwavering"
# key -> (marker, real cast range, the bound by the range rule, the effect in plain words)
SPOT = {
    "wh2_main_character_abilities_shield_of_the_old_ones":
        ("shield_of_the_old_ones", 150, 130, "+20% ward save and +8 leadership for 17 s, 90 s recharge"),
    "wh2_dlc12_character_abilities_supreme_shield_of_the_old_ones":
        ("supreme_shield_of_the_old_ones", 150, 130, "+40% ward save for 18 s, 120 s recharge"),
    "wh2_dlc10_lord_abilities_gaze_of_khaine":
        ("gaze_of_khaine", 100, 80, "+24 melee attack, +25% weapon damage and +8 leadership for 28 s, 3 uses, 90 s recharge"),
    "wh3_dlc24_lord_abilities_lord_of_grand_cathay":
        ("lord_of_grand_cathay", 100, 80, "+40 melee defence and +20% physical resistance for 16 s, 120 s recharge"),
    "wh3_dlc23_bound_abilities_breath_of_hatred":
        ("breath_of_hatred", 100, 80, "+24 melee attack for 31 s, 3 uses, 90 s recharge"),
    "wh3_dlc23_character_abilities_breath_of_hatred":
        ("breath_of_hatred", 100, 80, "+24 melee attack for 31 s, 3 uses, 90 s recharge"),
}
ARM = {
    "wh_main_spell_bound_staff_of_damnation": ("staff_of_damnation", 200, 180, ""),
    "wh3_cp1_character_abilities_offense_prayer":
        ("offense_prayer", 100, 80, " The game only lets it target Tiger Warriors, so the ally must be one (the GENERATED tiger set)."),
}
COD = "wh3_dlc24_character_abilities_change_or_die"
COD_MARKER = "change_or_die"


def spot_text(key):
    marker, real, bound, effect = SPOT[key]
    armed = ("Starts on M: the game gives it the rampage attribute, a risky entry never starts armed (round 167)."
             if marker == "gaze_of_khaine" else "Starts armed (its old family did).")
    return ("ally_ground_melee_best: the ground under the unit of ours in melee (the caster included) within %d m "
            "(max(70%%, real - 20) of the game's %d m) whose 24 m area (70%% of its 35 m effect range) holds the most live "
            "value of our units in melee, at least 2 units in melee under it (the chosen unit counts). More units on a "
            "value tie, then the closer spot. A routing unit never counts. Cast in the GROUND form at that unit's "
            "position. Pre-cast re-check: the chosen unit still alive, still in melee, still inside %d m. %s. ROUND 222 "
            "(user 2026-11-29: 'Yes, check them' on the look-alikes of The Liber Mortis, then 'Yes, build them'). "
            "Before: melee_unwavering (the caster himself in melee, cast on himself). A caster fighting alone no "
            "longer fires it. %s Not seen in game." % (bound, real, bound, effect, armed))


def arm_sentence(key):
    marker, real, bound, extra = ARM[key]
    return (" ALLY ARM (ROUND 222, user 2026-11-29: 'Yes, build them'): besides the caster's own trigger, the most "
            "valuable unit of ours in melee within %d m (max(70%%, real - 20) of the game's %d m) is taken when the "
            "caster does not qualify or is worth less, and the cast goes on that unit (round 199's rule).%s Not seen "
            "in game." % (bound, real, extra))


COD_TEXT = ("melee_or_wavering_aura: not routing. The caster in melee or wavering fires at once. Otherwise the closest "
            "unit of ours (alive, not routing) that is in melee or wavering within 24 m (70% of the ability's 35 m "
            "effect range, the game gives it no cast range) fires it. Cast on the caster, the area is centred on him. "
            "+20% ward save and +16 leadership for 22 s, 90 s recharge. ROUND 222 (user 2026-11-29: 'Yes, check them' "
            "on the look-alikes of The Liber Mortis, then 'Yes, build them'). Before: melee_unwavering (the caster "
            "himself in melee). Starts armed (the family does). Not seen in game.")


def read_cards(path=RUN):
    cards = {}
    for line in open(path, encoding="utf-8"):
        if line.startswith("CARD "):
            m, c = line[5:].rstrip("\n").split(": ", 1)
            cards[m] = c
    return cards


def changed_cards():
    old, new = read_cards(OLD_RUN), read_cards(RUN)
    assert set(old) == set(new)
    return sorted(m for m in new if new[m] != old[m])


def family_counts():
    entries, _, _ = bd.mod_entries()
    fc = collections.defaultdict(lambda: [0, 0])
    for e in entries:
        fc[e["trigger"]][0] += 1
        fc[e["trigger"]][1] += len(e["keys"])
    return entries, fc


def expected_cards():
    return sorted({v[0] for v in SPOT.values()} | {v[0] for v in ARM.values()} | {COD_MARKER})


def main():
    assert not os.path.exists(DST), DST
    entries, fc = family_counts()
    assert len(entries) == 982 and len(fc) == 142 and fc[SPOT_FAMILY] == [6, 7] and fc[AURA_FAMILY][0] == 4 \
        and fc[OLD_FAMILY][0] == 271, (len(entries), len(fc), fc[SPOT_FAMILY], fc[AURA_FAMILY], fc[OLD_FAMILY])
    fam = {k: e["trigger"] for e in entries for k in e["keys"]}
    assert all(fam[k] == SPOT_FAMILY for k in SPOT) and all(fam[k] == OLD_FAMILY for k in ARM) and fam[COD] == AURA_FAMILY
    cards = read_cards()
    moved = changed_cards()
    assert len(cards) == 982 and moved == expected_cards(), (len(cards), moved)
    shutil.copy2(SRC, DST)
    wb = openpyxl.load_workbook(DST)
    ws = wb["Abilities"]
    hit = 0
    for r in range(2, ws.max_row + 1):
        key = str(ws.cell(row=r, column=3).value).split(";")[0].strip()
        if key in SPOT or key in ARM or key == COD:
            assert ws.cell(row=r, column=20).value == "IMPLEMENTED" and ws.cell(row=r, column=21).value == OLD_FAMILY, key
            if key in SPOT:
                ws.cell(row=r, column=21).value = SPOT_FAMILY
                ws.cell(row=r, column=22).value = spot_text(key)
            elif key == COD:
                ws.cell(row=r, column=21).value = AURA_FAMILY
                ws.cell(row=r, column=22).value = COD_TEXT
            else:
                ws.cell(row=r, column=22).value = str(ws.cell(row=r, column=22).value) + arm_sentence(key)
            hit += 1
    assert hit == 9, hit
    mfam = {e["marker"]: e["trigger"] for e in entries}
    cs = wb["Cards"]
    done = 0
    for r in range(2, cs.max_row + 1):
        m = cs.cell(row=r, column=1).value
        if m in moved:
            cs.cell(row=r, column=3).value = mfam[m]
            cs.cell(row=r, column=5).value = cards[m]
            done += 1
        else:
            assert m is None or cs.cell(row=r, column=5).value == cards[m], m   # no other card may have moved
    assert done == 8, done
    n = wb["Numbers"]
    assert n.cell(row=186, column=2).value == "TOTAL (142 families)"
    for r in range(44, 186):
        f = n.cell(row=r, column=2).value
        assert f in fc, f
        n.cell(row=r, column=3).value = fc[f][0]
        n.cell(row=r, column=4).value = fc[f][1]
    assert len({n.cell(row=r, column=2).value for r in range(44, 186)}) == 142
    n.cell(row=186, column=3).value = sum(n.cell(row=r, column=3).value for r in range(44, 186))
    n.cell(row=186, column=4).value = sum(n.cell(row=r, column=4).value for r in range(44, 186))
    assert (n.cell(row=186, column=3).value, n.cell(row=186, column=4).value) == (982, 1035)
    assert str(n.cell(row=42, column=1).value).startswith("Trigger families after round 221")
    n.cell(row=42, column=1).value = (
        "Trigger families after round 222 - re-counted from the mod's own ABILITIES table: 142 families (all in use) / "
        "982 entries / 1,035 keys. Round 222: five entries (6 keys) from melee_unwavering to ally_ground_melee_best, "
        "Change or Die! to melee_or_wavering_aura (melee_unwavering 277 -> 271).")
    assert "v87 - ROUND 221" in str(n.cell(row=7, column=1).value)
    n.cell(row=7, column=1).value = (
        "Date: 2026-11-29     Rule in force since: 2026-10-18     Inventory: 1,802 active abilities     "
        "(v88 - ROUND 222: the look-alikes of The Liber Mortis. 1,035 rows / 1,035 keys implemented, 80 not "
        "implemented among the included (all decided by the user), 0 open. The mod: 982 entries / 1,035 keys / 142 "
        "trigger families, all 142 in use.)")
    d = wb["Definitions"]
    assert d.cell(row=1, column=1).value.startswith("DEFINITIONS - WH3 ability master v87")
    d.cell(row=1, column=1).value = "DEFINITIONS - WH3 ability master v88 (2026-11-29)"
    base = d.max_row + 2
    sec = [("85. ROUND 222 - THE LOOK-ALIKES OF THE LIBER MORTIS (v88)", None),
           ("CHECK", "The user asked for a check of the abilities the tracker groups with The Liber Mortis. All rode "
            "melee_unwavering (the caster himself in melee, cast on himself) although the game lets most of them be "
            "cast at a distance. Rot or Die! (effect range 0 but 6 affected friendly units in the game's row) and "
            "Scrying Stone (self only) were left as they are."),
           ("BEST MELEE SPOT", "Shield of the Old Ones, Supreme Shield of the Old Ones, Gaze of Khaine, Lord of Grand "
            "Cathay and Breath of Hatred (a 35 m area placed on the ground within 100 or 150 m) ride round 221's "
            "ally_ground_melee_best. A caster fighting alone no longer fires them."),
           ("ALLY ARM", "Staff of Damnation and Mantra of Righteousness have no ground form. They keep melee_unwavering "
            "for the caster and gain round 199's ally arm (the most valuable unit of ours in melee inside the cast "
            "bound). The game's ally target rules now bind an ally arm too: the Mantra only takes Tiger Warriors."),
           ("AURA", "Change or Die! has no cast range, its 35 m area sits on the caster: melee_or_wavering_aura.")]
    for i, (a, b) in enumerate(sec):
        d.cell(row=base + i, column=1).value = a
        if b is not None:
            d.cell(row=base + i, column=2).value = b
    ch = wb["Changelog"]
    r = ch.max_row + 1
    ch.cell(row=r, column=1).value = "2026-11-29"
    ch.cell(row=r, column=2).value = "v88"
    ch.cell(row=r, column=3).value = (
        "ROUND 222. The look-alikes of The Liber Mortis: 6 rows on ally_ground_melee_best, Change or Die! on "
        "melee_or_wavering_aura, the ally arm on Staff of Damnation and Mantra of Righteousness. 9 rows, 8 cards. "
        "SHIPPED: installed pack md5 %s. Harness 220 full suite %s checks / 0 failures."
        % (os.environ.get("WH3_PACK_MD5", "PENDING"), os.environ.get("WH3_CHECKS", "PENDING")))
    ch.cell(row=r, column=4).value = "user ruling 2026-11-29. xlsx v88 supersedes v87. v1-v87 byte-unchanged."
    wb.save(DST)
    print("wrote", DST)


if __name__ == "__main__":
    main()
