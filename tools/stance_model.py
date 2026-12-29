"""Which stance is better in a one-against-one fight? The combat model (power 1.35 law) with the game's base stats.
Side X kills at rate chance to hit / (hits to kill x seconds per swing). A stance changes ln(rate X / rate Y). Nothing here is built into the mod."""
import csv, math, sys
from functools import lru_cache
G = "C:/Users/vlady/Desktop/WH3_mod/gamedata/wh3/"
def tab(n, k):
    return {r[k]: r for r in csv.DictReader(open(G + n, encoding="utf-8", errors="replace"), delimiter="\t")}
LU, MU, MW = tab("land_units.tsv", "key"), tab("main_units.tsv", "unit"), tab("melee_weapons.tsv", "key")
AR, BE = tab("unit_armour_types.tsv", "key"), tab("battle_entities.tsv", "key")
num = lambda x: float(x or 0)

def unit(lk):
    u, w = LU[lk], MW[LU[lk]["primary_melee_weapon"]]
    hp = num(u["bonus_hit_points"]) + num(BE[u["man_entity"]]["hit_points"]) if u["man_entity"] in BE else num(u["bonus_hit_points"])
    return dict(key=lk, ma=num(u["melee_attack"]), md=num(u["melee_defence"]), base=num(w["damage"]), ap=num(w["ap_damage"]), inf=num(w["bonus_v_infantry"]),
                large=num(w["bonus_v_large"]), t=num(w["melee_attack_interval"]) or 4, ar=num(AR[u["armour"]]["armour_value"]), hp=hp,
                phys=num(u["damage_mod_physical"]), all=num(u["damage_mod_all"]), cat=u["category"], cls=u["class"], big=(u["category"] not in ("inf_melee", "inf_ranged")))

@lru_cache(None)
def hits(base, ap, ar, res, hp):
    """average number of hits to kill, armour roll between half and all of the armour value"""
    rolls = [max(0, 1 - r / 100) for r in range(int(ar / 2), int(ar) + 1)]
    d = [max(1, round(base * r * (1 - res)) + round(ap * (1 - res))) for r in rolls]
    hp = int(round(hp)); scale = max(1, hp // 400)          # coarse steps for monsters
    d = [max(1, round(x / scale)) for x in d]; n = max(1, math.ceil(hp / scale)); E = [0.0] * (n + 1); q = 1 / len(d)
    for h in range(1, n + 1):
        E[h] = 1 + q * sum(E[h - x] for x in d if h > x)
    return E[n]

def rate(x, y):
    p = min(90, max(8, 35 + x["ma"] + (x["large"] if y["big"] else x["inf"]) - y["md"])) / 100
    b = x["large"] if y["big"] else x["inf"]
    tot = x["base"] + x["ap"]; base, ap = x["base"] + b * x["base"] / tot, x["ap"] + b * x["ap"] / tot
    return p / (hits(round(base), round(ap), y["ar"], min(90, y["phys"] + y["all"]) / 100, y["hp"]) * x["t"]), p

def stance(u, ma=0, md=0, mult=1, dbase=0, dap=0, ar=0, res=0, inf=0):
    v = dict(u); v["ma"] = max(0, u["ma"] + ma); v["md"] = max(0, u["md"] + md); v["base"] = u["base"] * mult + dbase; v["ap"] = max(0, u["ap"] * mult + dap)
    v["ar"] += ar; v["all"] += res; v["inf"] += inf
    return v

def gain(u, s, e):
    """ln change of (our rate / their rate) when u takes the stance"""
    v = stance(u, **s)
    return math.log(rate(v, e)[0] / rate(u, e)[0]) - math.log(rate(e, v)[0] / rate(e, u)[0])

ST = {"Storm of Blades": dict(ma=24, md=-24), "The Shadow's Coil": dict(ma=-24, md=24), "Whirling Death": dict(dbase=25, dap=-10),
      "Immovable Bulwark": dict(ma=-24, md=24), "Unstoppable Choppas": dict(mult=1.5, md=-24),
      "Daggerdance": dict(ar=40, res=25, inf=-15, mult=.75), "Dance of Destruction": dict(ma=24, md=-24, mult=1.25), "Praise of Slaanesh": dict(ma=-36, md=36)}
OWN = {"wh_dlc05_wef_inf_wardancers_0": ["The Shadow's Coil"], "wh_dlc05_wef_inf_wardancers_1": ["Storm of Blades"], "wh_pro04_wef_inf_wardancers_ror_0": ["Storm of Blades", "The Shadow's Coil"],
       "wh2_dlc16_wef_inf_bladesingers_0": ["Whirling Death", "The Shadow's Coil"], "wh_main_grn_inf_black_orcs": ["Unstoppable Choppas"],
       "wh3_dlc26_grn_inf_black_orcs_shield": ["Immovable Bulwark"], "wh_dlc06_grn_inf_krimson_killerz_0": ["Unstoppable Choppas", "Immovable Bulwark"],
       "wh3_dlc27_sla_cha_dechala": ["Daggerdance", "Dance of Destruction", "Praise of Slaanesh"]}
if __name__ == "__main__":
    foes = {}
    for m in MU.values():
        lk = m["land_unit"]
        if lk in LU and num(m["num_men"]) > 1 and num(m["multiplayer_cost"]) > 0 and LU[lk]["primary_melee_weapon"] in MW and "_qb_" not in lk and "summon" not in lk and "_boss" not in lk:
            foes[lk] = unit(lk)
    print(len(foes), "enemy units with more than one soldier")
    for k, ss in OWN.items():
        u = unit(k); print("\n" + k, "MA", u["ma"], "MD", u["md"], "damage %g+%g" % (u["base"], u["ap"]), "armour", u["ar"])
        G_ = {s: [gain(u, ST[s], e) for e in foes.values()] for s in ss}
        for s, g in G_.items():
            better = [x for x in g if x > 0.05]; worse = [x for x in g if x < -0.05]; so = lambda x: 100 * (math.exp(x / 1.35) - 1)
            print("  %-20s better against %3.0f%%, worse against %3.0f%%, median when better %+.0f%% soldiers, when worse %+.0f%% soldiers" % (
                s, 100 * len(better) / len(g), 100 * len(worse) / len(g), so(sorted(better)[len(better) // 2]) if better else 0, so(sorted(worse)[len(worse) // 2]) if worse else 0))
            # simple rule check for the symmetric stances: is my hit chance lower than theirs?
            if s in ("Storm of Blades", "The Shadow's Coil", "Immovable Bulwark"):
                sign = 1 if s == "Storm of Blades" else -1
                ok = sum((x > 0) == (sign * (rate(e, u)[1] - rate(u, e)[1]) > 0) for x, e in zip(g, foes.values()) if abs(x) > .05); n = sum(abs(x) > .05 for x in g)
                print("      the simple rule 'who hits more often' agrees with the model in %d of %d" % (ok, n))
        best = {}
        for i in range(len(foes)):
            b = max([("none", 0)] + [(s, G_[s][i]) for s in ss], key=lambda x: x[1]); best[b[0]] = best.get(b[0], 0) + 1
        print("  best choice:", {a: "%.0f%%" % (100 * n / len(foes)) for a, n in best.items()})
        for e in ("wh_main_vmp_inf_zombie", "wh_main_emp_inf_swordsmen", "wh2_main_hef_inf_swordmasters_of_hoeth_0", "wh_main_chs_inf_chosen_0", "wh_main_emp_cav_reiksguard"):
            if e in foes:
                print("    v %-44s hit %.0f%% / is hit %.0f%%  " % (e, 100 * rate(u, foes[e])[1], 100 * rate(foes[e], u)[1]), {s: "%+.0f%%" % (100 * (math.exp(gain(u, ST[s], foes[e]) / 1.35) - 1)) for s in ss})
    # how good is each way of deciding? average over all foes, in extra soldiers left compared with never using a stance
    print("\nAVERAGE GAIN PER WAY OF DECIDING (soldiers left, against never using a stance; every foe counts once)")
    so = lambda x: 100 * (math.exp(x / 1.35) - 1)
    for k, ss in OWN.items():
        u = unit(k); tot = {"always the first": 0, "hit chances": 0, "model": 0}; worst = {a: 0 for a in tot}
        for e in foes.values():
            g = {s: gain(u, ST[s], e) for s in ss}; g["none"] = 0
            ours, theirs = rate(u, e)[1], rate(e, u)[1]
            attack = [s for s in ss if ST[s].get("ma", 0) > 0 or ST[s].get("mult", 1) > 1]; guard = [s for s in ss if ST[s].get("md", 0) > 0]
            # guard when they hit more often than we lose by guarding: compare what each side's hit chance becomes
            p = lambda s: math.log(rate(stance(u, **ST[s]), e)[1] / ours) - math.log(rate(e, stance(u, **ST[s]))[1] / theirs)
            c = {"always the first": ss[0], "hit chances": max(["none"] + attack + guard, key=lambda s: 0.05 if s == "none" else p(s) + (math.log(ST[s].get("mult", 1)))), "model": max(g, key=lambda s: g[s] - (0 if s == "none" else 0.05))}
            for a, s in c.items():
                tot[a] += g[s]; worst[a] = min(worst[a], g[s])
        n = len(foes)
        print("  %-36s" % k, {a: "%+.0f%% (worst %+.0f%%)" % (so(v / n), so(worst[a])) for a, v in tot.items()})
