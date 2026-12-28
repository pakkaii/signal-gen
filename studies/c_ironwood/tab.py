import sys,re,pathlib
sys.path.insert(0,"../c_enanta"); from text import body
sys.stdout.reconfigure(encoding="utf-8"); raw="--raw" in sys.argv; m=(lambda s:s) if raw else (lambda s:re.sub(r"\d[\d,.]*","#",s))
for q in [a for a in sys.argv[1:] if a[0]!="-"]:
    L=body(f"data/{q}.html"); print("=====",q)
    for i,l in enumerate(L):
        if re.search(r"LINZESS U\.?S\.? net sales\s*(\(|\d|\|)|commercial costs|Commercial profit on|Ironwood.s share of net|collaborative arrangements? revenue\s*(\(|\d|\|)|reimbursement for|Collaborative arrangements? revenue|Total revenues? \|",l,re.I) and "|" in l: print(i,m(l)[:260])
        elif re.search(r"change in estimate|gross.to.net|true.up|adjustment",l,re.I) and re.search("linzess|collabor",l,re.I): print(i,"NOTE",m(l)[:1000])
