"""The 16 quarterly releases of 2015 to 2018, by the addresses on the company's own results list. Stops at the first refusal."""
import json,sys
from net import fetch,DATA,HERE
R=[x for x in json.load(open(HERE.parent/"idea_scout/notes/round6/check_3.json",encoding="utf-8")) if x["company"]=="Eternit"][0]["old_releases"]
for q in (sys.argv[1:] or R):
    k=q.replace("_"," "); f=DATA/"rel"/(k[3:]+k[:2]+".pdf")
    s,h,b=fetch(R[k],f); print(k,s,len(b),b[:5],flush=True)
    if s!=200: raise SystemExit("stopped")
