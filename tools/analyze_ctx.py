"""Read the CTX_ lines of the round-225 context probe (live stats and live ability state).
usage: python tools/analyze_ctx.py --from <byte offset> [<log>]
Prints: the clock check (recharge seconds per counted second), every accepted cast with the live state just before and
after it, the states that said "cannot cast" without a recharge, and which stats moved."""
import collections, re, sys

DEF = r"C:\Program Files (x86)\Steam\steamapps\common\Total War WARHAMMER III\zz_test_deadly_onslaught_log.txt"
args = sys.argv[1:]
off = 0
if "--from" in args:
    i = args.index("--from"); off = int(args[i + 1]); del args[i:i + 2]
path = args[0] if args else DEF
f = open(path, "rb"); f.seek(off)
lines = f.read().decode("utf-8", "replace").splitlines()
print("lines", len(lines), "bytes", f.tell() - off)

abil = {}            # (id, key) -> last state dict
now = 0.0
rate = collections.Counter()
casts = []
blocked = collections.Counter()
stats, moved, units = {}, collections.Counter(), collections.defaultdict(set)
costs = []
pend = None
for ln in lines:
    ln = ln.replace("[zz_test_deadly_onslaught] ", "").strip()
    m = re.search(r"\bt=(\d+\.?\d*)", ln)
    if m and ln.startswith("CTX_"): now = float(m.group(1))
    if ln.startswith("CTX_ABIL"):
        d = dict(p.split("=", 1) for p in ln.split()[1:] if "=" in p)
        k = (d["id"], d["key"]); old = abil.get(k); d["_t"] = now
        if old and float(d["recharge"]) > 0 and float(old["recharge"]) > float(d["recharge"]) and now > old["_t"]:
            rate[round((float(old["recharge"]) - float(d["recharge"])) / (now - old["_t"]), 2)] += 1
        if d["side"] == "P" and d["can"] == "false" and d["recharging"] == "false" and d["active"] == "false" and d["uses"] != "0":
            blocked[(d["key"], d["state"], "uses=" + d["uses"], "enabled=" + d["enabled"])] += 1
        abil[k] = d
        for c in casts:
            if c["k"] == k and c["after"] is None: c["after"] = d
    elif ln.startswith("ATTEMPT"):
        m = re.search(r"'([^']+)' on '[^']+' ui id (\d+)", ln)
        if m: pend = {"k": (m.group(2), m.group(1)), "t": now, "before": abil.get((m.group(2), m.group(1))), "after": None, "res": "?"}
        if pend: casts.append(pend)
    elif ln.startswith("CTX_STAT"):
        d = dict(p.split("=", 1) for p in ln.split()[1:] if "=" in p)
        i = d["side"] + d["id"]
        for k, v in d.items():
            if "/" in v:
                if i in stats and stats[i].get(k) not in (None, v):
                    moved[(d["side"], k)] += 1; units[(d["side"], k)].add(i)
        stats[i] = d
    elif ln.startswith("CTX_COST"): costs.append(ln)
    elif pend is not None and re.search(r"accepted|refus|FIRED|cooldown", ln, re.I):
        if pend["res"] == "?": pend["res"] = ln[:110]
def st(d):
    return "none" if d is None else "can=%s api=%s uses=%s recharge=%s windup=%s active=%s @%.1f" % (
        d["can"], d["api"], d["uses"], d["recharge"], d["windup"], d["active"], d["_t"])
print("\nCLOCK: game seconds per counted second:", rate.most_common(6))
print("\nCASTS", len(casts))
for c in casts:
    print(" t=%.1f id=%s %s\n    before %s\n    after  %s\n    %s" % (c["t"], c["k"][0], c["k"][1], st(c["before"]), st(c["after"]), c["res"]))
print("\nOURS, cannot cast, no recharge, not active, uses left:")
for k, n in blocked.most_common(40): print("  ", n, k)
print("\nSTATS THAT MOVED (side, stat): changes, units")
for k, n in moved.most_common(): print("  ", k, n, len(units[k]))
print("\n" + "\n".join(costs[-3:]))
