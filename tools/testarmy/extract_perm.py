# extract_perm.py: fieldable units, items and abilities of the game, SFO and Radious (needs the RPFM server)
import os,sys,json
sys.path.insert(0,"C:/Users/vlady/Desktop/WH3_mod/tools")
import extract_gamedata as X
B="C:/Program Files (x86)/Steam/steamapps/workshop/content/1142710/"
SETS={"van":[X.GAME_DATA_DIR+"/db.pack"],"sfo":[B+"2792731173/sfo_grimhammer_3_main.pack"],
"rad":[B+"2791750313/Radious_WH3_Mod_Part1.pack",B+"2791750896/Radious_WH3_Mod_Part2.pack",B+"2791750075/Radious_WH3_Mod_Part3.pack"]}
WANT=["units_custom_battle_permissions_tables","ancillary_to_effects_tables","effect_bonus_value_unit_ability_junctions_tables","ancillaries_tables","main_units_tables","land_units_to_unit_abilites_junctions_tables","ancillaries_included_agent_subtypes_tables","units_custom_battle_mounts_tables"]
c=X.Client(); out={}
try:
    c.send({"SetGameSelected":["warhammer_3",False]})
    if c.send("IsSchemaLoaded")!={"Bool":True}: c.send("UpdateSchemas")
    for n,packs in SETS.items():
        out[n]={t:{} for t in WANT}
        for pk in packs:
            key=c.send({"OpenPackFiles":[pk]})["StringContainerInfo"][0]
            tree=c.send({"GetPackFileDataForTreeView":key})
            for i in tree["ContainerInfoVecRFileInfo"][1]:
                p=i["path"]
                for t in WANT:
                    if p.startswith("db/%s/"%t):
                        cc,mm,rr=X.decode(c,key,p); out[n][t][p]=[cc,rr]; print(n,p,len(rr))
finally:
    json.dump(out,open("C:/Users/vlady/Desktop/WH3_mod/gamedata/testarmy/perm.json","w"))
    try: c.send("ClientDisconnecting")
    except Exception: pass
