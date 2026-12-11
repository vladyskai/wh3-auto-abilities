#!/usr/bin/env python3
"""Field-level drift between two extractions of the game tables (after a game patch).
    python diff_gamedata.py <old dir> <new dir> [--all]
For every TSV present in both: rows added, removed, and changed fields by column name. A row is marked OURS when
any of its cells is an ability key the mod's script names (quoted keys and the keys inside the generated texts).
Without --all only OURS rows are printed in full, the rest is counted."""
import glob
import os
import re
import sys

LIVE = r"C:\Users\vlady\Desktop\WH3_mod\mod_source\script\battle\mod\zz_test_deadly_onslaught.lua"


def mod_keys():
    s = open(LIVE, encoding="utf-8").read()
    return set(re.findall(r"\bwh\d?_[a-z0-9]+_[a-z0-9_]+", s))


def load(path):
    lines = open(path, encoding="utf-8-sig").read().split("\n")
    lines = [l for l in lines if l != ""]
    if not lines:
        return [], {}
    header = lines[0].split("\t")
    body = [l.split("\t") for l in lines[1:] if not l.startswith("#")]
    return header, body


def keyed(header, body):
    # the shortest prefix of columns that is unique
    for n in range(1, len(header) + 1):
        d = {}
        ok = True
        for r in body:
            k = tuple(r[:n])
            if k in d:
                ok = False
                break
            d[k] = r
        if ok:
            return n, d
    return len(header), {tuple(r): r for r in body}


def main():
    old, new = sys.argv[1], sys.argv[2]
    show_all = "--all" in sys.argv
    keys = mod_keys()
    print("mod keys:", len(keys))
    for p in sorted(glob.glob(os.path.join(new, "**", "*.tsv"), recursive=True)):
        rel = os.path.relpath(p, new)
        q = os.path.join(old, rel)
        if not os.path.exists(q):
            print("NEW FILE", rel)
            continue
        ho, bo = load(q)
        hn, bn = load(p)
        if ho != hn:
            print("HEADER CHANGED", rel, [c for c in hn if c not in ho], [c for c in ho if c not in hn])
            continue
        if bo == bn:
            continue
        n = max(keyed(ho, bo)[0], keyed(hn, bn)[0])
        do = {tuple(r[:n]): r for r in bo}
        dn = {tuple(r[:n]): r for r in bn}
        out, other = [], 0
        for k in sorted(set(do) | set(dn)):
            a, b = do.get(k), dn.get(k)
            if a == b:
                continue
            ours = any(c in keys for c in (a or []) + (b or []))
            if a is None:
                line = "  + %s  %s" % (" | ".join(k), "; ".join("%s=%s" % (h, v) for h, v in zip(hn[n:], b[n:]) if v not in ("", "0", "false", "0.0000")))
            elif b is None:
                line = "  - %s" % " | ".join(k)
            else:
                ch = ["%s: %s -> %s" % (h, x, y) for h, x, y in zip(hn, a, b) if x != y]
                line = "  ~ %s  %s" % (" | ".join(k), "; ".join(ch))
            if ours or show_all:
                out.append(("OURS " if ours else "     ") + line[:600])
            else:
                other += 1
        print("== %s: %d changed row(s) shown, %d other" % (rel, len(out), other))
        for l in out:
            print(l)


if __name__ == "__main__":
    main()
