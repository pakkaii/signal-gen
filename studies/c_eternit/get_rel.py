"""get_rel.py "row title" FOLDER YEARQ ... : downloads documents named in catalogue.csv, one by one; stops at the first refusal."""
import csv,sys
from net import fetch,DATA,HERE
C={(r["year"]+"Q"+r["quarter"]):r["link"] for r in csv.DictReader(open(HERE/"catalogue.csv",encoding="utf-8")) if r["row"]==sys.argv[1]}
for k in sys.argv[3:]:
    if k not in C: print(k,"not listed"); continue
    s,h,b=fetch(C[k],DATA/sys.argv[2]/(k+".pdf")); print(k,s,len(b),b[:5],h.get("Content-Disposition",""),flush=True)
    if s!=200: raise SystemExit("stopped")
