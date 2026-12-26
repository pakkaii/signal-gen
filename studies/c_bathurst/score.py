"""Scores the frozen forecast of Bathurst's quarterly export coal sales (thousand tonnes, 100% basis). Written before any reported tonnage was tabled.
Reads signal.csv (customs), dates.csv (quarter, report_date, third_month_released), and local tables: data/sales.csv (quarter,report_date,kt,revenue_k),
data/guide.csv (print_date,fy,kt = yearly export sales forecast), data/shift.csv (quarter,kt = cargo the report names as moved out (+) or pulled in (-)),
data/qguide.csv (quarter,print_date,kt = any company outlook for that single quarter)."""
import csv, datetime as dt, sys
day=dt.date.fromisoformat; rd=lambda f:list(csv.DictReader(open(f,encoding="utf-8")))
def back(q,n=1): i=int(q[:4])*4+int(q[5])-1-n; return f"{i//4}Q{i%4+1}"
def months(q): y,k=q[:4],int(q[5]); return [f"{y}{m:02d}" for m in range(3*k-2,3*k+1)]
def prevm(m,n): i=int(m[:4])*12+int(m[4:])-1-n; return f"{i//12}{i%12+1:02d}"
fy=lambda q:int(q[:4])+(int(q[5])>=3)                      # fiscal year ends in June
fq=lambda q:(int(q[5])+1)%4+1                              # Sep=1, Dec=2, Mar=3, Jun=4
SIG={r["month"]:float(r["total_kt"]) for r in rd("signal.csv")}; COAL={r["month"]:float(r["coal_code_kt"]) for r in rd("signal.csv")}
D={r["quarter"]:r for r in rd("dates.csv")}
R={r["quarter"]:r for r in rd("data/sales.csv")}; GU=rd("data/guide.csv"); SH={r["quarter"]:float(r["kt"]) for r in rd("data/shift.csv")}; QG={r["quarter"]:r for r in rd("data/qguide.csv")}
A=lambda q:float(R[q]["kt"])
def known(q,fd,f="kt"): return float(R[q][f]) if q in R and R[q][f] and day(R[q]["report_date"])<fd else None
cust=lambda q,S=SIG:sum(S[m] for m in months(q))
def lead(q): return (day(D[q]["report_date"])-day(D[q]["third_month_released"])).days
def customs_now(q,S=SIG,form="rule"):
    """weight for the quarter: all three months if the third was out five or more days before the report, else first two + average of the 12 newest months"""
    m=months(q)
    if form=="full" or (form=="rule" and lead(q)>=5): return cust(q,S)
    two=S[m[0]]+S[m[1]]
    return two*1.5 if form=="x1.5" else two+sum(S[prevm(m[1],i)] for i in range(12))/12
def ratio(q,fd,n,S=SIG):
    k=[back(q,i) for i in range(1,n+1) if known(back(q,i),fd) is not None]
    return sum(known(x,fd) for x in k)/sum(cust(x,S) for x in k) if k else 1
def forecasts(q):
    fd=day(D[q]["report_date"])-dt.timedelta(5); T=lambda n:known(back(q,n),fd)
    if T(1) is None: return None
    now=customs_now(q); o={"MAIN":now*ratio(q,fd,4)}
    o["B_plain_weight"]=now; o["B_last_ratio"]=now*ratio(q,fd,1); o["B_eight_ratio"]=now*ratio(q,fd,8)
    o["B_two_months_x1.5_when_short"]=(now if lead(q)>=5 else customs_now(q,form="x1.5"))*ratio(q,fd,4)
    o["B_two_months_always"]=customs_now(q,form="two")*ratio(q,fd,4); o["B_coal_code_only"]=customs_now(q,COAL)*ratio(q,fd,4,COAL)
    def av(k): v=[T(i) for i in range(1,k+1) if T(i) is not None]; return sum(v)/len(v)
    n={"last_quarter":T(1),"average_3":av(3),"average_4":av(4),"average_6":av(6)}
    Y=T(4) if T(4) is not None else n["average_4"]; Y2=T(8) if T(8) is not None else Y; n["year_ago"]=Y; n["average_two_same_quarters"]=(Y+Y2)/2
    o["B_year_ago_x_customs_growth"]=Y*(now/cust(back(q,4)) if T(4) is not None else 1)
    G=T(1)/T(5) if T(5) else 1; p=[(T(i),T(i+4)) for i in range(1,5) if T(i) is not None and T(i+4) is not None]; P=sum(x[0] for x in p)/sum(x[1] for x in p) if p else 1
    n["year_ago_x_latest_growth"]=Y*G; n["year_ago_x_half_growth"]=Y*(1+(G-1)/2); n["year_ago_x_growth_of_4"]=Y*P; n["two_same_quarters_x_growth_of_4"]=n["average_two_same_quarters"]*P
    seas=[T(4)/(sum(T(i) for i in range(4,8))/4)] if all(T(i) for i in range(4,8)) else [1]; n["average_4_x_season"]=n["average_4"]*seas[0]; n["average_4_x_half_season"]=n["average_4"]*(1+(seas[0]-1)/2)
    # company's yearly export forecast, newest in print, less what is sold, shared over the quarters left
    g=[(r["print_date"],float(r["kt"])) for r in GU if int(r["fy"])==fy(q) and day(r["print_date"])<=fd]; t=None
    done=[T(i) for i in range(1,fq(q))]
    if g and None not in done: t=max(0,(max(g)[1]-sum(done))/(5-fq(q)))
    o["_t"]=t
    for b in ("average_3","average_4","average_6","year_ago","last_quarter"): n[f"target_else_{b}"]=t if t is not None else n[b]
    qg=float(QG[q]["kt"]) if q in QG and day(QG[q]["print_date"])<=fd else None
    for b in ("average_4","average_6","year_ago"): n[f"quarter_outlook_else_target_else_{b}"]=qg if qg is not None else n[f"target_else_{b}"]
    if g: ty=max(g)[1]/4
    for b in ("average_4","average_6"): n[f"quarter_of_target_else_{b}"]=ty if g else n[b]
    s=SH.get(back(q),0) if known(back(q),fd) is not None else 0                      # cargo named as moved in the last report
    for b in ("last_quarter","year_ago","average_3","average_4","average_6"): n[f"{b}_plus_moved_cargo"]=n[b]+s
    n["last_quarter_plus_two_moved"]=T(1)+2*s                                       # last quarter was short by s, this one long by s
    core=["year_ago","last_quarter","average_3","average_4","average_6","average_two_same_quarters","target_else_average_4","average_4_plus_moved_cargo"]
    for i,x in enumerate(core):
        for z in core[i+1:]: n[f"half_{x}+half_{z}"]=(n[x]+n[z])/2
    o.update({"r_"+k:v for k,v in n.items()}); o["_"]=fd; return o
COUNTED=["2019Q1","2019Q2","2019Q3","2019Q4"]+[f"2024Q{i}" for i in (1,2,3,4)]+[f"2025Q{i}" for i in (1,2,3,4)]+["2026Q1","2026Q2","2026Q3"]
if __name__=="__main__":
    F={q:forecasts(q) for q in COUNTED if q in R}; F={q:f for q,f in F.items() if f}; allq=list(F); print("not scored:",[q for q in COUNTED if q not in F])
    miss=lambda q,n:abs(F[q][n]/A(q)-1)*100; avg=lambda ps,n:sum(miss(q,n) for q in ps)/len(ps); wins=lambda ps,a,b:sum(miss(q,a)<miss(q,b) for q in ps)
    RIV=[k for k in F[allq[0]] if k.startswith("r_")]; B=[k for k in F[allq[0]] if k.startswith("B_")]
    rank=lambda ps,names:sorted((avg(ps,n),n) for n in names)
    def grade(ps,a,b):
        w,w8,x,z=wins(ps,a,b),wins(ps[-8:],a,b),avg(ps,a),avg(ps,b)
        if len(ps)<12: return "too few"
        return "worth building" if w>=.7*len(ps) and w8>=5 and x<z else "build with caution" if x<=.9*z and w>=.5*len(ps) else "skip"
    line=lambda ps,a,b:f"won {wins(ps,a,b)} of {len(ps)}, {avg(ps,a):.1f}% v {avg(ps,b):.1f}%, last 8: {wins(ps[-8:],a,b)}, {avg(ps[-8:],a):.1f}% v {avg(ps[-8:],b):.1f}% -> {grade(ps,a,b)}"
    hard,hb=rank(allq,RIV)[0][1],rank(allq,B)[0][1]
    print("rivals:",len(RIV),"counted:",len(allq)); print(f"GRADE A: MAIN v [{hard}]: {line(allq,'MAIN',hard)}   (best possible verdict: caution, see frozen_choices.json)")
    print(f"GRADE B: MAIN v [{hb}]: {line(allq,'MAIN',hb)}")
    for b in B: print(f"  {b} v hardest rival: {line(allq,b,hard)}")
    print("\nsigned misses %: quarter, months used, days | MAIN plain_weight | hardest year_ago last_quarter average_4 target")
    for q in allq:
        f=F[q]; print(q,3 if lead(q)>=5 else 2,lead(q),*[f"{(f[n]/A(q)-1)*100:+6.1f}" for n in ("MAIN","B_plain_weight",hard,"r_year_ago","r_last_quarter","r_average_4")],f"{(f['_t']/A(q)-1)*100:+6.1f}" if f["_t"] is not None else "no target")
    three=[q for q in allq if lead(q)>=5]; two=[q for q in allq if lead(q)<5]
    for name,ps in (("ALL",allq),("last 8",allq[-8:]),("2019",allq[:4]),("2024 on",[q for q in allq if q>"2020"]),("three months in print",three),("two months only",two)):
        print(f"\n== {name}: {len(ps)}  MAIN {avg(ps,'MAIN'):.1f}%")
        for x,n in rank(ps,RIV)[:60 if name=="ALL" else 4]+rank(ps,B): print(f"   {n:75s} {x:5.1f}%  MAIN won {wins(ps,'MAIN',n)}")
        print("   fixed hardest:",line(ps,"MAIN",hard))
    print("\nleave one out, rival picked again")
    for x in allq: ps=[q for q in allq if q!=x]; h=rank(ps,RIV)[0][1]; print("  without",x,line(ps,"MAIN",h),h)
    print("one win flipped:",wins(allq,"MAIN",hard)-1,"of",len(allq))
    print("right side of year ago:",sum((F[q]["MAIN"]>F[q]["r_year_ago"])==(A(q)>F[q]["r_year_ago"]) for q in allq),"of",len(allq))
    # side target: export revenue = forecast tonnes x last quarter's revenue per tonne
    rv=[]
    for q in allq:
        fd=F[q]["_"]; l=known(back(q),fd,"revenue_k"); y=known(back(q,4),fd,"revenue_k") or l
        if l and R[q]["revenue_k"]: a=float(R[q]["revenue_k"]); pr=l/known(back(q),fd); v4=[known(back(q,i),fd,"revenue_k") for i in range(1,5)]; v4=[x for x in v4 if x]; rv.append([abs(x/a-1)*100 for x in (F[q]["MAIN"]*pr,F[q][hard]*pr,l,y,sum(v4)/len(v4))])
    if rv: print("side, revenue:",len(rv),"quarters; miss of ours, hardest rival x price, last quarter, year ago, average 4:",[round(sum(c)/len(rv),1) for c in zip(*rv)],"ours beat each:",[sum(r[0]<r[i] for r in rv) for i in range(1,5)])
