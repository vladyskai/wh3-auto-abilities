"""How well can a decision tree learn our triggers from the game's facts alone? (first measurement)"""
import collections, sys
sys.path.insert(0, "C:/Users/vlady/Desktop/WH3_mod/tools/trigger_tree")
import facts as FX
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import GroupKFold, KFold
ix = FX.load("van"); E = FX.entries()
F = {k: FX.facts(ix, k) for k in E}
keys = sorted(E)
# look-alikes (same facts apart from cost numbers) must not sit on both sides of the split
IGN = {"recharge", "uses", "phase_damage", "vx_damage", "shot_damage", "animated"}
sig = {k: str(sorted((n, v) for n, v in F[k].items() if v and n not in IGN and n[0] != "_")) for k in keys}
names = sorted({n for f in F.values() for n, v in f.items() if v and n[0] != "_"})
types = sorted({F[k]["_type"] for k in keys})
X = np.array([[F[k].get(n, 0) for n in names] + [F[k]["_type"] == t for t in types] for k in keys], float)
allnames = names + types
y = np.array([E[k][0] for k in keys]); g = np.array([hash(sig[k]) for k in keys])
print("keys", len(keys), "different fact rows", len(set(g)), "families", len(set(y)))
# the ceiling: keys with the same facts but another trigger can never be told apart
by = collections.defaultdict(collections.Counter)
for k in keys: by[sig[k]][E[k][0]] += 1
print("ceiling (same facts -> one answer):", sum(c.most_common(1)[0][1] for c in by.values()) / len(keys))
for leaf in (1, 2, 4):
    for depth in (None, 12, 8):
        ok = 0
        for tr, te in GroupKFold(10).split(X, y, g):
            m = DecisionTreeClassifier(random_state=0, min_samples_leaf=leaf, max_depth=depth).fit(X[tr], y[tr]); ok += (m.predict(X[te]) == y[te]).sum()
        m = DecisionTreeClassifier(random_state=0, min_samples_leaf=leaf, max_depth=depth).fit(X, y)
        print("leaf", leaf, "depth", depth, "unseen %.3f" % (ok / len(y)), "seen %.3f" % m.score(X, y), "leaves", m.get_n_leaves())
