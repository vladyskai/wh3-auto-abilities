# mkarmy.py <van|sfo|rad> <faction> [part] [--write]: a 40 unit army that covers as many of our abilities as possible
import sys,os,collections,json
from cov import *
n,fac=sys.argv[1],sys.argv[2]; part=int(sys.argv[3]) if len(sys.argv)>3 and sys.argv[3].isdigit() else 1
abil,land,item,perm=model(n)
anc={r["key"]:r for r in rows(n,"ancillaries_tables")}
only=collections.defaultdict(set)
for r in rows(n,"ancillaries_included_agent_subtypes_tables"): only[r["ancillary"]].add(r["agent_subtype"])
CAT={"weapon","armour","talisman","enchanted_item","arcane_item"}
race=fac.split("_")[2]
NAMES={"emp":["empire","sc_empire"],"chs":["chaos"],"skv":["skaven"],"vmp":["vampire_counts"],"dwf":["dwarfs"],"lzd":["lizardmen"],"def":["dark_elves"],"hef":["high_elves"],"grn":["greenskins","sc_greenskins"],"ksl":["kislev"],"nur":["nurgle"],"dae":["daemons"],"cth":["cathay"]}
EX={"anc_set_exclusive_"+x for x in NAMES.get(race,[])}
BAD=set(json.load(open(S+"/refused.json"))) if os.path.exists(S+"/refused.json") else set()
def fits(k):
    a=anc[k]; fs=a["faction_set"]
    return a["category"] in CAT and k not in only and a["randomly_dropped"]=="true" and (fs=="all" or fs in EX)
pool=[(k,anc[k]["category"],v&ours) for k,v in item.items() if k in anc and v&ours and fits(k)]
covered=set(); done=S+f"/covered_{n}_{fac}.json"
if part>1 and os.path.exists(done): covered=set(json.load(open(done)))
def A(u): return [a for a in dict.fromkeys(abil.get(land[u]["land_unit"],[]))]
us={u:r for u,r in perm[fac].items() if u in land and u not in BAD and "_dlc29_" not in u}
cha=lambda u:"_cha_" in u
army=[]; used=set()
def add(u,gen):
    its=[(0,a) for a in A(u)]; got=set(A(u))&ours
    if cha(u):
        for c in sorted(CAT):
            b=max((p for p in pool if p[1]==c and p[0] not in used),key=lambda p:len(p[2]-covered-got),default=None)
            if b and b[2]-covered-got: used.add(b[0]); its.append((2,b[0])); got|=b[2]
    covered.update(got); army.append((u,gen,its,got))
gens=[u for u in us if us[u]["general_unit"]=="true"]
add(max(gens,key=lambda u:len(set(A(u))&ours-covered)),1)
heroes=0
while len(army)<24:
    c=[u for u in us if us[u]["general_unit"]!="true" and not(cha(u) and heroes>=9)]
    # a hero also brings items, so it counts for a little more
    b=max(c,key=lambda u:len(set(A(u))&ours-covered)+(3 if cha(u) else 0))
    g=len(set(A(b))&ours-covered)
    if g==0 and not cha(b): break
    heroes+=cha(b); add(b,0)
# the rest: solid infantry, so that there is a real fight
inf=sorted((u for u in us if "_inf_" in u and us[u]["general_unit"]!="true"),key=lambda u:-float(land[u]["melee_cp"] or 0))
inf=[u for u in inf if "_ror" not in u and "_blessed" not in u and "_mp" not in u and abs(int(land[u]["multiplayer_cost"])-900)<450]
i=0
while len(army)<40 and inf: army.append((inf[i%min(8,len(inf))],0,[(0,a) for a in A(inf[i%min(8,len(inf))])],set())); i+=1
units=[{"key":f"{u}:{fac}:{g}","raw":bytes(15),"items":its,"mount":"none"} for u,g,its,_ in army]
b=dump({"ver":8,"faction":fac,"mode":"classic","flag":1,"units":units,"tail":b"\0"*8+b"\1"}); assert dump(parse(b))==b
tot=set().union(*[g for *_,g in army])
print(n,fac,"units",len(army),"heroes",heroes,"different abilities",len(tot),"cost",sum(int(land[u]["multiplayer_cost"]) for u,*_ in army))
for u,g,its,got in army:
    if got: print("  ","*" if g else " ",u,len(got),[k for t,k in its if t==2])
if "--write" in sys.argv:
    open(f"C:/Users/vlady/AppData/Roaming/The Creative Assembly/Warhammer3/army_setups/last_setup_for_{fac}_classic_large.army_setup","wb").write(b)
    json.dump({"units":[u for u,*_ in army],"items":[k for _,_,its,_ in army for t,k in its if t==2]},open(S+f"/wrote_{fac}.json","w")); json.dump(sorted(covered),open(done,"w")); json.dump(sorted(tot),open(S+f"/want_{n}_{fac}_{part}.json","w")); print("written")
