#!/usr/bin/env python3
"""Verify docs/WH3_abilities_master_v88_2026-11-29.xlsx (round 222), re-opened from disk, against v87: v87
byte-unchanged; the same 1,802 data rows; Abilities equal except the planned cells of the 9 rows; Cards equal except
the 8 cards and their families, every card equal to the mod's own (harness run); Numbers: 142 family rows equal to the
mod, the totals unchanged, still reconciling; Transforms unchanged; the tracker carries the round; Definitions section
85; one v88 Changelog row with the installed md5.
Usage: verify_xlsx_v88.py <v87 md5> <installed pack md5>"""
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import openpyxl  # noqa: E402

import make_xlsx_v74 as V74  # noqa: E402
import make_xlsx_v88 as M  # noqa: E402

V87_MD5 = sys.argv[1]
PACK_MD5 = sys.argv[2]
good = True


def ok(name, cond):
    global good
    print(("OK   " if cond else "FAIL ") + name)
    good = good and bool(cond)


def rows(path, sheet):
    wb = openpyxl.load_workbook(path, read_only=True)
    out = [list(r) for r in wb[sheet].iter_rows(values_only=True)]
    wb.close()
    return out


ok("v87 byte-unchanged (md5 %s)" % V87_MD5, hashlib.md5(open(M.SRC, "rb").read()).hexdigest() == V87_MD5)
a87, a88 = rows(M.SRC, "Abilities"), rows(M.DST, "Abilities")
ok("the same data-row count as v87 (%d)" % (len(a88) - 1), len(a87) == len(a88) == 1803)
diff = {(i, j): q for i, (x, y) in enumerate(zip(a87, a88), start=1) for j, (p, q) in enumerate(zip(x, y), start=1) if p != q}
want = {}
new_texts = []
for i, (x, y) in enumerate(zip(a87, a88), start=1):
    key = str(y[2]).split(";")[0].strip()
    if key in M.SPOT:
        want[(i, 21)] = M.SPOT_FAMILY
        want[(i, 22)] = M.spot_text(key)
        new_texts.append(M.spot_text(key))
    elif key == M.COD:
        want[(i, 21)] = M.AURA_FAMILY
        want[(i, 22)] = M.COD_TEXT
        new_texts.append(M.COD_TEXT)
    elif key in M.ARM:
        want[(i, 22)] = str(x[21]) + M.arm_sentence(key)
        new_texts.append(M.arm_sentence(key))
ok("Abilities: exactly the planned cells of the 9 rows changed (%d cells)" % len(diff), diff == want and len(want) == 16)
ok("every changed row stays IMPLEMENTED and shows its new trigger text",
   all(a88[i - 1][19] == "IMPLEMENTED" for (i, j) in want)
   and all(str(a88[i - 1][21]).startswith(a88[i - 1][20] + ": ") for (i, j) in want if j == 21))
ok("no semicolon and no em dash in the new texts", all(";" not in t and "\u2014" not in t for t in new_texts))
entries, fc = M.family_counts()
fam = {e["marker"]: e["trigger"] for e in entries}
ok("the mod: 982 entries, 142 families, 6 on the best melee spot, 4 on the aura family, 271 on melee_unwavering",
   len(entries) == 982 and len(fc) == 142 and fc[M.SPOT_FAMILY] == [6, 7] and fc[M.AURA_FAMILY][0] == 4
   and fc[M.OLD_FAMILY][0] == 271)
st = V74.source_types()
tot, exc, inc, n_impl, car, ex = V74.counts(a88[1:], st)
nm87, nm88 = rows(M.SRC, "Numbers"), rows(M.DST, "Numbers")
ok("Numbers still reconcile to the rows (1,802 / 687 / 1,115 / 1,035)",
   [nm88[r - 1][2] for r in range(10, 14)] == [tot, exc, inc, n_impl] and (tot, exc, inc, n_impl) == (1802, 687, 1115, 1035))
famrows = {r[1]: [r[2], r[3]] for r in nm88[43:185] if r[1]}
ok("Numbers: 142 family rows, every one equals the mod, numbered 1 to 142",
   len(famrows) == 142 and all(famrows[f] == fc[f] for f in fc) and set(famrows) == set(fc)
   and [r[0] for r in nm88[43:185]] == list(range(1, 143)))
ok("Numbers: the total row (142 families, 982 entries, 1,035 keys)",
   nm88[185][1] == "TOTAL (142 families)" and nm88[185][2] == 982 and nm88[185][3] == 1035)
ndiff = [i for i, (p, q) in enumerate(zip(nm87, nm88), start=1) if p != q]
moved_rows = sorted(i for i, r in enumerate(nm88, start=1) if 44 <= i <= 185 and r[1] in (M.OLD_FAMILY, M.SPOT_FAMILY, M.AURA_FAMILY))
ok("Numbers: against v87 only the date line, the heading line and the three family rows moved (%s)" % ndiff,
   len(nm87) == len(nm88) and ndiff == sorted([7, 42] + moved_rows))
c87, c88 = rows(M.SRC, "Cards"), rows(M.DST, "Cards")
cards = M.read_cards()
cdiff = sorted(y[0] for x, y in zip(c87, c88) if x != y)
ok("Cards: exactly the 8 cards changed, every card equals the mod's (harness 220 run)",
   len(c87) == len(c88) and cdiff == M.expected_cards() == M.changed_cards()
   and all(r[4] == cards[r[0]] and r[2] == fam[r[0]] for r in c88[1:] if r[0]))
ok("the Mantra's card names the game's rule: %r" % cards["offense_prayer"],
   cards["offense_prayer"] == "Fires in melee unless wavering, or on a more valuable ally in melee; Tiger Warrior allies only")
t87, t88 = rows(M.SRC, "Transforms"), rows(M.DST, "Transforms")
ok("Transforms unchanged", t87 == t88)
trk = open(r"C:\Users\vlady\Desktop\WH3_mod\docs\WH3_ability_tracker.md", encoding="utf-8").read()
ok("the tracker carries the round (section 10.99) and the new statuses",
   "### 10.99 Round 222" in trk and trk.count("`implemented (ally_ground_melee_best, round 222)`") == 6
   and trk.count("`implemented (melee_or_wavering_aura, round 222)`") == 1
   and trk.count("`implemented (in-melee self + ally arm, round 222)`") == 2)
d = rows(M.DST, "Definitions")
ok("Definitions: title v88 and section 85", d[0][0] == "DEFINITIONS - WH3 ability master v88 (2026-11-29)"
   and any(str(r[0]).startswith("85. ROUND 222") for r in d))
h87, h88 = rows(M.SRC, "Changelog"), rows(M.DST, "Changelog")
ok("Changelog: one v88 row with the installed md5", len(h88) == len(h87) + 1 and h88[-1][1] == "v88"
   and PACK_MD5 in h88[-1][2] and "PENDING" not in h88[-1][2] and h88[:-1] == h87)
print("XLSX v88 VERIFY OK" if good else "XLSX v88 VERIFY FAILED")
sys.exit(0 if good else 1)
