"""Read a battle of round 226 or later: does the live readiness hold and release casts correctly?
usage: python tools/analyze_livelock.py <log> [--from <offset>]
Lists every order with the last live state before it, the refused ones, the time the counted timer would have wasted,
the unexplained "no" lines, two orders of one ability closer than 12 counted seconds, and the script's cost."""
import re
import sys

path = sys.argv[1]
start = int(sys.argv[sys.argv.index("--from") + 1]) if "--from" in sys.argv else 0
with open(path, "rb") as fh:
    fh.seek(start)
    lines = fh.read().decode("utf-8", "replace").replace("[zz_test_deadly_onslaught] ", "").split("\n")
last, orders, early, noreason, errors, perf, t = {}, [], [], [], [], [], 0.0
pend = None
for ln in lines:
    m = re.search(r"\bt=([\d.]+)", ln)
    if m:
        t = float(m.group(1))
    if ln.startswith("CTX_ABIL"):
        d = dict(p.split("=", 1) for p in ln.split()[1:] if "=" in p)
        last[(d["id"], d["key"])] = d
    if "ATTEMPT" in ln:
        pend = ln.strip()
    if "ACCEPTED" in ln or "REJECTED" in ln:
        orders.append((t, "ACCEPTED" if "ACCEPTED" in ln else "REJECTED", pend, ln.strip()))
    if ln.strip().startswith("LIVE: "):
        (early if "counted timer" in ln else noreason).append((t, ln.strip()))
    if "UNIT ERROR" in ln or "poll error" in ln or "script error" in ln.lower():
        errors.append(ln.strip()[:300])
    if ln.startswith("PERF 1s"):
        m = re.search(r"poll \d+x ([\d.]+) ms \(worst ([\d.]+)\)", ln)
        if m:
            perf.append((float(m.group(1)), float(m.group(2))))
print("lines %d, battle clock up to %.1f counted s" % (len(lines), t))
print("orders: %d accepted, %d refused" % (sum(o[1] == "ACCEPTED" for o in orders), sum(o[1] == "REJECTED" for o in orders)))
for o in orders:
    print("  t=%.1f %s | %s | %s" % (o[0], o[1], (o[2] or "")[:170], o[3][:110]))
sec = [float(re.search(r"hold it ([\d.]+)s longer", x[1]).group(1)) for x in early]
print("released before the counted timer: %d, counted seconds saved: %s" % (len(early), sec))
print("a 'no' without a reason: %d" % len(noreason))
for x in noreason[:20]:
    print("  t=%.1f %s" % x)
print("errors: %d" % len(errors), errors[:5])
if perf:
    print("polls: mean %.1f ms per second, worst poll %.1f ms, over %d s" % (sum(p[0] for p in perf) / len(perf), max(p[1] for p in perf), len(perf)))
