#!/usr/bin/env python3
"""How MaxHealthPercentCanReplenish behaves, per unit: first / last / smallest gap to the current health.
usage: analyze_heal_cap.py <log> ..."""
import re, sys, collections
for path in sys.argv[1:]:
    U = collections.OrderedDict(); types = {}
    sess = 0; lastt = 0
    for line in open(path, encoding="utf-8", errors="replace"):
        if "MAP " in line and " id=" in line:
            m = re.search(r"id=(\d+).*?type=(\S+)", line)
            if m: types[m.group(1)] = m.group(2)
        if "CTX_HEAL" not in line: continue
        d = dict(re.findall(r"(\w+)=(\S+)", line))
        t = float(d["t"])
        if t + 5 < lastt: sess += 1
        lastt = t
        try: hp, cap = float(d["hp"]), float(d["can_replenish"])
        except ValueError: continue
        U.setdefault((sess, d["side"], d["id"]), []).append((t, hp, cap, d["men"], d["rate"], d["power"]))
    print("==", path)
    for k, v in U.items():
        live = [x for x in v if x[1] > 0]
        if not live: continue
        caps = []
        for x in v:
            if not caps or caps[-1] != x[2]: caps.append(x[2])
        m = min(live, key=lambda x: x[2] - x[1])
        print(k, types.get(k[2], "?")[:44].ljust(44), "n=%d first hp/cap %.2f/%.2f last %.2f/%.2f minleft %.2f at t=%.0f caps %s men %s" % (len(v), v[0][1], v[0][2], v[-1][1], v[-1][2], m[2]-m[1], m[0], caps[:9], v[0][3]))
