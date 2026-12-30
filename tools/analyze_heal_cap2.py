#!/usr/bin/env python3
"""For units at or below 75% health: the healing left (cap - health), and how much the LIVING soldiers are missing."""
import re, sys
rows = []
for path in sys.argv[1:]:
    for line in open(path, encoding="utf-8", errors="replace"):
        if "CTX_HEAL" not in line: continue
        d = dict(re.findall(r"(\w+)=(\S+)", line))
        try: hp, cap, val, mx = (float(d[k]) for k in ("hp", "can_replenish", "value", "max"))
        except (KeyError, ValueError): continue
        a, b = (int(x) for x in d["men"].split("/"))
        if 0 < hp <= 0.75 and a > 0:
            rows.append((cap - hp, max(0, mx / b * a - val) / mx, b, d["side"], d["id"], d["t"], hp, cap, a, path[-24:]))
for name, sel in (("single", [r for r in rows if r[2] == 1]), ("many", [r for r in rows if r[2] > 1])):
    print(name, len(sel)); 
    if not sel: continue
    print("  least left:", ["%.2f hp %.2f cap %.2f %s/%s t=%s %s" % (r[0], r[6], r[7], r[8], r[2], r[5], r[9]) for r in sorted(sel)[:4]])
    s = sorted(r[1] for r in sel)
    print("  wounds of the living, share of max health: median %.2f, p10 %.2f, below 2%%: %.0f%%" % (s[len(s)//2], s[len(s)//10], 100 * sum(x < .02 for x in s) / len(s)))
