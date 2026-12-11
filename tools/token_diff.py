#!/usr/bin/env python3
"""Token-level difference between two versions of the mod script (the GENERATED tables are long one-line texts, so a
line diff says nothing).   python tools/token_diff.py <old.lua> <new.lua>
Tokens are split on spaces, ';' and newlines. Prints the tokens only in the old and only in the new file."""
import collections
import re
import sys


def toks(path):
    s = open(path, encoding="utf-8").read()
    return collections.Counter(t for t in re.split(r'[ ;\n"]+', s) if t)


a, b = toks(sys.argv[1]), toks(sys.argv[2])
gone = sorted((a - b).elements())
new = sorted((b - a).elements())
print("only in OLD (%d):" % len(gone))
for t in gone:
    print("   - " + t[:200])
print("only in NEW (%d):" % len(new))
for t in new:
    print("   + " + t[:200])
