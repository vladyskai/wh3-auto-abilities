"""Compare the live reads of a battle log (CTX_ lines) with the mod's generated tables and its counted firing flag.
usage: python tools/analyze_ctx_tables.py <log>
1. the first live armour / speed of every unit against UNIT_DEF_TEXT / LARGE_DEF_TEXT (the table of the live script)
2. IsFiringMissiles (seen every 2 s) against the first drop of the ammunition"""
import collections, re, sys

SRC = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\script\battle\mod\zz_test_deadly_onslaught.lua"
src = open(SRC, encoding="utf-8").read()
tab = {}
for name in ("LARGE_DEF_TEXT", "UNIT_DEF_TEXT"):
    for k, a, hp in re.findall(r"([^;=\"]+)=([\d.]+),([\d.]+)", re.search(name + r' = "([^"]+)"', src).group(1)):
        tab[k] = (float(a), float(hp))
typ, first, hp0, men0 = {}, {}, {}, {}
fire_on, ammo, drops = {}, {}, {}
for ln in open(sys.argv[1], encoding="utf-8", errors="replace"):
    ln = ln.replace("[zz_test_deadly_onslaught] ", "").strip()
    if ln.startswith("MAP t="):
        d = dict(p.split("=", 1) for p in ln.split()[1:] if "=" in p)
        if "type" in d: typ[d["id"]] = d["type"]
    elif ln.startswith("CTX_STAT") or ln.startswith("CTX_LIVE"):
        d = dict(p.split("=", 1) for p in ln.split()[1:] if "=" in p)
        i, t = d["id"], float(d["t"])
        if "stat_armour" in d and i not in first: first[i] = float(d["stat_armour"].split("/")[0])
        if "stat_ammo" in d:
            a = float(d["stat_ammo"].split("/")[0])
            if i in ammo and a < ammo[i] and i not in drops: drops[i] = t
            ammo[i] = a
        if d.get("IsFiringMissiles") == "true" and i not in fire_on: fire_on[i] = t
same = diff = none = 0
for i, a in sorted(first.items()):
    k = typ.get(i)
    if k not in tab: none += 1; print("  no table row:", i, k, "live armour", a); continue
    if abs(tab[k][0] - a) < 0.6: same += 1
    else: diff += 1; print("  DIFFERENT:", i, k, "table", tab[k][0], "live", a)
print("armour at the start: %d equal, %d different, %d without a table row" % (same, diff, none))
lead = sorted(round(drops[i] - fire_on[i], 2) for i in drops if i in fire_on)
print("first ammunition drop minus first IsFiringMissiles (counted s, both seen every 2 s):", lead)
print("shot without the flag ever seen before the drop:", [typ.get(i) for i in drops if i not in fire_on or fire_on[i] > drops[i]])
