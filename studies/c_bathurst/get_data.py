"""get_data.py: downloads Bathurst's quarterly reports named in its own announcement list. 10 s apart (net.py). Stops at any refusal. Opens nothing."""
import csv, re, sys
from net import fetch, DATA
seen=set()
for r in csv.DictReader(open(DATA/"list.csv",encoding="utf-8")):
    if not re.search(r"(?i)quarter",r["title"]) or re.search(r"(?i)presentation|webcast|results|update",r["title"]) or not r["file"]: continue
    if r["date"] in seen: continue
    seen.add(r["date"]); s,_,b=fetch("https://www.bathurst.co.nz"+r["file"],DATA/"q"/f"{r['date']}.pdf"); print(r["date"],r["title"],s,len(b),flush=True)
    if s in (401,403,429,503) or str(s).startswith("ERR"): sys.exit("stopped")
