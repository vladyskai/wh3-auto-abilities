#!/usr/bin/env python3
"""Run a round builder's CONTENT gates without RPFM, without packing and without installing.
    uv run --with lupa --with websockets python tools/offline_gates.py <build_and_installNNN.py>
Use after a game patch: it shows EVERY gate the new game data breaks, not only the first one. Each top-level
statement of the builder runs on its own, a failing one is reported and the run goes on. The RPFM steps (new
pack, add files, save, install) are skipped: the pack's script is read from the source file instead."""
import ast
import sys

path = sys.argv[1]
src = open(path, encoding="utf-8").read()
tree = ast.parse(src)
lines = src.split("\n")

SKIP_TOKENS = ("Client(WS_URL)", "step(", "c.send(", "shutil.copy2(OUT_PACK", "os.remove(OUT_PACK)", "container[",
               "in_pack_paths == expected", "ok_all", "GAME_PACK")
g = {"__name__": "__offline__", "__file__": path}
fails = []
ran = skipped = 0
for node in tree.body:
    text = "\n".join(lines[node.lineno - 1:node.end_lineno])
    if "GetPackedFileRawData" in text and "main_raw" in text:
        exec("main_raw = open(FILES[0][0], 'rb').read()", g)
        continue
    if not isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.Import, ast.ImportFrom)) and any(t in text for t in SKIP_TOKENS):
        skipped += 1
        continue
    code = compile(ast.Module(body=[node], type_ignores=[]), path, "exec")
    try:
        exec(code, g)
        ran += 1
    except BaseException as e:  # noqa: BLE001 (a gate may call sys.exit)
        fails.append((node.lineno, type(e).__name__, str(e)[:700]))
    if node.lineno < 500 and "in_pack_paths" not in g:
        g["in_pack_paths"] = []
print("\n==== OFFLINE GATES: %d statements run, %d skipped (RPFM / install), %d FAILED" % (ran, skipped, len(fails)))
for ln, kind, msg in fails:
    print("line %d  %s: %s" % (ln, kind, msg))
