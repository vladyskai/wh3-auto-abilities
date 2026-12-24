#!/usr/bin/env python3
"""Print classes of the game's shipped UI context documentation as plain text (read-only).
    python cco_doc.py list [regex]        class names
    python cco_doc.py show <Class> ...    the text of each class
Source: gamedata/wh3_docs/documentation/ui/documentation.html (extracted from data.pack by unpack_pfh.py)."""
import html
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "gamedata", "wh3_docs", "documentation", "ui", "documentation.html")


def text(s):
    s = re.sub(r"</(tr|p|div|h\d|li)>|<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"</t[dh]>", " | ", s, flags=re.I)
    s = html.unescape(re.sub(r"<[^>]+>", "", s))
    return "\n".join(re.sub(r"[ \t]+", " ", x).strip() for x in s.splitlines() if x.strip(" |\t"))


def main():
    t = open(SRC, encoding="utf-8", errors="replace").read()
    heads = [(m.start(), re.sub(r"<[^>]+>", "", m.group(0)).strip()) for m in
             re.finditer(r"<h3[^>]*>.*?</h3>", t, re.S | re.I)]
    if sys.argv[1] == "raw":
        print(t[int(sys.argv[2]):int(sys.argv[2]) + int(sys.argv[3])])
        return
    if sys.argv[1] == "list":
        rx = re.compile(sys.argv[2] if len(sys.argv) > 2 else ".", re.I)
        names = [n for _, n in heads if rx.search(n)]
        print(len(names), " ".join(names))
        return
    for want in sys.argv[2:]:
        for i, (pos, name) in enumerate(heads):
            if name.split()[-1:] == [want] or name == want:
                end = heads[i + 1][0] if i + 1 < len(heads) else len(t)
                print("=====", name)
                print(text(t[pos:end]))
                break
        else:
            print("NOT FOUND", want)


if __name__ == "__main__":
    main()
