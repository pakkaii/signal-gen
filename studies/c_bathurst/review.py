"""review.py: the reviewer's own rebuild, written from frozen_choices.json, not from score.py. Reads the raw Stats NZ zip files, dates.csv, customs_release_dates.csv and local tables in data/.
Prints totals only; per-quarter lines go to data/review_private.txt (not in git)."""
import zipfile, glob, csv, io, os, datetime as dt, statistics as st, itertools
D=dt.date.fromisoformat; PRIV=open("data/review_private.txt","w"); priv=lambda *a:print(*a,file=PRIV)
rows=lambda f:list(csv.DictReader(open(f,encoding="utf-8")))
# ---- customs, straight from the zips: list of (month, code, country, kt)
RAW=[]
if os.path.exists("data/review_rows.csv"): RAW=[(a,b,c,float(d)) for a,b,c,d in csv.reader(open("data/review_rows.csv",encoding="utf-8"))]
else:
    for z in sorted(glob.glob("../c_port_of_tauranga/data/statsnz/*.zip")):
        Z=zipfile.ZipFile(z)
        for n in Z.namelist():
            if "Exports" not in n: continue
            for r in csv.DictReader(io.TextIOWrapper(Z.open(n),encoding="utf-8-sig",errors="replace")):
                c=r["Harmonised System Code"]
                if "Lyttelton" in r["NZ Port"] and (c.startswith("2701") or c=="9809000000"): RAW.append((r["Month"],c,r["Country"],float((r["Total Gross Weight"] or "0").replace(",",""))/1e6))
    csv.writer(open("data/review_rows.csv","w",newline="",encoding="utf-8")).writerows(RAW)
def series(rule):
    s={}
    for m,c,k,w in RAW:
        if rule(m,c,w): s[m]=s.get(m,0)+w
    return s
conf=lambda c,w,t=5:c=="9809000000" and w>t
ALL=series(lambda m,c,w:c.startswith("2701") or conf(c,w)); OWN=series(lambda m,c,w:c.startswith("270112") or conf(c,w))
def ms(q): k=int(q[5])*3; return [f"{q[:4]}{i:02d}" for i in (k-2,k-1,k)]
def mb(m,n): i=int(m[:4])*12+int(m[4:])-1-n; return f"{i//12}{i%12+1:02d}"
def qb(q,n): i=int(q[:4])*4+int(q[5])-1-n; return f"{i//4}Q{i%4+1}"
Q=lambda S,q:sum(S.get(m,0) for m in ms(q))
# ---- company
S={r["quarter"]:(float(r["kt"]),D(r["report_date"])) for r in rows("data/sales.csv")}; T=[(D(r["print_date"]),int(r["fy"]),float(r["kt"])) for r in rows("data/guide.csv")]; MV={r["quarter"]:float(r["kt"]) for r in rows("data/shift.csv")}
REL={r["month"]:D(r["released"]) for r in rows("customs_release_dates.csv")}; REP={q:v[1] for q,v in S.items()}
CNT=[f"2019Q{i}" for i in (1,2,3,4)]+[f"{y}Q{i}" for y in (2024,2025) for i in (1,2,3,4)]+["2026Q1","2026Q2","2026Q3"]
lead=lambda q:(REP[q]-REL[ms(q)[2]]).days
def weigh(W,q,three=None):
    a,b,c=ms(q); three=lead(q)>=5 if three is None else three
    return Q(W,q) if three else W.get(a,0)+W.get(b,0)+sum(W.get(mb(b,i),0) for i in range(12))/12
def past(q,n):
    p=qb(q,n); return S[p][0] if p in S and S[p][1]<REP[q]-dt.timedelta(5) else None
def main(q,W=ALL):
    k=[i for i in (1,2,3,4) if past(q,i)]; return weigh(W,q)*sum(past(q,i) for i in k)/sum(Q(W,qb(q,i)) for i in k)
def rivals(q):
    P=lambda n:past(q,n); a=lambda k:st.mean([P(i) for i in range(1,k+1) if P(i)]); L=P(1); Y=P(4) or a(4); Y2=((Y+(P(8) or Y))/2)
    r={"last quarter":L,"average 3":a(3),"average 4":a(4),"average 6":a(6),"year ago":Y,"two same quarters":Y2}
    fy=int(q[:4])+(int(q[5])>2); pos={3:1,4:2,1:3,2:4}[int(q[5])]; g=[t for t in T if t[1]==fy and t[0]<=REP[q]-dt.timedelta(5)]
    sold=[P(i) for i in range(1,pos)]
    r["target share-out, else average 4"]=max(0,max(g)[2]-sum(sold))/(5-pos) if g and None not in sold else a(4)
    r["average 4 + moved cargo"]=a(4)+MV.get(qb(q,1),0)
    base=dict(r)
    for (n,x),(m,z) in itertools.combinations(base.items(),2): r[f"half {n}, half {m}"]=(x+z)/2
    G=L/P(5) if P(5) else 1; r["year ago x growth"]=Y*G; r["year ago x half growth"]=Y*(1+G)/2; r["last quarter + moved cargo"]=L+MV.get(qb(q,1),0); r["year ago + moved cargo"]=Y+MV.get(qb(q,1),0)
    r["NEW thirds: year ago, last, target"]=(Y+L+base["target share-out, else average 4"])/3; r["NEW middle of year ago, last, target"]=st.median([Y,L,base["target share-out, else average 4"]]); r["NEW quarters: year ago, last, target, average 4"]=(Y+L+a(4)+base["target share-out, else average 4"])/4
    return r
miss=lambda q,x:abs(x/S[q][0]-1)*100
def duel(qs,f,label,show=True,pool=None):
    R={q:rivals(q) for q in qs}; names=[n for n in R[qs[0]] if pool or not n.startswith("NEW")]; av=lambda n:st.mean(miss(q,R[q][n]) for q in qs); h=min(names,key=av); o=[miss(q,f(q)) for q in qs]; w=[o[i]<miss(q,R[q][h]) for i,q in enumerate(qs)]
    v="too few" if len(qs)<12 else "worth building" if sum(w)>=.7*len(qs) and sum(w[-8:])>=5 and st.mean(o)<av(h) else "caution" if st.mean(o)<=.9*av(h) and sum(w)>=len(qs)/2 else "skip"
    if show: print(f"{label}: won {sum(w)} of {len(qs)}, {st.mean(o):.1f}% v {av(h):.1f}% [{h}], last 8: {sum(w[-8:])} -> {v}")
    return v
print("1. FROZEN FORMULA, rebuilt"); duel(CNT,main,"as frozen"); duel(CNT,main,"with three rivals I add",pool=1)
f3=[q for q in CNT if lead(q)>=5]; f2=[q for q in CNT if lead(q)<5]; duel(f3,main,"third month in print"); duel(f2,main,"two months only")
print("leave one out, verdict words:",sorted(duel([x for x in CNT if x!=q],main,"",False) for q in CNT)); no24=[q for q in CNT if q[:4]!="2019"]; duel(no24,main,"without 2019")
duel(CNT,lambda q:main(q) if q!="2024Q1" else weigh(ALL,q,False)*sum(past(q,i) for i in (1,2,3,4))/sum(Q(ALL,qb(q,i)) for i in (1,2,3,4)),"March 2024 on two months")
print("\n2. DOES THE LINE EQUAL REPORTED SALES? (no ratio, no fitting)")
X={r["quarter"]:float(r["kt"]) for r in rows("data/review_2020_21.csv")}; A={**{q:v[0] for q,v in S.items()},**X}
def look(name,qs,W=OWN):
    d=[(Q(W,q)-A[q],(Q(W,q)/A[q]-1)*100) for q in qs]; print(f"  {name}: {len(qs)} quarters, within 1 kt: {sum(abs(x)<=1 for x,_ in d)}, average gap {st.mean(abs(y) for _,y in d):.1f}%")
for q in sorted(A): priv(q,A[q],round(Q(OWN,q),1),round(Q(OWN,q)-A[q],1),round(Q(ALL,q)-A[q],1))
rng=lambda a,b:[q for q in sorted(A) if a<=q<=b]
look("Sep 2018 to Jun 2020",rng("2018Q3","2020Q2")); look("Sep 2020 to Dec 2021, never tabled by the tester (Jun 2021 not on file)",rng("2020Q3","2021Q4"))
look("2022 and 2023",rng("2022Q1","2023Q4")); look("Mar 2024 to Jun 2025",rng("2024Q1","2025Q2")); look("Sep 2025 to Sep 2026, confidential rows",rng("2025Q3","2026Q3")); look("all since Sep 2020",rng("2020Q3","2026Q3"))
look("  same quarters, all coal instead",rng("2020Q3","2026Q3"),ALL)
ok=0
for a,b in (("2019Q3","2019Q4"),("2020Q1","2020Q2")):
    src=a if Q(OWN,a)>A[a] else b; ex=Q(OWN,src)-A[src]; ok+=min(abs(w-ex) for m,c,k,w in RAW if m in ms(src) and w>5)<=.5; priv(a,b,src,ex)
print("  pairs where the whole gap is one listed cargo, counted by the company in the neighbouring quarter (to 0.5 kt):",ok,"of 2"); print("  quarters still unexplained: 1 (March 2019)")
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"data","typed_review_1.txt"),encoding="utf-8").read())  # typed figures, kept on our computer
cw=sorted(w for m,c,k,w in RAW if c=="9809000000" and m>="202507"); print("  confidential rows since Jul 2025: largest below the 5 kt line",round(max(w for w in cw if w<=5),2),"kt, smallest above",round(min(w for w in cw if w>5),1),"kt: any line from 1 to 36 kt picks the same",sum(w>5 for w in cw),"rows"); print("  confidential rows before Jul 2025, largest:",round(max(w for m,c,k,w in RAW if c=="9809000000" and m<"202507"),2),"kt")
print("\n3. TIMING: third month out before the report")
REP2=dict(REP); L={q:(REP2[q]-REL[ms(q)[2]]).days for q in REP2 if ms(q)[2] in REL}
for name,sel in (("December quarters",lambda q:q[5]=="4"),("other quarters, 2018 to 2023",lambda q:q[5]!="4" and q<"2024"),("other quarters, 2024 on",lambda q:q[5]!="4" and q>="2024")):
    v=[L[q] for q in sorted(L) if sel(q) and q!="2018Q3"]; print(f"  {name}: {len(v)}, five or more days: {sum(x>=5 for x in v)}, days {min(v)} to {max(v)}, middle {st.median(v)}")
duel(CNT,lambda q:weigh(OWN,q),"  new line, all 15 (after the score, cannot count)"); duel(f3,lambda q:weigh(OWN,q),"  new line, three months"); duel(f2,lambda q:weigh(OWN,q),"  new line, two months")
print("  filling the third month, customs only, all quarters Mar 2016 to Sep 2026 and December ones; average miss on the quarter:")
QS=[f"{y}Q{k}" for y in range(2016,2027) for k in (1,2,3,4) if f"{y}Q{k}"<="2026Q3"]
def fill(q,how):
    a,b,c=ms(q); W=lambda m:OWN.get(m,0)
    return W(a)+W(b)+{"nothing":0,"12-month average":sum(W(mb(b,i)) for i in range(12))/12,"24-month average":sum(W(mb(b,i)) for i in range(24))/24 if q>="2017Q2" else sum(W(mb(b,i)) for i in range(12))/12,"month before":W(b),"same month last year":W(mb(c,12)),"last quarter / 3":Q(OWN,qb(q,1))/3,
      "average quarter less the two months":max(0,sum(W(mb(b,i)) for i in range(12))/4-W(a)-W(b)),"half that, half 12-month average":.5*max(0,sum(W(mb(b,i)) for i in range(12))/4-W(a)-W(b))+.5*sum(W(mb(b,i)) for i in range(12))/12,
      "number of cargo rows x 52 kt (as if ships were counted)":52*sum(2 if w>75 else 1 for m,cc,k,w in RAW if m==c and w>5 and (cc.startswith("270112") or cc=="9809000000"))}[how]
for how in ("nothing","12-month average","24-month average","month before","same month last year","last quarter / 3","average quarter less the two months","half that, half 12-month average","number of cargo rows x 52 kt (as if ships were counted)"):
    e=lambda qs:st.mean(abs(fill(q,how)/Q(OWN,q)-1)*100 for q in qs if Q(OWN,q)); print(f"    {how}: {e(QS):.1f}% | December {e([q for q in QS if q[5]=='4']):.1f}% | since 2022 {e([q for q in QS if q>='2022']):.1f}%")
w=[w for m,c,k,w in RAW if m>="201801" and w>5 and (c.startswith("270112") or c=="9809000000")]; print("  cargo rows since 2018:",len(w),"middle",round(st.median(w)),"kt")

oth={m for m,c,k,w in RAW if m>="202201" and w>5 and c.startswith("2701") and not c.startswith("270112")}; print("  months since 2022 with a cargo of the other coal line:",len(oth),"of",len({m for m,*_ in RAW if m>="202201"}))
