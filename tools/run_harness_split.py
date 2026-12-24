#!/usr/bin/env python3
"""Run a full harness as parallel parts: every run_hNNN() section runs in exactly one part, the sections that always
run (before the runner's calls) run in every part and are counted once.
    uv run --with lupa python tools/run_harness_split.py <harness.lua> <scratch dir> [parts=4]
Run it from the project root. Part N's full output goes to <scratch dir>/split_N.txt."""
import os
import re
import subprocess
import sys
import time

src_path, scratch = sys.argv[1], sys.argv[2]
parts = int(sys.argv[3]) if len(sys.argv) > 3 else 4
runner = os.path.join(os.path.dirname(os.path.abspath(__file__)), "run_harness.py")
src = open(src_path, encoding="utf-8").read()
anchor = "\n-- THE RUNNER. The air-drop sections always run;"
head, tail = src.split(anchor)
calls = re.findall(r"\n(run_h\d+)\(\)(?=\n)", tail)
assert len(calls) == len(set(calls)) and len(calls) > parts, calls


def part_text(keep):
    out = re.sub(r"\n(run_h\d+)\(\)(?=\n)", lambda m: m.group(0) if m.group(1) in keep else "", tail)
    return head + anchor + out


# part 0 = the always-run sections alone (their count is subtracted from the others)
# (sections up to 118 check that the earlier ones ran first: they stay together, in order, in part 1)
early = [c for c in calls if int(c[5:]) <= 118]
late = [c for c in calls if int(c[5:]) > 118]
sets = [set(), set(early)] + [set() for _ in range(parts - 1)]
for i, c in enumerate(late):
    sets[1 + (i + 1) % parts].add(c)
assert set().union(*sets) == set(calls)
t0 = time.time()
procs = []
for i, keep in enumerate(sets):
    p = os.path.join(scratch, "split_%d.lua" % i)
    open(p, "w", encoding="utf-8", newline="\n").write(part_text(keep))
    log = open(os.path.join(scratch, "split_%d.txt" % i), "w", encoding="utf-8")
    procs.append((i, subprocess.Popen([sys.executable, runner, p], stdout=log, stderr=subprocess.STDOUT), log))
res, bad = {}, 0
for i, p, log in procs:
    p.wait()
    log.close()
    txt = open(log.name, encoding="utf-8", errors="replace").read()
    m = re.findall(r"checks: (\d+), failures: (\d+)", txt)
    ok = p.returncode == 0 and "HARNESS OK - all checks passed" in txt
    res[i] = (int(m[-1][0]), int(m[-1][1])) if m else None
    print("part %d: %d sections, %s, exit %s%s" % (i, len(sets[i]), res[i], p.returncode, "" if ok else "  NOT OK"))
    if not ok:
        bad += 1
        for ln in [x for x in txt.split("\n") if re.match(r"\s*(FAIL|XX|BAD)", x)][:20] or txt.split("\n")[-12:]:
            print("     ", ln[:400])
if all(res.values()):
    base = res[0][0]
    print("TOTAL: %d checks (%d always-run + the %d sections), %d failures, %.0f s" % (
        base + sum(res[i][0] - base for i in range(1, parts + 1)), base, len(calls), sum(r[1] for r in res.values()), time.time() - t0))
print("SPLIT RUN OK" if bad == 0 else "SPLIT RUN: %d PART(S) NOT OK" % bad)
sys.exit(1 if bad else 0)
