# cov.py: which units and items carry our abilities (van / sfo / rad), from gamedata/testarmy/perm.json (extract_perm.py)
import json,re,sys,os,collections,glob
S="C:/Users/vlady/Desktop/WH3_mod/gamedata/testarmy"; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from army import *
J=json.load(open(S+"/perm.json"))
s=open("C:/Users/vlady/Desktop/WH3_mod/mod_source/script/battle/mod/zz_test_deadly_onslaught.lua",encoding="utf-8").read()
ours=set()
for m in re.finditer(r'\t\{ marker = "([^"]+)", name = "([^"]+)", trigger = "([^"]+)",(.*?)\t\tox = ',s,re.S): ours|=set(re.findall(r'"([^"]+)"',re.search(r"keys = \{(.*?)\}",m.group(4),re.S).group(1)))
def rows(n,t,seen=None):
    # a mod file replaces the vanilla file of the same name, others are added on top
    files=dict(J["van"].get(t,{}))
    if n!="van": files.update(J[n].get(t,{}))
    out=[]
    for p,(c,r) in files.items():
        for x in r: out.append(dict(zip(c,x)))
    return out
def model(n):
    abil=collections.defaultdict(list)
    for r in rows(n,"land_units_to_unit_abilites_junctions_tables"): abil[r["land_unit"]].append(r["ability"])
    land={r["unit"]:r for r in rows(n,"main_units_tables")}
    eff=collections.defaultdict(set)
    for r in rows(n,"effect_bonus_value_unit_ability_junctions_tables"):
        if r["bonus_value_id"]=="enable": eff[r["effect"]].add(r["unit_ability"])
    item=collections.defaultdict(set)
    for r in rows(n,"ancillary_to_effects_tables"): item[r["ancillary"]]|=eff.get(r["effect"],set())
    perm=collections.defaultdict(dict)
    for r in rows(n,"units_custom_battle_permissions_tables"):
        if r["campaign_exclusive"]!="true": perm[r["faction"]][r["unit"]]=r
    return abil,land,item,perm
if __name__=="__main__":
    print(collections.Counter(r["bonus_value_id"] for r in rows("van","effect_bonus_value_unit_ability_junctions_tables")).most_common(6))
    for n in ("rad","sfo"):
        abil,land,item,perm=model(n)
        res=[]
        for f,us in perm.items():
            a=set()
            for u in us: a|=set(abil.get(land.get(u,{}).get("land_unit",""),[]))&ours
            res.append((len(a),f,len(us)))
        print(n,sorted(res,reverse=True)[:22]); print("  items with our abilities",sum(1 for v in item.values() if v&ours), "abilities by items",len(set().union(*item.values())&ours))
    abil,land,item,perm=model("van")
    nn=0
    for f in glob.glob(r"C:/Users/vlady/AppData/Roaming/The Creative Assembly/Warhammer3/army_setups/*.army_setup"):
        d=parse(open(f,"rb").read())
        for u in d["units"]:
            k=u["key"].split(":")[0]; J0=set(abil.get(land.get(k,{}).get("land_unit",k),[])); L={x for t,x in u["items"] if t==0}
            if (u["items"]) and nn<14: nn+=1; print(k,"types",sorted({t for t,_ in u["items"]}),"in list not in table",sorted(L-J0)[:4],"in table not in list",sorted(J0-L)[:6])
