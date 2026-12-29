# mkcustom.py <faction> <file.json> [--write]: write exactly this army. json: [[unit, how many, [items]], ...], the first is the general
import sys, json
from cov import *
fac, spec = sys.argv[1], json.load(open(sys.argv[2]))
abil, land, item, perm = model("van")
def A(u): return [a for a in dict.fromkeys(abil.get(land[u]["land_unit"], []))]
army = []
for u, n, its in spec:
    assert u in perm[fac], (u, "not in this faction's custom battle list")
    for i in range(n):
        army.append((u, 0 if army else 1, [(0, a) for a in A(u)] + [(2, x) for x in its]))
assert len(army) <= 40, len(army)
b = dump({"ver": 8, "faction": fac, "mode": "classic", "flag": 1, "units": [{"key": f"{u}:{fac}:{g}", "raw": bytes(15), "items": i, "mount": "none"}
    for u, g, i in army], "tail": b"\0" * 8 + b"\1"}); assert dump(parse(b)) == b
print(fac, len(army), "units, cost", sum(int(land[u]["multiplayer_cost"]) for u, *_ in army))
if "--write" in sys.argv:
    open(f"C:/Users/vlady/AppData/Roaming/The Creative Assembly/Warhammer3/army_setups/last_setup_for_{fac}_classic_large.army_setup", "wb").write(b); print("written")
