#!/usr/bin/env python3
"""Round 230: the PURE HEALS, GENERATED from the game data (CLAUDE.md rule 4: never hand-typed).

An ability of the mod is a pure heal when one of its phases heals and none of its phases does anything else that helps:
no stat change, no attribute, no damage to enemies, no barrier, ammunition, winds, vigour or recharge change. Damage on
our own unit (Blood Sacrifice, Eat da Runts!) is the price of the heal and does not count.

  derive(script_txt) -> sorted list of keys
  text(keys)         -> "key;key;..." (the one string embedded in the mod)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gamedata_paths as GP  # noqa: E402
from gen_risky_keys import tsv, mod_keys  # noqa: E402

OTHER = ("fatigue_change_ratio", "inspiration_aura_range_mod", "ability_recharge_change", "mana_regen_mod",
         "mana_max_depletion_mod", "replenish_ammo", "barrier_heal_amount", "execute_ratio")
FLAGS = ("freeze_fatigue", "imbue_magical", "imbue_ignition", "freeze_recharge", "remove_magical")
LINKS = ("activated_projectile", "bombardment", "spawned_unit", "vortex")


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def why_not(k, juncs, ph, stat, attr, usa):
    """None for a pure heal, else the first reason"""
    rows = juncs.get(k, [])
    if not any(num(ph.get(r["phase"], {}).get("heal_amount")) > 0 for r in rows):
        return "no heal"
    for r in rows:
        p = ph.get(r["phase"], {})
        if r["phase"] in stat:
            return "stat"
        if r["phase"] in attr:
            return "attribute"
        if num(p.get("damage_amount")) > 0 and r["target_enemies"] == "true":
            return "damage"
        for c in OTHER:
            if num(p.get(c)) != 0:
                return c
        for c in FLAGS:
            if p.get(c) == "true":
                return c
        if p.get("imbue_contact"):
            return "imbue_contact"
    for c in LINKS:
        if usa.get(k, {}).get(c):
            return c
    return None


def tables():
    g = GP.GAMEDATA
    juncs = {}
    for r in tsv(os.path.join(g, "phase_junc.tsv")):
        juncs.setdefault(r["special_ability"], []).append(r)
    return (juncs, {r["id"]: r for r in tsv(os.path.join(g, "phases.tsv"))},
            {r["phase"] for r in tsv(os.path.join(g, "uieff", "special_ability_phase_stat_effects.tsv"))},
            {r["phase"] for r in tsv(os.path.join(g, "uieff", "phase_attribute_effects.tsv"))},
            {r["key"]: r for r in tsv(os.path.join(g, "unit_spec_abil.tsv"))})


def derive(script_txt):
    t = tables()
    return sorted(k for k in mod_keys(script_txt) if why_not(k, *t) is None)


def text(keys):
    return ";".join(keys)


if __name__ == "__main__":
    src = open(r"C:\Users\vlady\Desktop\WH3_mod\mod_source\script\battle\mod\zz_test_deadly_onslaught.lua",
               encoding="utf-8").read()
    t = tables()
    n = 0
    for k in sorted(mod_keys(src)):
        w = why_not(k, *t)
        n += w is None
        if w != "no heal":
            print("PURE " if w is None else "mixed", k, w or "")
    print(n, "pure heals")
