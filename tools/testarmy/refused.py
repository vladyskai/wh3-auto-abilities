# refused.py <faction> <n>: compare the army written with the one the game kept, remember the refused units
import sys,json,os
from cov import *
fac=sys.argv[1]; J0=json.load(open(S+f"/wrote_{fac}.json")); f=f"C:/Users/vlady/AppData/Roaming/The Creative Assembly/Warhammer3/army_setups/last_setup_for_{fac}_classic_large.army_setup"
d=parse(open(f,"rb").read()); k={u["key"].split(":")[0] for u in d["units"]}
bad=[u for u in dict.fromkeys(J0["units"]) if u not in k]
old=set(json.load(open(S+"/refused.json"))) if os.path.exists(S+"/refused.json") else set()
json.dump(sorted(old|set(bad)),open(S+"/refused.json","w"))
print(fac,"kept",len(d["units"]),"units; refused",bad); print("  items kept",{u["key"].split(":")[0]:[x for t,x in u["items"] if t==2] for u in d["units"] if any(t==2 for t,_ in u["items"])}, "of", len(J0["items"]))
