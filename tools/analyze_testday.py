"""Sum up one or more test battles (round 226 or later).
usage: python tools/analyze_testday.py <log> [--from <offset>]     (one log may hold several battles)
Per battle: orders accepted / refused / ordered again soon, abilities used, armed abilities that never fired, early
releases, errors, targets whose live armour differs from the table's, cost."""
import collections
import re
import sys

SRC = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\script\battle\mod\zz_test_deadly_onslaught.lua"
src = open(SRC, encoding="utf-8").read()
tab = {}
for name in ("LARGE_DEF_TEXT", "UNIT_DEF_TEXT"):
    for k, a, hp in re.findall(r"([^;=\"]+)=([\d.]+),([\d.]+)", re.search(name + r' = "([^"]+)"', src).group(1)):
        tab[k] = float(a)
start = int(sys.argv[sys.argv.index("--from") + 1]) if "--from" in sys.argv else 0
battles, cur = [], None


def new():
    return dict(acc=[], rej=[], early=[], noreason=[], err=[], poll=[], npoll=0, own=set(), t=0.0, armdiff=collections.Counter(),
                types=collections.Counter(), abil={}, typ={}, stat={}, on=set())


with open(sys.argv[1], "rb") as fh:
    fh.seek(start)
    pend = None
    for raw in fh:
        ln = raw.decode("utf-8", "replace").replace("[zz_test_deadly_onslaught]", "").strip()
        if ln.startswith("loaded. polling"):
            cur = new()
            battles.append(cur)
        if cur is None:
            continue
        m = re.match(r"(?:CTX_\w+|MAP|WINDS|RAW|RAW_ARMY) t=([\d.]+)", ln)
        if m:
            cur["t"] = float(m.group(1))
        if ln.startswith("MAP t="):
            d = dict(p.split("=", 1) for p in ln.split()[1:] if "=" in p)
            if d.get("id") not in cur["typ"]:
                cur["typ"][d.get("id")] = (d.get("side"), d.get("type"))
        elif ln.startswith("CTX_ABIL"):
            d = dict(p.split("=", 1) for p in ln.split()[1:] if "=" in p)
            if d.get("side") == "P":
                cur["abil"].setdefault((d["id"], d["key"]), []).append(d)
        elif ln.startswith("CTX_STAT"):
            d = dict(p.split("=", 1) for p in ln.split()[1:] if "=" in p)
            if "stat_armour" in d and d["id"] in cur["typ"]:
                k = cur["typ"][d["id"]][1]
                cur["stat"].setdefault((d["side"], d["id"], k), set()).add(float(d["stat_armour"].split("/")[0]))
        elif ln.startswith("AUTO ") and ln.endswith("now ON"):
            cur["on"].add((ln.split()[4].rstrip(":"), ln.split()[1]))
        elif ln.startswith("ATTEMPT"):
            m = re.match(r"ATTEMPT (\S+) '([^']+)' on '([^']+)' ui id (\d+)", ln)
            pend = (m.groups() if m else ("?", "?", "?", "?")) + (ln,)
            m = re.search(r"targeting ([a-z0-9_]+).*?armour (\d+)", ln)
            if m:
                cur["armdiff"][(m.group(1), tab.get(m.group(1)), int(m.group(2)))] += 1
        elif "ACCEPTED" in ln and pend:
            cur["acc"].append((cur["t"],) + pend)
        elif "REJECTED" in ln and pend:
            cur["rej"].append((cur["t"],) + pend + (ln,))
        elif ln.startswith("LIVE: "):
            m = re.search(r"hold it ([\d.]+)s longer", ln)
            (cur["early"] if m else cur["noreason"]).append(float(m.group(1)) if m else ln)
        elif "UNIT ERROR" in ln or "probe failed" in ln or "LINE OF FIRE:" in ln or "attempt to" in ln:
            cur["err"].append(ln[:300])
        elif ln.startswith("PERF 1s"):
            m = re.search(r"poll (\d+)x ([\d.]+) ms.*in polls ([\d.]+)\) \| probe ([\d.]+) ms \(its log ([\d.]+)", ln)
            if m and int(m[1]):
                cur["npoll"] += int(m[1])
                cur["poll"].append(float(m[2]) - float(m[3]) - float(m[4]) + float(m[5]))
allkeys = collections.Counter()
for n, b in enumerate(battles, 1):
    if not b["typ"]:
        continue
    fac = lambda s: collections.Counter((v[1] or "?").split("_")[2] if (v[1] or "").count("_") > 2 else "?" for v in b["typ"].values() if v[0] == s).most_common(1)
    print("\n== battle %d: %s v %s, %d units, clock %.0f counted s" % (n, fac("P"), fac("E"), len(b["typ"]), b["t"]))
    used = collections.Counter(a[1] for a in b["acc"])
    allkeys.update(a[2] for a in b["acc"])
    print("accepted %d (%d abilities), refused %d" % (len(b["acc"]), len(used), len(b["rej"])))
    print("  used:", ", ".join("%s x%d" % x for x in used.most_common()))
    for r in b["rej"]:
        print("  REFUSED t=%.1f %s on %s | %s" % (r[0], r[2], r[3], r[6][:160]))
    last = {}
    for a in b["acc"]:
        k = (a[4], a[2])
        if k in last and a[0] - last[k] < 12:
            print("  AGAIN after %.1f s: %s on %s id %s at t=%.1f" % (a[0] - last[k], a[2], a[3], a[4], a[0]))
        last[k] = a[0]
    print("  early releases %d, counted s: %s" % (len(b["early"]), b["early"]))
    print("  'no' without a reason: %d %s" % (len(b["noreason"]), b["noreason"][:4]))
    print("  errors: %d %s" % (len(b["err"]), b["err"][:3]))
    d = {k: v for k, v in b["armdiff"].items() if k[1] is None or abs(k[1] - k[2]) > 0.6}
    print("  targets by armour (type, table, live) that differ: %s" % (d or "none of %d" % sum(b["armdiff"].values())))
    changed = {k: sorted(v) for k, v in b["stat"].items() if k[2] in tab and any(abs(a - tab[k[2]]) > 0.6 for a in v)}
    print("  units whose live armour left the table's value: %d of %d" % (len(changed), len(b["stat"])),
          "; ".join("%s %s: table %g, live %s" % (k[0], k[2], tab[k[2]], v) for k, v in list(changed.items())[:6]))
    lost, seen = [], 0
    for a in b["acc"]:
        rows = [r for r in b["abil"].get((a[4], a[2]), [])]
        after = [r for r in rows if 0.5 < float(r["t"]) - a[0] < 12]
        before = [r for r in rows if float(r["t"]) <= a[0]]
        if not after:
            continue
        seen += 1
        took = any(float(r["recharge"]) > 0 or r["active"] == "true" or r["winding"] == "true" or r["recharging"] == "true"
                   or (before and float(r["uses"]) < float(before[-1]["uses"])) for r in after)
        if not took:
            lost.append("%s id %s t=%.1f" % (a[1], a[4], a[0]))
    print("  casts checked against the game afterwards: %d, no sign of taking effect: %d %s" % (seen, len(lost), lost))
    fired = {(a[4], a[1]) for a in b["acc"]}
    print("  armed by the button, never fired:", ", ".join(sorted("%s(%s)" % (k[1], k[0]) for k in b["on"] - fired)) or "none")
    if b["poll"]:
        print("  polls %.1f ms per real second, %.1f ms a poll = %.1f ms/s at normal speed (a poll every 0.4 s)" % (
            sum(b["poll"]) / len(b["poll"]), sum(b["poll"]) / b["npoll"], 2.5 * sum(b["poll"]) / b["npoll"]))
print("\nALL: %d different ability keys cast, %d orders accepted, %d refused" % (
    len(allkeys), sum(len(b["acc"]) for b in battles), sum(len(b["rej"]) for b in battles)))
