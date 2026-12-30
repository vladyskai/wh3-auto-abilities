#!/usr/bin/env python3
"""Every ability entry of the mod whose phases heal, with everything else those phases do (game tables only)."""
import csv, re, collections
R = "C:/Users/vlady/Desktop/WH3_mod/"
G = R + "gamedata/wh3/"
def tab(n):
    rows = list(csv.reader(open(G + n, encoding="utf-8"), delimiter="\t"))
    return [dict(zip(rows[0], r)) for r in rows[1:] if r and not r[0].startswith("#")]
ph = {r["id"]: r for r in tab("phases.tsv")}
print("phase columns ok", "heal_amount" in next(iter(ph.values())))
import glob
import sys
sys.path.insert(0, R + "tools/trigger_tree")
import facts
ix = facts.load("van")
src = open(R + "mod_source/script/battle/mod/zz_test_deadly_onslaught.lua", encoding="utf-8").read()
a = src.index("local ABILITIES")
body = src[a:src.index("\n}\n", a)]
for m in re.finditer(r'\{ marker = "([^"]+)", name = "([^"]*)", trigger = "([^"]+)"(.*?)(?=\n\t\{ marker = |\Z)', body, re.S):
    mk, name, trig, rest = m.groups()
    keys = [k for k in re.findall(r'"([a-z0-9_&A-Z]+)"', rest) if k in ix["usa"]]
    out = []
    for k in keys:
        bits, heals = [], False
        for j in ix["pj"].get(k, []):
            p = ix["ph"].get(j["phase"])
            if not p: continue
            h = float(p.get("heal_amount") or 0)
            if h > 0: heals = True
            bits.append("heal=%s x%ss/%ss res=%s dmg=%s barrier=%s" % (p.get("heal_amount"), p.get("duration"), p.get("hp_change_frequency"), p.get("resurrect"), p.get("damage_amount"), p.get("barrier_heal_amount")))
            bits += ["%s%s%s" % (s["stat"], s.get("how"), s.get("value")) for s in ix["st"].get(j["phase"], [])]
            bits += ["attr:" + s["attribute"] for s in ix["at"].get(j["phase"], [])]
        if heals: out.append((k, bits))
    if out:
        print("%-34s %-28s %s" % (mk, trig, name))
        seen = set()
        for k, b in out:
            t = " | ".join(b)
            if t in seen: continue
            seen.add(t); print("      ", k, "::", t[:260])
