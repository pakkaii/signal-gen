"""checks.py: looks taken AFTER the first score. They do not change the verdict.
1 Does one customs line equal Bathurst's own sales? (bituminous coal 2701.12 + the large confidential rows) 2 the frozen test with that series 3 timing variants"""
import csv, collections, re
import score as s
g=lambda r:float((r["Total Gross Weight"] or "0").replace(",",""))/1e6
P=collections.defaultdict(lambda:collections.Counter())
for r in csv.DictReader(open("data/coal_conf_rows.csv",encoding="utf-8")):
    if r["NZ Port"]!="Christchurch Seaport (Lyttelton)": continue
    h=r["Harmonised System Code"]; k="own" if h.startswith("270112") or (h=="9809000000" and g(r)>5) else "other" if h.startswith("2701") else None
    if k: P[k][r["Month"]]+=g(r)
OWN={m:P["own"][m] for m in s.SIG}; OTH={m:P["other"][m] for m in s.SIG}
print("1. customs weight against reported sales, whole quarter, % (bituminous + confidential | all coal)")
dif=[]
for q in s.R:
    a=s.A(q); o=s.cust(q,OWN); dif.append((q,(o/a-1)*100)); print(q,f"{(o/a-1)*100:+6.1f} {(s.cust(q)/a-1)*100:+6.1f}   other coal {'yes' if s.cust(q,OTH)>1 else 'no'}")
for n,ps in (("2018-19",[d for d in dif if d[0]<"2020"]),("2022-23, never looked at while finding this",[d for d in dif if "2022"<=d[0]<"2024"]),("2024 to Jun 2025",[d for d in dif if "2024"<=d[0]<"2025Q3"]),("from Jul 2025",[d for d in dif if d[0]>="2025Q3"])):
    print("  ",n,len(ps),"quarters: average gap",round(sum(abs(x) for _,x in ps)/len(ps),1),"%, within 1%:",sum(abs(x)<=1 for _,x in ps))
def run(label,fc,ps=s.COUNTED):
    F={q:s.forecasts(q) for q in ps}; M=lambda q,v:abs(v/s.A(q)-1)*100
    riv=[k for k in F[ps[0]] if k.startswith("r_")]; av=lambda qs,k:sum(M(q,F[q][k]) for q in qs)/len(qs); hard=min(riv,key=lambda k:av(ps,k))
    our={q:M(q,fc(q)) for q in ps}; w=[our[q]<M(q,F[q][hard]) for q in ps]; l=ps[-8:]
    print(f"{label}: won {sum(w)} of {len(ps)}, {sum(our.values())/len(ps):.1f}% v {av(ps,hard):.1f}% [{hard}]; last 8: {sum(w[-8:])}, {sum(our[q] for q in l)/len(l):.1f}% v {av(l,hard):.1f}%"); return our
import datetime as dt
fd=lambda q:s.day(s.D[q]["report_date"])-dt.timedelta(5)
print("\n2. same test, bituminous + confidential, no ratio, same rule for a missing month (FOUND AFTER THE SCORE)")
o=run("  all 15",lambda q:s.customs_now(q,OWN)); print("  by quarter:",{q:round(v,1) for q,v in o.items()})
th=[q for q in s.COUNTED if s.lead(q)>=5]; tw=[q for q in s.COUNTED if s.lead(q)<5]
run("  three months in print",lambda q:s.customs_now(q,OWN),th); run("  two months only",lambda q:s.customs_now(q,OWN),tw)
run("  all 15, Mar 2024 also on two months",lambda q:s.customs_now(q,OWN) if q!="2024Q1" else s.customs_now(q,OWN,"two"))
run("  two months + third month so that the quarter equals last quarter's sales pace (last/3)",lambda q:s.customs_now(q,OWN) if q in th else sum(OWN[m] for m in s.months(q)[:2])+s.known(s.back(q),fd(q))/3)
print("\n3. frozen main formula, timing variants")
run("  as frozen",lambda q:s.forecasts(q)["MAIN"]); run("  Mar 2024 on two months",lambda q:s.forecasts(q)["MAIN"] if q!="2024Q1" else s.customs_now(q,form="two")*s.ratio(q,fd(q),4))
run("  third month used wherever it was out the day before the report or earlier",lambda q:s.customs_now(q,form="full" if s.lead(q)>=1 else "two")*s.ratio(q,fd(q),4))
run("  all three months everywhere (not possible in time)",lambda q:s.customs_now(q,form="full")*s.ratio(q,fd(q),4))
TG=float(s.GU[-1]["kt"])
print("\n4. next: Dec 2026. October weight (kt): own",round(OWN["202610"],1),"other",round(OTH["202610"],1),"; share-out of the yearly forecast",round((TG-s.A("2026Q3"))/3),"; year ago",s.A("2025Q4"),"; hardest rival",round((s.A("2025Q4")+(TG-s.A("2026Q3"))/3)/2))
