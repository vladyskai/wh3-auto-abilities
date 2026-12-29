"""docs/trigger_tree.html: the decision tree to read, an ability search with its path, the discrepancies, and the trial on SFO and Radious.
Run from the project root: python tools/trigger_tree/make_page.py"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facts as FX
import newmods as NM
import tree as TR

ROOT = "C:/Users/vlady/Desktop/WH3_mod/"
SRC = open(ROOT + "mod_source/script/battle/mod/zz_test_deadly_onslaught.lua", encoding="utf-8").read()


def sentences():
    i = SRC.index("FOURTH.CARD_TIP = {")
    d = dict(re.findall(r'^\t(\w+) = "((?:[^"\\]|\\.)*)"', SRC[i:SRC.index("\n}\n", i)], re.M))
    R = {"{ALLYA}": "a nearby ally", "{FF}": "", "{ANIM}": "", "{WHO}": "everyone stands", "{LS}% ": "10% ", "{HL}% ": "20% ", "{EXEC}% health": "a set health line",
         " of {AREA}+ men": "", " of more than {ADMEN} men": "", "lowest on ammo, at {AMMO}% or less": "lowest on ammo", "{ACN}": "3", "{WLH}": "50"}
    for k, v in d.items():
        for a, c in R.items():
            v = v.replace(a, c)
        v = re.sub(r"[\[\]]", "", v)
        assert "{" not in v, (k, v)
        d[k] = v[6:] if v.startswith("Fires ") else v
    return d


# checked by hand against the tracker and the review documents (2026-12-30); keys are looked up, never typed
FIND = [
    dict(title="Buffs the game lets you put on any ally, but the mod only casts on the caster",
         now="cast on the caster, when the caster is in melee", other="Favour of the Fay and Helping Hand pick an ally",
         why="In October you approved these with the words “cast on self for now (nearest-ally picker later)”. That second step was never built for them. A hero standing behind the line never uses them, although an ally 100 to 200 m away could have the buff.",
         rec="Caster or ally in melee, the more valuable one (the ally rule of round 199, already in the mod).",
         names=["Alchemist's Elixir of Iron Skin", "Alchemist's Elixir of Puissance", "Alchemist's Elixir of Venom", "Bastion's Defenders", "Blood Lust", "Cascading Fire Cloak", "Elixir of Might",
                "Enhanced Skavenbrew", "Flesh to Stone", "Hellish Vigour Upgraded", "Hysterical Frenzy", "Pha's Protection", "Predatory Instincts", "Rune of Thungni", "Scroll of Shielding", "Skavenbrew"]),
    dict(title="Leadership and unbreakable buffs that wait while the unit wavers",
         now="in melee, but not while wavering", other="Stand Your Ground, Hunter's Call and Grombrindal Has No Fear also fire on wavering",
         why="They raise leadership or make units unbreakable, and the current trigger blocks them exactly when a unit starts to waver. The three look-alikes have the same effects and fire when the caster or a nearby ally is in melee or wavering.",
         rec="Caster or nearby ally in melee or wavering. Axe of Men helps only its bearer: in melee, wavering included.",
         names=["Plaguefather's Oration", "Stand or Die!", "The Wintertooth Crown", "Undeath Resurgent", "Axe of Men"]),
    dict(title="35 m damage auras that wait for the caster's own melee",
         now="caster in melee", other="Rod of Corruption, Wail of Malice and Locus of Contagion fire on any enemy in melee within reach",
         why="Same effect, same 35 m reach. The newer three got the better trigger on 20 November, the older three were not revisited.",
         rec="Caster or any enemy within reach in melee.",
         names=["Banner of Hellfire", "The Bane Spear", "The Nordland Runefang"]),
    dict(title="Speed and charge auras that look only at the caster",
         now="caster charging (Locus of Swiftness also in melee)", other="Battle Howl fires when the caster or a nearby ally charges",
         why="They give speed and charge bonus to every ally in 35 to 55 m. A Lord who stands behind the cavalry never fires them. Locus of Swiftness also fires in melee, where neither stat does much. You ruled “charge only” for the first two, so the moment stays: only whose charge counts would change.",
         rec="Caster or nearby ally charging.",
         names=["Apocalyptic Charge", "Ferocious Battle Howl", "Locus of Swiftness"]),
]


def main():
    sen, nodes = sentences(), []
    van, E = FX.load("van"), FX.entries()

    def walk(n):
        if n is None or isinstance(n, str):
            nodes.append([n or "none"])
            return len(nodes) - 1
        i = len(nodes)
        nodes.append(None)
        nodes[i] = [n[0], walk(n[2]), walk(n[3])]
        return i
    walk(TR.TREE)

    def path(f):
        i, out = 0, []
        n = TR.TREE
        while n is not None and not isinstance(n, str):
            y = bool(n[1](f))
            out.append(i)
            n, i = (n[2], nodes[i][1]) if y else (n[3], nodes[i][2])
        return i
    ab, ok = [], 0
    for k in sorted(E, key=lambda k: E[k][1].lower()):
        t, _ = TR.classify(FX.facts(van, k))
        ok += t == E[k][0]
        ab.append([E[k][1], E[k][0], path(FX.facts(van, k))])
    finds = []
    for d in FIND:
        ks = [k for k in E if E[k][1] in d["names"]]
        assert {E[k][1] for k in ks} == set(d["names"]), set(d["names"]) - {E[k][1] for k in ks}
        finds.append(dict(d, n=len(ks)))
    sigs, seen = NM.known()
    new = {}
    for m in ("sfo", "rad"):
        ix, keys = NM.new_keys(m)
        new[m] = []
        for k in keys:
            f, t, p, conf, why = NM.judge(ix, k, sigs, seen)
            new[m].append([k, t, conf, path(f)])
    used = {n[0] for n in nodes if len(n) == 1} | {a[1] for a in ab}
    data = dict(nodes=nodes, ab=ab, sen={t: sen.get(t, t) for t in used}, finds=finds, new=new, ok=ok)
    tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "page.html"), encoding="utf-8").read()
    html = tpl.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
    html = html.replace("@KEYS@", f"{len(ab):,}").replace("@OK@", f"{ok:,}").replace("@PCT@", "%.0f" % (100 * ok / len(ab))).replace("@LEAVES@", str(TR.leaves())).replace("@FN@", str(sum(d["n"] for d in finds)))
    open(ROOT + "docs/trigger_tree.html", "w", encoding="utf-8", newline="\n").write(html)
    print("nodes", len(nodes), "abilities", len(ab), "same", ok, "finds", [(d["n"], d["title"][:40]) for d in finds], {m: len(v) for m, v in new.items()}, "bytes", len(html))


main()
