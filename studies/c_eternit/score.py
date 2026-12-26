"""Scores the frozen forecasts. Inputs: figures.csv (quarter, tonnes_k, release_date, ...) and customs.csv (month, kg). Optional plan.csv (quarter, reading, forecast)."""
import csv,os,sys
sys.stdout.reconfigure(encoding="utf-8")
F={r["quarter"]:float(r["tonnes_k"]) for r in csv.DictReader(open("figures.csv",encoding="utf-8")) if r["tonnes_k"]}
C={r["month"]:float(r["kg"])/1e6 for r in csv.DictReader(open("customs.csv",encoding="utf-8"))}
qs=[f"{y}Q{q}" for y in range(2011,2027) for q in range(1,5)]
def back(q,n): return qs[qs.index(q)-n] if qs.index(q)-n>=0 else None
def months(q): y,k=int(q[:4]),int(q[5]); return [f"{y}-{m:02d}" for m in range(3*k-2,3*k+1)]
def cu(q):
    if q is None or int(q[:4])<2014: return None
    return sum(C.get(m,0) for m in months(q))
def f(q): return F.get(q) if q else None
def safe(g):
    try: return g()
    except (TypeError,ZeroDivisionError): return None
def fc(q):
    b=[back(q,i) for i in range(0,9)]; r4=[f(x) for x in b[1:5]]; c4=[cu(x) for x in b[1:5]]; m=months(q)
    pm=months(b[1])[2]
    return {"OURS":safe(lambda:cu(q)),
     "S1_last_ratio":safe(lambda:cu(q)*f(b[1])/cu(b[1])),
     "S2_four_ratio":safe(lambda:cu(q)*sum(r4)/sum(c4)),
     "S3_half_month_later":safe(lambda:.5*C.get(pm,0)+C.get(m[0],0)+C.get(m[1],0)+.5*C.get(m[2],0)),
     "R1_last_quarter":f(b[1]),"R2_year_ago":f(b[4]),
     "R3_year_ago_x_growth":safe(lambda:f(b[4])*f(b[1])/f(b[5])),
     "R4_half_half":safe(lambda:(f(b[1])+f(b[4]))/2),
     "R5_last_four":safe(lambda:sum(r4)/4),
     "R6_two_year_same_quarter":safe(lambda:(f(b[4])+f(b[8]))/2),
     "I1_year_ago_x_customs":safe(lambda:f(b[4])*cu(q)/cu(b[4]))}
DEC=["R1_last_quarter","R2_year_ago","R3_year_ago_x_growth","R4_half_half","R5_last_four"]
T={q:fc(q) for q in qs if f(q)}
if os.path.exists("plan.csv"):
    for r in csv.DictReader(open("plan.csv",encoding="utf-8")):
        if r["quarter"] in T: T[r["quarter"]]["R7_"+r["reading"]]=float(r["forecast"])
ok=[q for q in T if q>="2015" and T[q]["OURS"] is not None and all(T[q][d] is not None for d in DEC)]
L19=[q for q in ok if q[:4]=="2019"]; COUNT=[q for q in ok if (q[:4]<"2019" and q[:4]>"2014") or q[:4]>"2023"]
miss=lambda q,k:abs(T[q][k]/F[q]-1)*100
def avg(Q,k): return sum(miss(q,k) for q in Q)/len(Q)
hard=min(DEC,key=lambda k:avg(COUNT,k))
allk=sorted({k for q in ok for k in T[q]},key=lambda k:("OSRI".index(k[0]),k))
def table(name,Q):
    if not Q: print("\n##",name,": none"); return
    print(f"\n## {name}: {len(Q)} quarters")
    for k in allk:
        S=[q for q in Q if T[q].get(k) is not None]
        if not S: continue
        w=sum(miss(q,"OURS")<miss(q,k) for q in S); h=sum(miss(q,k)<miss(q,hard) for q in S)
        print(f"  {k:28s} n {len(S):2d}  miss {avg(S,k):6.2f}%   ours on the same {avg(S,'OURS'):5.2f}%, ours closer {w} of {len(S)}   | beats {hard}: {h} of {len(S)}")
print("Hardest rival on the counted quarters:",hard)
table("Counted (outside 2020 to 2023, without 2019)",COUNT); table("Last eight counted",COUNT[-8:])
table("2015 to 2018",[q for q in COUNT if q<"2019"]); table("2024 on",[q for q in COUNT if q>"2023"])
table("Counted without quarters seen before",[q for q in COUNT if q not in("2026Q3","2025Q3")])
table("Counted plus 2019 where printed",sorted(COUNT+L19)); table("2020 to 2023, information",[q for q in ok if "2020"<=q[:4]<="2023"]); table("All",ok)
d=[q for q in COUNT if F[q]!=f(back(q,1))]
print("\nDirection against last quarter:",sum((T[q]["OURS"]>f(back(q,1)))==(F[q]>f(back(q,1))) for q in d),"of",len(d))
w=sum(miss(q,"OURS")<miss(q,hard) for q in COUNT); w8=sum(miss(q,"OURS")<miss(q,hard) for q in COUNT[-8:]); a,b=avg(COUNT,"OURS"),avg(COUNT,hard); n=len(COUNT)
v="too few quarters" if n<12 else "worth building" if w>=.7*n and w8>=5 and a<b else "build with caution" if a<=.9*b and w>=.5*n else "skip"
print(f"\nVERDICT BY THE BAR: {v}  ({w} of {n}, last eight {w8}, {a:.2f}% against {b:.2f}%)")
def ver(Q):
    H=min(DEC,key=lambda k:avg(Q,k)); w=sum(miss(q,"OURS")<miss(q,H) for q in Q); w8=sum(miss(q,"OURS")<miss(q,H) for q in Q[-8:]); a,b=avg(Q,"OURS"),avg(Q,H); n=len(Q)
    return "worth building" if w>=.7*n and w8>=5 and a<b else "build with caution" if a<=.9*b and w>=.5*n else "skip"
import collections
print("Leaving out any one quarter:",dict(collections.Counter(ver([x for x in COUNT if x!=q]) for q in COUNT)))
if "--quarters" in sys.argv:
    print("\nquarter  reported  ours   gap%   hardest gap%  customs/reported")
    for q in ok: print(q,f"{F[q]:8.1f} {T[q]['OURS']:7.1f} {(T[q]['OURS']/F[q]-1)*100:7.1f} {(T[q][hard]/F[q]-1)*100:8.1f}","" if q in COUNT else "(not counted)")
