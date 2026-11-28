#!/usr/bin/env python3
"""Verify docs/WH3_abilities_master_v87_2026-11-28.xlsx (round 221), re-opened from disk, against v86: v86
byte-unchanged; the same 1,802 data rows; Abilities equal except the two planned cells of The Liber Mortis; Cards equal
except its card and family, every card equal to the mod's own (harness run); Numbers: one family row more, every
family row equal to the mod, the totals unchanged, still reconciling; Transforms unchanged; the tracker carries the
round; Definitions section 84; one v87 Changelog row with the installed md5.
Usage: verify_xlsx_v87.py <v86 md5> <installed pack md5>"""
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import openpyxl  # noqa: E402

import make_xlsx_v74 as V74  # noqa: E402
import make_xlsx_v87 as M  # noqa: E402

V86_MD5 = sys.argv[1]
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


ok("v86 byte-unchanged (md5 %s)" % V86_MD5, hashlib.md5(open(M.SRC, "rb").read()).hexdigest() == V86_MD5)
a86, a87 = rows(M.SRC, "Abilities"), rows(M.DST, "Abilities")
ok("the same data-row count as v86 (%d)" % (len(a87) - 1), len(a86) == len(a87) == 1803)
diff = {(i, j): q for i, (x, y) in enumerate(zip(a86, a87), start=1) for j, (p, q) in enumerate(zip(x, y), start=1) if p != q}
by = {str(x[2]).split(";")[0].strip(): (i, x) for i, x in enumerate(a87, start=1)}
r_lm, row_lm = by[M.KEY]
ok("Abilities: exactly the two cells of The Liber Mortis changed (%d)" % len(diff),
   diff == {(r_lm, 21): M.NEW_FAMILY, (r_lm, 22): M.TEXT})
ok("The Liber Mortis shows its new trigger text and stays IMPLEMENTED",
   row_lm[19] == "IMPLEMENTED" and row_lm[20] == M.NEW_FAMILY and str(row_lm[21]).startswith("ally_ground_melee_best: the ground under"))
ok("no semicolon and no em dash in the new text", ";" not in M.TEXT and "\u2014" not in M.TEXT)
entries, fc = M.family_counts()
fam = {e["marker"]: e["trigger"] for e in entries}
ok("the mod: 982 entries, 142 families, The Liber Mortis alone on the new one",
   len(entries) == 982 and len(fc) == 142 and fc[M.NEW_FAMILY] == [1, 1] and fam[M.MARKER] == M.NEW_FAMILY
   and fc["melee_unwavering"][0] == 277)
st = V74.source_types()
tot, exc, inc, n_impl, car, ex = V74.counts(a87[1:], st)
nm86, nm87 = rows(M.SRC, "Numbers"), rows(M.DST, "Numbers")
ok("Numbers still reconcile to the rows (1,802 / 687 / 1,115 / 1,035)",
   [nm87[r - 1][2] for r in range(10, 14)] == [tot, exc, inc, n_impl] and (tot, exc, inc, n_impl) == (1802, 687, 1115, 1035))
famrows = {r[1]: [r[2], r[3]] for r in nm87[43:185] if r[1]}
ok("Numbers: 142 family rows, every one equals the mod, numbered 1 to 142",
   len(famrows) == 142 and all(famrows[f] == fc[f] for f in fc) and set(famrows) == set(fc)
   and [r[0] for r in nm87[43:185]] == list(range(1, 143)))
ok("Numbers: the total row (142 families, 982 entries, 1,035 keys)",
   nm87[185][1] == "TOTAL (142 families)" and nm87[185][2] == 982 and nm87[185][3] == 1035)
# apart from the inserted row, the date line, the table's heading line, the two changed family rows and the total row,
# the sheet equals v86's
same = nm87[:184] + nm87[185:]
ndiff = [i for i, (p, q) in enumerate(zip(nm86, same), start=1) if p != q]
ok("Numbers: against v86 only the date line, the heading line, melee_unwavering and the total row moved (%s)" % ndiff,
   len(nm86) + 1 == len(nm87) and ndiff == [7, 42, 44, 185] and nm87[184][1] == M.NEW_FAMILY)
c86, c87 = rows(M.SRC, "Cards"), rows(M.DST, "Cards")
cards = M.read_cards()
cdiff = sorted(y[0] for x, y in zip(c86, c87) if x != y)
ok("Cards: exactly the card of The Liber Mortis changed, every card equals the mod's (harness 219 run)",
   len(c86) == len(c87) and cdiff == [M.MARKER] == M.changed_cards()
   and all(r[4] == cards[r[0]] and r[2] == fam[r[0]] for r in c87[1:] if r[0]))
ok("its card: %r" % cards[M.MARKER],
   cards[M.MARKER] == "Fires where two or more of your units fight in melee, the most valuable group first")
t86, t87 = rows(M.SRC, "Transforms"), rows(M.DST, "Transforms")
ok("Transforms unchanged", t86 == t87)
trk = open(r"C:\Users\vlady\Desktop\WH3_mod\docs\WH3_ability_tracker.md", encoding="utf-8").read()
ok("the tracker carries the round (section 10.98) and the ability's new status",
   "### 10.98 Round 221" in trk and "`implemented (ally_ground_melee_best, round 221)`" in trk)
d = rows(M.DST, "Definitions")
ok("Definitions: title v87 and section 84", d[0][0] == "DEFINITIONS - WH3 ability master v87 (2026-11-28)"
   and any(str(r[0]).startswith("84. ROUND 221") for r in d))
h86, h87 = rows(M.SRC, "Changelog"), rows(M.DST, "Changelog")
ok("Changelog: one v87 row with the installed md5", len(h87) == len(h86) + 1 and h87[-1][1] == "v87"
   and PACK_MD5 in h87[-1][2] and "PENDING" not in h87[-1][2] and h87[:-1] == h86)
print("XLSX v87 VERIFY OK" if good else "XLSX v87 VERIFY FAILED")
sys.exit(0 if good else 1)
