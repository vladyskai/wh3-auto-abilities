"""Ability tables of the game, SFO and Radious for the trigger tree (needs the RPFM server) -> gamedata/triggertree/tabs.json
Another mod: extract_tabs.py <short name> <pack file> [more packs] adds its tables to tabs.json, then newmods.py <short name> judges its abilities.
A mod file replaces the game's file of the same name, other files are added on top (same rule as tools/testarmy/cov.py)."""
import json
import os
import sys
sys.path.insert(0, "C:/Users/vlady/Desktop/WH3_mod/tools")
import extract_gamedata as X
B = "C:/Program Files (x86)/Steam/steamapps/workshop/content/1142710/"
G = X.GAME_DATA_DIR
SETS = {"van": [G + "/db.pack"], "sfo": [B + "2792731173/sfo_grimhammer_3_main.pack"],
        "rad": [B + "2791750313/Radious_WH3_Mod_Part1.pack", B + "2791750896/Radious_WH3_Mod_Part2.pack",
                B + "2791750075/Radious_WH3_Mod_Part3.pack"]}
WANT = [t + "_tables" for t in (
    "unit_special_abilities", "special_ability_to_special_ability_phase_junctions", "special_ability_phases",
    "special_ability_phase_stat_effects", "special_ability_phase_attribute_effects", "unit_abilities",
    "special_ability_to_invalid_target_flags", "special_ability_to_invalid_usage_flags", "battle_vortexs", "projectiles",
    "projectiles_explosions", "projectile_bombardments", "army_special_abilities", "land_units_to_unit_abilites_junctions",
    "unit_abilities_to_additional_ui_effects_juncs", "special_ability_groups_to_unit_abilities_junctions")]


OUT = "C:/Users/vlady/Desktop/WH3_mod/gamedata/triggertree/tabs.json"
if len(sys.argv) > 2:
    SETS = {sys.argv[1]: sys.argv[2:]}


def main():
    c, out = X.Client(), json.load(open(OUT)) if len(sys.argv) > 2 else {}
    try:
        c.send({"SetGameSelected": ["warhammer_3", False]})
        if c.send("IsSchemaLoaded") != {"Bool": True}:
            c.send("UpdateSchemas")
        for n, packs in SETS.items():
            out[n] = {}
            for pk in packs:
                key = c.send({"OpenPackFiles": [pk]})["StringContainerInfo"][0]
                tree = c.send({"GetPackFileDataForTreeView": key})
                for i in tree["ContainerInfoVecRFileInfo"][1]:
                    p = i["path"]
                    t = p.split("/")[1] if p.startswith("db/") else None
                    if t in WANT:
                        cols, _, rows = X.decode(c, key, p)
                        out[n].setdefault(t, {})[p] = [cols, rows]
            print(n, {t: sum(len(r) for _, r in f.values()) for t, f in out[n].items()})
        print("never found:", [t for t in WANT if t not in out["van"]])
    finally:
        os.makedirs("C:/Users/vlady/Desktop/WH3_mod/gamedata/triggertree", exist_ok=True)
        json.dump(out, open(OUT, "w"))
        try:
            c.send("ClientDisconnecting")
        except Exception:
            pass


main()
