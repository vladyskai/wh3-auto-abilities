"""Run the tree on the abilities of SFO or Radious that the mod does not know (not passive, not on the army bar, not a right-hand-bar spell or rune)."""
import collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facts as FX
import tree as TR
import twins as TW


def new_keys(name):
    ix, van, E = FX.load(name), FX.load("van"), FX.entries()
    out = []
    for k, a in ix["usa"].items():
        if k in E or k in van["usa"] or a["passive"] == "true" or k in ix["army"]:
            continue
        out.append(k)
    return ix, sorted(out)


def judge(ix, k, sigs, seen):
    f = FX.facts(ix, k)
    t, path = TR.classify(f)
    tw = sigs.get(TW.sig(f))
    n = seen.get(t, (0, 0))
    fell = t == "melee_unwavering" and not any(yes for _, yes in path[-6:]) and not (TR.fights(f) or TR.harms_life(f) or TR.weak_att(f) or TR.weak_def(f) or f.get("vx_damage"))
    if tw and len(tw) == 1:
        c = "high" if t in tw else "check"
        return f, t, path, c, f"same effects as {sum(tw.values())} known abilities on {next(iter(tw))}"
    if fell:
        return f, t, path, "low", "nothing in its facts points at melee: it only fell through every question"
    if n[1] and n[0] / n[1] >= 0.9 and n[1] >= 5:
        return f, t, path, "medium", f"the tree is right on {n[0]} of {n[1]} known abilities here"
    return f, t, path, "low", f"the tree is right on {n[0]} of {n[1]} known abilities here"


def known():
    van, E = FX.load("van"), FX.entries()
    sigs, seen = collections.defaultdict(collections.Counter), {}
    ok, al = collections.Counter(), collections.Counter()
    for k in E:
        f = FX.facts(van, k)
        sigs[TW.sig(f)][E[k][0]] += 1
        t, _ = TR.classify(f)
        al[t] += 1
        ok[t] += t == E[k][0]
    return sigs, {t: (ok[t], al[t]) for t in al}


if __name__ == "__main__":
    sigs, seen = known()
    for name in sys.argv[1:] or ("sfo", "rad"):
        ix, keys = new_keys(name)
        print("##", name, len(keys), collections.Counter(ix["ua"].get(k, {}).get("source_type") for k in keys))
        c = collections.Counter()
        for k in keys:
            f, t, p, conf, why = judge(ix, k, sigs, seen)
            c[conf] += 1
            eff = " ".join(n if v == 1 else f"{n}={v:g}" for n, v in sorted(f.items()) if v and n[0] != "_" and n not in TW.SKIP)
            print(conf, "|", k, "|", f["_source"], "|", t, "|", eff[:150])
        print(name, dict(c))
