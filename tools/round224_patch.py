#!/usr/bin/env python3
"""Round 224 (the game patch of 2026-12-08, Steam build 27229048): regenerate the derived tables that the new game
data moved, in the live script and in the reading copy, and add the charge-hold rows of the two abilities that went
from 1 use to 2.

    python tools/round224_patch.py            # report only
    python tools/round224_patch.py --write    # back up both copies to docs/backups/round224/, then write

Each GENERATED block is found by its first and its last line (both constant texts of the generator) and replaced by
the generator's output for the current gamedata/wh3. Nothing else in the files changes."""
import os
import shutil
import subprocess
import sys

ROOT = r"C:\Users\vlady\Desktop\WH3_mod"
sys.path.insert(0, os.path.join(ROOT, "tools"))
import gen_blob_tables as GB  # noqa: E402
import gen_contact_keys as GC  # noqa: E402
import gen_recharge_keys as GR  # noqa: E402
import gen_reload_table as GL  # noqa: E402
import gen_rule_sets as GS  # noqa: E402

SRC = os.path.join(ROOT, r"mod_source\script\battle\mod\zz_test_deadly_onslaught.lua")
ANN = os.path.join(ROOT, r"docs\WH3_auto_ability_annotated.lua")
BAK = os.path.join(ROOT, r"docs\backups\round224")

HOLD_ANCHOR = '\t\t-- ROUND 198: Get Tha Gitz!, 3 uses (recharge_time): the one multi-use key that had no row\n'
HOLD_NEW = ('\t\t-- ROUND 224 (game patch 2026-12-08): 1 use -> 2 uses (recharge_time)\n'
            '\t\t["wh3_dlc23_spell_bound_the_withering"] = 90,\n'
            '\t\t["wh3_dlc23_spell_bound_enfeebling_foe"] = 60,\n')


def swap_block(s, new, label, rep):
    lines = new.rstrip("\n").split("\n")
    first, last = lines[0] + "\n", "\n" + lines[-1] + "\n"
    assert s.count(first) == 1, "%s: the block's first line occurs %d times" % (label, s.count(first))
    i = s.index(first)
    j = s.index(last, i) + len(last)
    old = s[i:j]
    want = new if new.endswith("\n") else new + "\n"
    if old == want:
        rep.append("%-22s unchanged" % label)
        return s
    ol, nl = old.split("\n"), want.split("\n")
    rep.append("%-22s CHANGED (%d -> %d chars, %d line(s) differ)" % (
        label, len(old), len(want), sum(1 for a, b in zip(ol, nl) if a != b) + abs(len(ol) - len(nl))))
    return s[:i] + want + s[j:]


def main():
    write = "--write" in sys.argv
    live = open(SRC, encoding="utf-8", newline="").read()
    keys = GB.keys_in(live)
    blocks = [
        ("reload table", GL.block()),
        ("lock-time table", GR.lua_block(GR.derive())),
        ("blob damage / defence", GB.lua_block_value(GB.damage_table(keys), GB.defence_table())),
        ("blob shot / large", GB.lua_block_large(GB.shot_table(keys), GB.large_def_table())),
        ("rule sets (moulder)", GS.lua_block()),
    ]
    contact = 'FOURTH.CONTACT_TEXT = "%s"\n' % GC.text(GC.derive())
    out = {}
    for path in (SRC, ANN):
        s = open(path, encoding="utf-8", newline="").read()
        rep = []
        for label, new in blocks:
            s = swap_block(s, new, label, rep)
        i = s.index('FOURTH.CONTACT_TEXT = "')
        j = s.index('"\n', i) + 2
        if s[i:j] != contact:
            rep.append("%-22s CHANGED (%d -> %d units)" % ("contact set", s[i:j].count(";") + 1, contact.count(";") + 1))
            s = s[:i] + contact + s[j:]
        else:
            rep.append("%-22s unchanged" % "contact set")
        if HOLD_NEW not in s:
            assert s.count(HOLD_ANCHOR) == 1, "the hold table's anchor line is not there exactly once"
            s = s.replace(HOLD_ANCHOR, HOLD_NEW + HOLD_ANCHOR)
            rep.append("%-22s 2 rows added" % "charge holds")
        else:
            rep.append("%-22s already there" % "charge holds")
        print(os.path.basename(path))
        for r in rep:
            print("   " + r)
        out[path] = s
    if not write:
        print("report only (no file written)")
        return
    os.makedirs(BAK, exist_ok=True)
    for path, name in ((SRC, "pre224_live.lua"), (ANN, "pre224_ann.lua")):
        if not os.path.exists(os.path.join(BAK, name)):
            shutil.copy2(path, os.path.join(BAK, name))
    for path, s in out.items():
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(s)
    print("written, backups in", BAK)
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "gen_reload_table.py"), "--check", SRC])


if __name__ == "__main__":
    main()
