"""Extra looks made after the score (they do not change the verdict)."""
import os,sys
_o=sys.stdout; sys.stdout=open(os.devnull,"w"); import score as s; sys.stdout=_o
q24=[q for q in s.COUNT if q>"2023"]; old=[q for q in s.COUNT if q<"2019"]
for n,Q in (("2015-18",old),("2020-23",[q for q in s.ok if "2020"<=q[:4]<="2023"]),("2024 on",q24)):
    a=sum(s.F[q] for q in Q); c=sum(s.cu(q) for q in Q); print(n,"customs total / reported total",round(c/a,3),"mean signed gap %",round(sum(s.T[q]["OURS"]/s.F[q]-1 for q in Q)/len(Q)*100,1))
for y in range(2014,2027):
    Q=[f"{y}Q{k}" for k in range(1,5) if s.f(f"{y}Q{k}")]
    if Q: print(y,len(Q),"quarters: reported",round(sum(s.F[q] for q in Q),1),"customs",round(sum(s.cu(q) for q in Q),1),"ratio",round(sum(s.cu(q) for q in Q)/sum(s.F[q] for q in Q),3))
print("hardest per era:",{n:min(s.DEC,key=lambda k:s.avg(Q,k)) for n,Q in (("old",old),("2024 on",q24),("last 8",s.COUNT[-8:]))})
for drop in (["2026Q1"],["2026Q1","2026Q2"],["2025Q1"],["2025Q1","2026Q1"]):
    Q=[q for q in s.COUNT if q not in drop]; H=min(s.DEC,key=lambda k:s.avg(Q,k)); print("without",drop,"ours",round(s.avg(Q,"OURS"),2),H,round(s.avg(Q,H),2),sum(s.miss(q,"OURS")<s.miss(q,H) for q in Q),"of",len(Q))
# monthly 2026 Q2 comparison
print("Apr-Jun 2026 sold by month 7.524 15.093 14.764; customs",[round(s.C.get(m,0),2) for m in s.months("2026Q2")])
# best fixed shift, information
for w in (0,.25,.5,.75,1):
    def g(q): m=s.months(q); pm=s.months(s.back(q,1))[2]; return w*s.C.get(pm,0)+s.C.get(m[0],0)+s.C.get(m[1],0)+(1-w)*s.C.get(m[2],0)
    print("shift",w,"month: miss",*[round(sum(abs(g(q)/s.F[q]-1) for q in Q)/len(Q)*100,2) for Q in (s.COUNT,old,q24)])
m=[abs(s.F[q]/s.f(s.back(q,1))-1) for q in s.COUNT]; big=sorted(s.COUNT,key=lambda q:-abs(s.F[q]/s.f(s.back(q,1))-1))[:9]
print("nine biggest moves",sorted(big),"ours",round(s.avg(big,"OURS"),1),s.hard,round(s.avg(big,s.hard),1),"won",sum(s.miss(q,"OURS")<s.miss(q,s.hard) for q in big)); sm=[q for q in s.COUNT if q not in big]; print("other quarters: ours",round(s.avg(sm,"OURS"),1),round(s.avg(sm,s.hard),1),"won",sum(s.miss(q,"OURS")<s.miss(q,s.hard) for q in sm),"of",len(sm))
import csv,datetime as d
R={r["quarter"]:r["release_date"] for r in csv.DictReader(open("figures.csv",encoding="utf-8"))}
L={}
for q in s.COUNT:
    y,k=int(q[:4]),int(q[5]); f=d.date(y+(k==4),1 if k==4 else 3*k+1,8)
    if q=="2018Q1": f=d.date(2018,4,28)
    p=d.date.fromisoformat(R[s.back(q,1)]); assert p<f,(q,p,f); L[q]=(d.date.fromisoformat(R[q])-f).days
v=sorted(L.values()); print("lead days min/median/max",v[0],v[len(v)//2],v[-1],"| Q1-Q3 median",sorted(x for q,x in L.items() if q[5]!="4")[10],"Q4",[x for q,x in L.items() if q[5]=="4"])
Q=s.COUNT[-8:]
for n,Q in (("2024 on",q24),("last 8",s.COUNT[-8:])): print(n,{k:(round(s.avg(Q,k),1),sum(s.miss(q,"OURS")<s.miss(q,k) for q in Q)) for k in s.DEC})
# After-the-fact idea, never named beforehand: goods sold ahead of customs last quarter come off this quarter
def carry(q):
    b=s.back(q,1); return s.cu(q)+(s.cu(b)-s.F[b])
for n,Q in (("counted",s.COUNT),("2015-18",old),("2024 on",q24),("last 8",s.COUNT[-8:])): print("AFTER THE FACT customs plus last quarter's gap:",n,round(sum(abs(carry(q)/s.F[q]-1) for q in Q)/len(Q)*100,2),"closer than",s.hard,sum(abs(carry(q)/s.F[q]-1)*100<s.miss(q,s.hard) for q in Q),"of",len(Q))
g=[s.cu(q)-s.F[q] for q in s.COUNT]; print("gaps in thousand tonnes",[(q,round(x,1)) for q,x in zip(s.COUNT,g)])
q="2026Q4"; print("Oct+Nov 2026 customs",s.C["2026-10"]+s.C["2026-11"])
# Part-quarter forecast (first two months x 1.5), known one month earlier; made after the score, information only
def part(q): m=s.months(q); return (s.C.get(m[0],0)+s.C.get(m[1],0))*1.5
def swap(q): m=s.months(q); a=s.months(s.back(q,4)); return s.C.get(m[0],0)+s.C.get(m[1],0)+s.C.get(a[2],0)
for nm,fn in (("two months x 1.5",part),("two months + last year's third",swap)):
    for n,Q in (("counted",s.COUNT),("2024 on",q24)): print("AFTER THE FACT",nm,n,"miss",round(sum(abs(fn(q)/s.F[q]-1) for q in Q)/len(Q)*100,1),"closer than",s.hard,sum(abs(fn(q)/s.F[q]-1)*100<s.miss(q,s.hard) for q in Q),"of",len(Q))
print("Oct to Dec 2026 now:",round(part(q),1),round(swap(q),1)); f=s.fc(q); print({k:round(v,1) for k,v in f.items() if k[0]=="R"})
