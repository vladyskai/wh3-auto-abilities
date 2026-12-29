"""One row of facts per ability key, from the game's tables only (nothing from the mod's decisions).
load(name) -> tables of 'van', 'sfo' or 'rad' laid over the game's; facts(T, key) -> dict of features."""
import collections
import json
import re

ROOT = "C:/Users/vlady/Desktop/WH3_mod"
TABS = None
KEYS = {"unit_special_abilities": ("key",), "special_ability_phases": ("id",), "unit_abilities": ("key",),
        "battle_vortexs": ("vortex_key",), "projectiles": ("key",), "projectiles_explosions": ("key",),
        "projectile_bombardments": ("bombardment_key",),
        "special_ability_phase_stat_effects": ("phase", "stat"), "special_ability_phase_attribute_effects": ("attribute", "phase"),
        "special_ability_to_special_ability_phase_junctions": ("order", "special_ability", "phase")}
STAT = {"stat_melee_attack": "melee_attack", "stat_melee_defence": "melee_defence", "stat_melee_damage_base": "weapon_damage",
        "stat_melee_damage_ap": "weapon_damage", "stat_melee_damage_mult": "weapon_damage", "stat_melee_damage_ap_mult": "weapon_damage",
        "stat_damage_reflection": "reflect", "stat_bonus_vs_large": "bonus_large", "stat_bonus_vs_infantry": "bonus_infantry",
        "stat_charge_bonus": "charge_bonus", "stat_armour": "armour", "stat_morale": "leadership",
        "scalar_speed": "speed", "stat_speed": "speed", "scalar_charge_speed": "speed", "scalar_flying_speed": "speed",
        "scalar_flying_charge_speed": "speed", "scalar_entity_acceleration_modifier": "speed", "scalar_entity_deceleration_modifier": "speed",
        "stat_reloading": "reload", "stat_accuracy": "accuracy", "scalar_missile_range": "missile_range",
        "scalar_missile_damage_base": "missile_damage", "scalar_missile_damage_ap": "missile_damage",
        "scalar_missile_explosion_damage_base": "missile_damage", "scalar_missile_explosion_damage_ap": "missile_damage"}


def load(name):
    global TABS
    if TABS is None:
        TABS = json.load(open(ROOT + "/gamedata/triggertree/tabs.json"))
    T = {}
    for full in TABS["van"]:
        t = full[:-7]
        files = dict(TABS["van"][full])
        order = sorted(files)
        if name != "van":
            for p in TABS[name].get(full, {}):
                files[p] = TABS[name][full][p]
            # the mod's own files win over the game's (they are read last here)
            order = [p for p in files if p not in TABS[name].get(full, {})] + sorted(TABS[name].get(full, {}), reverse=True)
        rows = [dict(zip(files[p][0], r)) for p in order for r in files[p][1]]
        if t in KEYS:
            d = {}
            for r in rows:
                d[tuple(r[k] for k in KEYS[t])] = r
            rows = list(d.values())
        T[t] = rows
    ix = {"usa": {r["key"]: r for r in T["unit_special_abilities"]}, "ph": {r["id"]: r for r in T["special_ability_phases"]},
          "ua": {r["key"]: r for r in T["unit_abilities"]}, "vx": {r["vortex_key"]: r for r in T["battle_vortexs"]},
          "prj": {r["key"]: r for r in T["projectiles"]}, "exp": {r["key"]: r for r in T["projectiles_explosions"]},
          "bmb": {r["bombardment_key"]: r for r in T["projectile_bombardments"]},
          "army": {r.get("unit_special_ability") or r.get("special_ability") or r.get("ability") or r.get("key")
                   for r in T["army_special_abilities"]}}
    for nm, t, k in (("pj", "special_ability_to_special_ability_phase_junctions", "special_ability"),
                     ("st", "special_ability_phase_stat_effects", "phase"), ("at", "special_ability_phase_attribute_effects", "phase")):
        d = collections.defaultdict(list)
        for r in T[t]:
            d[r[k]].append(r)
        ix[nm] = d
    for nm, t in (("tf", "special_ability_to_invalid_target_flags"), ("uf", "special_ability_to_invalid_usage_flags")):
        d = collections.defaultdict(set)
        for r in T[t]:
            v = r.get("invalid_target") or r.get("invalid_usage_flag")
            d[r["special_ability"]].add(v)
        ix[nm] = d
    return ix


def num(v, d=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


def phase_effect(ix, pid, side, f, seen=()):
    """what one phase does to <side> ('self', 'ally', 'enemy')"""
    p = ix["ph"].get(pid)
    if p is None or pid in seen:
        return
    pre = side + "_"
    if num(p["damage_amount"]) > 0:
        f[pre + "damage"] = 1
        f["phase_damage"] = max(f.get("phase_damage", 0), num(p["damage_amount"]))
        n = num(p["max_damaged_entities"])
        if n > 0:
            f["max_hit"] = max(f.get("max_hit", 0), n)
    if num(p["heal_amount"]) > 0:
        f[pre + "heal"] = 1
    if num(p.get("barrier_heal_amount")) > 0:
        f[pre + "barrier"] = 1
    if p["resurrect"] == "true":
        f[pre + "resurrect"] = 1
    if p.get("replenish_ammo") not in (None, "", "0", "0.0000", "false"):
        f[pre + "ammo"] = 1
    v = num(p["fatigue_change_ratio"])
    if v:
        f[pre + ("tires" if v > 0 else "restores_vigour")] = 1
    v = num(p["ability_recharge_change"])
    if v:
        f[pre + "recharge_change"] = 1
    if num(p["mana_regen_mod"]) or num(p["mana_max_depletion_mod"]):
        f["winds"] = 1
    if p["cant_move"] == "true":
        f[pre + "root"] = 1
    if num(p["execute_ratio"]) > 0:
        f["execute"] = 1
    if p["spreading"] not in ("", None, "0", "false", "0.0000"):
        f["spreads"] = 1
    if p["imbue_magical"] == "true" or p["imbue_ignition"] not in ("", "0", "0.0000", "false") or p["imbue_contact"]:
        f[pre + "imbue"] = 1
    for r in ix["st"].get(pid, ()):
        s = STAT.get(r["stat"])
        if s is None:
            s = "resist" if "resist" in r["stat"] or "ward" in r["stat"] else re.sub(r"^(stat|scalar)_", "", r["stat"])
        v = num(r["value"])
        up = v > 1 if r["how"] in ("mult", "multiply") else v > 0
        if v == (1 if r["how"] in ("mult", "multiply") else 0):
            continue
        f[pre + s + ("_up" if up else "_down")] = 1
        if s == "resist" and up:
            f[pre + ("resist_missile" if "missile" in r["stat"] else "resist_other")] = 1
    for r in ix["at"].get(pid, ()):
        f[pre + "attr_" + r["attribute"] + ("" if r["attribute_type"] == "positive" else "_removed")] = 1


def facts(ix, key):
    a = ix["usa"].get(key)
    if a is None:
        return None
    f = collections.defaultdict(float)
    b = lambda c: 1 if a[c] == "true" else 0
    f["aims_ally"], f["aims_enemy"], f["aims_ground"], f["aims_self"] = b("target_friends"), b("target_enemies"), b("target_ground"), b("target_self")
    f["passive"] = b("passive")
    f["only_target"] = b("only_affect_target")
    f["cast_range"] = max(0, num(a["target_intercept_range"]))
    f["area"] = max(0, num(a["effect_range"]))
    f["min_range"] = num(a["min_range"])
    f["duration"] = num(a["active_time"])
    f["windup"] = num(a["wind_up_time"])
    f["recharge"] = num(a["recharge_time"])
    f["uses"] = num(a["num_uses"], -1)
    f["friends_hit"] = num(a["num_effected_friendly_units"])
    f["enemies_hit"] = num(a["num_effected_enemy_units"])
    f["animated"] = 1 if a["wind_up_stance"] else 0
    f["summon"] = 1 if a["spawned_unit"] else 0
    f["summon_changes_caster"] = b("spawn_is_transformation")
    f["stance"] = 1 if num(a["active_time"]) < 0 else 0
    f["army_bar"] = 1 if key in ix["army"] else 0
    ua = ix["ua"].get(key, {})
    f["_type"] = ua.get("type", "")
    f["_source"] = ua.get("source_type", "")
    f["_behaviour"] = a.get("behaviour") or a.get("special_ability_behaviour_group") or ""
    for r in ix["pj"].get(key, ()):
        sides = [s for s, c in (("self", "target_self"), ("ally", "target_friends"), ("enemy", "target_enemies")) if r[c] == "true"]
        for s in sides:
            phase_effect(ix, r["phase"], s, f)
    pk = a["activated_projectile"]
    bm = ix["bmb"].get(a["bombardment"])
    vx = ix["vx"].get(a["vortex"])
    f["projectile"] = 1 if pk else 0
    f["bombardment"] = 1 if bm else 0
    if bm:
        pk = bm["projectile_type"]
        f["spread_m"] = num(bm["radius_spread"])
    p = ix["prj"].get(pk)
    if p:
        base, ap = num(p["damage"]), num(p["ap_damage"])
        f["shots"] = max(1, num(p["projectile_number"], 1)) * max(1, num(p["burst_size"], 1)) if not bm else num(bm["num_projectiles"])
        e = ix["exp"].get(p["explosion_type"])
        if e:
            f["blast_m"] = num(e["detonation_radius"])
            base += num(e["detonation_damage"])
            ap += num(e["detonation_damage_ap"])
            if e["contact_phase_effect"]:
                phase_effect(ix, e["contact_phase_effect"], "enemy", f)
        f["shot_damage"] = base + ap
        f["ap_share"] = ap / (base + ap) if base + ap else 0
        f["vs_large"] = 1 if num(p["bonus_v_large"]) > 0 else 0
        f["vs_infantry"] = 1 if num(p["bonus_v_infantry"]) > 0 else 0
        f["central"] = 1 if p["prefer_central_targets"] == "true" else 0
        f["pierces"] = 1 if p["projectile_penetration"] not in ("", "none", "very_low") else 0
        f["hurts_ours"] = 1 if p["can_damage_allies"] == "true" else 0
        if p["contact_stat_effect"]:
            phase_effect(ix, p["contact_stat_effect"], "enemy", f)
        if p["spawned_vortex"] and vx is None:
            vx = ix["vx"].get(p["spawned_vortex"])
    f["vortex"] = 1 if vx else 0
    if vx:
        f["vx_radius"] = max(num(vx["goal_radius"]), num(vx["start_radius"]))
        f["vx_speed"] = num(vx["movement_speed"])
        f["vx_turn"] = num(vx["change_max_angle"])
        f["vx_from_caster"] = 1 if vx["launch_source"] in ("activator_front", "activator", "activator_centre") else 0
        f["_vx_source"] = vx["launch_source"]
        f["vx_duration"] = num(vx["duration"])
        f["vx_damage"] = num(vx["damage"]) + num(vx["damage_ap"])
        f["hurts_ours"] = max(f["hurts_ours"], 1 if vx["affects_allies"] == "true" and f["vx_damage"] > 0 else 0)
        if vx["contact_effect"]:
            for s, c in (("ally", "affects_allies"), ("enemy", "affects_enemies")):
                if vx[c] == "true":
                    phase_effect(ix, vx["contact_effect"], s, f)
    for x in ix["tf"].get(key, ()):
        f["not_on:" + x] = 1
    for x in ix["uf"].get(key, ()):
        f["not_when:" + x] = 1
    return dict(f)


def entries():
    """the mod's decisions: key -> (trigger, name, marker)"""
    s = open(ROOT + "/mod_source/script/battle/mod/zz_test_deadly_onslaught.lua", encoding="utf-8").read()
    out = {}
    for m in re.finditer(r'\t\{ marker = "([^"]+)", name = "([^"]+)", trigger = "([^"]+)",(.*?)\t\tox = ', s, re.S):
        for k in re.findall(r'"([^"]+)"', re.search(r"keys = \{(.*?)\}", m.group(4), re.S).group(1)):
            out[k] = (m.group(3), m.group(2), m.group(1))
    return out


if __name__ == "__main__":
    ix = load("van")
    E = entries()
    F = {k: facts(ix, k) for k in E}
    print(len(E), "keys, without a row:", [k for k in F if F[k] is None])
    c = collections.Counter(n for f in F.values() if f for n, v in f.items() if v and n[0] != "_")
    print(len(c), c.most_common(200))
    print(collections.Counter(f["_type"] for f in F.values()), collections.Counter(f["_source"] for f in F.values()))
    print(collections.Counter(f.get("_vx_source") for f in F.values()))
    print(ix["ph"][next(iter(ix["ph"]))])
    print(collections.Counter(r["how"] for v in ix["st"].values() for r in v), collections.Counter(r["spreading"] for r in ix["ph"].values()),
          collections.Counter(r["replenish_ammo"] for r in ix["ph"].values()).most_common(4), collections.Counter(r["imbue_ignition"] for r in ix["ph"].values()).most_common(3))
