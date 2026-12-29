"""Abilities whose aim and effects are the same but whose triggers differ (independent of the tree)."""
import collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facts as FX
SKIP = {"uses", "recharge", "duration", "windup", "animated", "friends_hit", "enemies_hit", "aims_self", "shot_damage", "ap_share", "shots",
        "phase_damage", "vx_damage", "min_range", "pierces", "central", "self_resist_other", "ally_resist_other"}


def sig(f):
    """aim + effects; sizes only as rough steps"""
    out = []
    for n, v in sorted(f.items()):
        if not v or n[0] == "_" or n in SKIP or n.startswith("not_when:") or n in ("not_on:on_a_platform", "not_on:climbing", "not_on:manning_equipment", "not_on:climbing_manning_eq_on_platform"):
            continue
        if n == "area": v = "35+" if v >= 35 else "small"
        elif n == "cast_range": v = "far" if v > 60 else "near"
        elif n == "max_hit": v = 1 if v == 1 else "many"
        elif n in ("blast_m", "spread_m", "vx_radius", "vx_speed", "vx_turn", "vx_duration"): v = "low" if v < 8 else "high"
        elif v == 1 or n.startswith(("self_", "ally_", "enemy_", "not_")): v = 1
        out.append((n, v))
    return tuple(out)


if __name__ == "__main__":
    ix, E = FX.load("van"), FX.entries()
    g = collections.defaultdict(lambda: collections.defaultdict(set))
    for k in E:
        g[sig(FX.facts(ix, k))][E[k][0]].add(E[k][1])
    n = 0
    for s, d in sorted(g.items(), key=lambda x: -sum(map(len, x[1].values()))):
        if len(d) > 1:
            n += 1
            print("\n#", n, " ".join(a if b == 1 else f"{a}={b}" for a, b in s)[:200])
            for t, names in sorted(d.items(), key=lambda x: -len(x[1])):
                print("   ", t, len(names), ", ".join(sorted(names))[:260])
    print(len(g), "different effect sets,", n, "of them with more than one trigger")
