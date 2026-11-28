#!/usr/bin/env python3
"""Build WH3_abilities_master_v87_2026-11-28.xlsx from v86 - round 221 (The Liber Mortis on NEW ally_ground_melee_best,
user ruling 2026-11-28: "A, best melee spot").

(1) Abilities: the row of The Liber Mortis moves from melee_unwavering to ally_ground_melee_best, with its new text.
(2) Numbers: the trigger table re-counted with the new family appended (141 -> 142 rows), the date line, the line
    above the table.
(3) Cards: the one card that changed between the harness-218 and harness-219 runs, and its family.
(4) Definitions: title v87, section 84. Changelog: a v87 row. v1-v86 are never opened for writing."""
import collections
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import openpyxl  # noqa: E402

import build_ability_database as bd  # noqa: E402

SRC = r"C:\Users\vlady\Desktop\WH3_mod\docs\WH3_abilities_master_v86_2026-11-28.xlsx"
DST = r"C:\Users\vlady\Desktop\WH3_mod\docs\WH3_abilities_master_v87_2026-11-28.xlsx"
REL = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261128_liber_harness219"
RUN = REL + r"\h219_run1.txt"
OLD_RUN = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\releases\20261128_placed_harness218\h218_run1.txt"
KEY = "wh2_dlc09_lord_abilities_the_liber_mortis"
MARKER = "the_liber_mortis"
NEW_FAMILY = "ally_ground_melee_best"
TEXT = ("ally_ground_melee_best: the ground under the unit of ours in melee (the caster included) within 130 m "
        "(max(70%, real - 20) of the game's 150 m) whose 24 m area (70% of its 35 m effect range) holds the most live "
        "value of our units in melee, at least 2 units in melee under it (the chosen unit counts). More units on a "
        "value tie, then the closer spot. A routing unit never counts. Cast in the GROUND form at that unit's "
        "position. Pre-cast re-check: the chosen unit still alive, still in melee, still inside 130 m. +40% physical "
        "resistance and +8 leadership for 15 s, 3 uses, 90 s recharge (one use per recharge period). ROUND 221 (user "
        "2026-11-28, after a campaign battle: 'I think this ability does not activate when it should', ruling 'A, "
        "best melee spot'. The minimum of 2 units is Claude's number, named to the user). Before: melee_unwavering "
        "(Arkhan himself in melee, cast on himself). Starts armed (its old family did). Not seen in game.")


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


def main():
    assert not os.path.exists(DST), DST
    entries, fc = family_counts()
    assert len(entries) == 982 and len(fc) == 142 and fc[NEW_FAMILY] == [1, 1], (len(entries), len(fc))
    assert {k: e["trigger"] for e in entries for k in e["keys"]}[KEY] == NEW_FAMILY
    cards = read_cards()
    moved = changed_cards()
    assert len(cards) == 982 and moved == [MARKER], (len(cards), moved)
    shutil.copy2(SRC, DST)
    wb = openpyxl.load_workbook(DST)
    ws = wb["Abilities"]
    hit = 0
    for r in range(2, ws.max_row + 1):
        if str(ws.cell(row=r, column=3).value).split(";")[0].strip() == KEY:
            assert ws.cell(row=r, column=20).value == "IMPLEMENTED" and ws.cell(row=r, column=21).value == "melee_unwavering"
            ws.cell(row=r, column=21).value = NEW_FAMILY
            ws.cell(row=r, column=22).value = TEXT
            hit += 1
    assert hit == 1, hit
    cs = wb["Cards"]
    done = 0
    for r in range(2, cs.max_row + 1):
        m = cs.cell(row=r, column=1).value
        if m == MARKER:
            assert cs.cell(row=r, column=3).value == "melee_unwavering"
            cs.cell(row=r, column=3).value = NEW_FAMILY
            cs.cell(row=r, column=5).value = cards[m]
            done += 1
        else:
            assert m is None or cs.cell(row=r, column=5).value == cards[m], m   # no other card may have moved
    assert done == 1, done
    n = wb["Numbers"]
    assert n.cell(row=185, column=2).value == "TOTAL (141 families)"
    n.insert_rows(185, amount=1)
    n.cell(row=185, column=2).value = NEW_FAMILY
    for r in range(44, 186):
        n.cell(row=r, column=1).value = r - 43
        fam = n.cell(row=r, column=2).value
        assert fam in fc, fam
        n.cell(row=r, column=3).value = fc[fam][0]
        n.cell(row=r, column=4).value = fc[fam][1]
    assert len({n.cell(row=r, column=2).value for r in range(44, 186)}) == 142
    assert n.cell(row=186, column=2).value == "TOTAL (141 families)"
    n.cell(row=186, column=2).value = "TOTAL (142 families)"
    n.cell(row=186, column=3).value = sum(n.cell(row=r, column=3).value for r in range(44, 186))
    n.cell(row=186, column=4).value = sum(n.cell(row=r, column=4).value for r in range(44, 186))
    assert (n.cell(row=186, column=3).value, n.cell(row=186, column=4).value) == (982, 1035)
    assert n.cell(row=188, column=1).value == "Bombardment set (COMPLETE - round 108)"
    assert str(n.cell(row=42, column=1).value).startswith("Trigger families after round 210")
    n.cell(row=42, column=1).value = (
        "Trigger families after round 221 - re-counted from the mod's own ABILITIES table: 142 families (all in use) / "
        "982 entries / 1,035 keys. Round 221: The Liber Mortis on NEW ally_ground_melee_best (melee_unwavering 278 -> 277).")
    assert "v86 - ROUND 220" in str(n.cell(row=7, column=1).value)
    n.cell(row=7, column=1).value = (
        "Date: 2026-11-28     Rule in force since: 2026-10-18     Inventory: 1,802 active abilities     "
        "(v87 - ROUND 221: The Liber Mortis fires on the best melee spot. 1,035 rows / 1,035 keys implemented, 80 not "
        "implemented among the included (all decided by the user), 0 open. The mod: 982 entries / 1,035 keys / 142 "
        "trigger families, all 142 in use.)")
    d = wb["Definitions"]
    assert d.cell(row=1, column=1).value.startswith("DEFINITIONS - WH3 ability master v86")
    d.cell(row=1, column=1).value = "DEFINITIONS - WH3 ability master v87 (2026-11-28)"
    base = d.max_row + 2
    sec = [("84. ROUND 221 - THE LIBER MORTIS ON THE BEST MELEE SPOT (v87)", None),
           ("FIELD", "The user after a campaign battle (the Workshop build, which writes no log): 'I think this ability "
            "does not activate when it should'. The entry rode melee_unwavering: Arkhan himself in melee, cast on "
            "himself. Arkhan is a spellcaster who normally stays behind the line, and the game lets the 35 m area be "
            "placed anywhere within 150 m."),
           ("NEW FAMILY", "ally_ground_melee_best (user: 'A, best melee spot'): the ground under our unit in melee, the "
            "caster included, inside the cast bound whose area (70% of the effect range) holds the most live value of "
            "our units in melee, 2 units or more. More units on a value tie, then the closer spot. Routing units "
            "never count. The 2 is Claude's number, named to the user."),
           ("CONSEQUENCE", "Arkhan fighting alone no longer fires it: one unit in melee is below the minimum.")]
    for i, (a, b) in enumerate(sec):
        d.cell(row=base + i, column=1).value = a
        if b is not None:
            d.cell(row=base + i, column=2).value = b
    ch = wb["Changelog"]
    r = ch.max_row + 1
    ch.cell(row=r, column=1).value = "2026-11-28"
    ch.cell(row=r, column=2).value = "v87"
    ch.cell(row=r, column=3).value = (
        "ROUND 221. The Liber Mortis on NEW ally_ground_melee_best (142 families). 1 row, 1 card. SHIPPED: installed "
        "pack md5 %s. Harness 219 full suite %s checks / 0 failures."
        % (os.environ.get("WH3_PACK_MD5", "PENDING"), os.environ.get("WH3_CHECKS", "PENDING")))
    ch.cell(row=r, column=4).value = "user ruling 2026-11-28. xlsx v87 supersedes v86. v1-v86 byte-unchanged."
    wb.save(DST)
    print("wrote", DST)


if __name__ == "__main__":
    main()
