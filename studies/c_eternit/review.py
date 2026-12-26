"""Independent rebuild. Inputs: data/2524_YYYY.json (raw customs answers) and tonnages the reviewer read in the saved releases.
Does not read figures.csv, customs.csv or plan.csv except in section 1, to compare them. Run: python review.py > out_review.txt"""
import csv,datetime as dt,glob,itertools,json,random,re,subprocess,sys
sys.stdout.reconfigure(encoding="utf-8")
# export, home, total (thousand tonnes) read from the sales chart of each quarter's own release
SPLIT="""2015Q1 32,8 37,2 70,0|2015Q2 29,8 37,0 66,8|2015Q3 23,3 34,4 57,7|2015Q4 19,9 31,7 51,6|2016Q1 19,7 32,6 52,3|2016Q2 21,4 26,2 47,6
2016Q3 20,7 23,6 44,3|2016Q4 19,9 18,5 38,4|2017Q1 21,8 16,7 38,5|2017Q2 30,3 9,1 39,4|2017Q3 24,4 5,6 30,0|2017Q4 32,1 4,3 36,4
2018Q1 29,7 2,5 32,2|2018Q2 22,5 1,6 24,1|2018Q3 25,8 2,6 28,4|2018Q4 31,6 2,8 34,4""".replace("\n","|").split("|")
num=lambda s:float(s.replace(",","."))
F={}
def text(q): return subprocess.run(["pdftotext","-layout","-enc","UTF-8",f"data/rel/{q}.pdf","-"],capture_output=True).stdout.decode("utf8","replace")
print("## 1. Reported tonnes against the releases")
bad=0
for r in SPLIT:
    q,x,h,t=r.split(); F[q]=num(x); w=text(q); ok=all(re.search(rf"(?<![\d.,]){s}(?!\d)",w) for s in (x,h,t)) and abs(num(x)+num(h)-num(t))<.051
    bad+=not ok
    if not ok: print("  CHECK",r)
print("  2015 to 2018: 16 releases; export, home and total all in the text and export + home = total:",16-bad,"of 16")
# base years, eight bottom bars of the chart in the release of 12 March 2015
for q,v in zip([f"{y}Q{k}" for y in (2013,2014) for k in range(1,5)],"22,8 34,7 31,9 32,6 33,0 31,8 33,9 34,3".split()): F[q]=num(v)
print("  2013 and 2014 bars add to",round(sum(F[f"2013Q{k}"] for k in range(1,5)),1),round(sum(F[f"2014Q{k}"] for k in range(1,5)),1),"printed 121.9 and 133.0")
F["2019Q1"]=15.8; F["2019Q2"]=F["2019Q3"]=0.
F.update({"2020Q2":18.0,"2020Q3":22.0,"2020Q4":29.3,"2021Q1":35.1})
# tonnes read by eye from the page picture of each release, with the running total printed beside them
PIC={"2021Q2":49781,"2021Q3":36357,"2021Q4":37183,"2022Q1":40710,"2022Q2":54808,"2022Q3":49628,"2022Q4":48914,"2023Q1":46385,"2023Q2":47510,"2023Q3":49095,"2023Q4":45823,
 "2024Q1":38568,"2024Q2":40909,"2024Q3":50321,"2024Q4":37092,"2025Q1":30268,"2025Q2":47158,"2025Q3":53257,"2025Q4":38269,"2026Q1":22126,"2026Q2":37381,"2026Q3":46198}
F.update({q:v/1000 for q,v in PIC.items()})
s=lambda *a:sum(PIC[q] for q in a)
for n,got,pr in (("2022",s(*[f"2022Q{k}" for k in range(1,5)]),194060),("2023",s(*[f"2023Q{k}" for k in range(1,5)]),188813),("half 2024",s("2024Q1","2024Q2"),79477),("nine months 2024",s("2024Q1","2024Q2","2024Q3"),129798),
 ("2024",s(*[f"2024Q{k}" for k in range(1,5)]),166890),("2025",s(*[f"2025Q{k}" for k in range(1,5)]),168951),("nine months 2025",s("2025Q1","2025Q2","2025Q3"),130683),("nine months 2026",s("2026Q1","2026Q2","2026Q3"),105704)):
    print(f"  {n}: adds to {got}, printed {pr}, difference {got-pr}")
G={r["quarter"]:r for r in csv.DictReader(open("figures.csv",encoding="utf-8"))}
print("  figures.csv rows with tonnes:",sum(bool(r["tonnes_k"]) for r in G.values()),"; different from mine:",[q for q,r in G.items() if r["tonnes_k"] and abs(float(r["tonnes_k"])-F.get(q,-9))>1e-9])

C={}; other=[]
for p in sorted(glob.glob("data/2524_*.json")):
    for x in json.load(open(p,encoding="utf-8"))["data"]["list"]:
        assert x["headingCode"]=="2524"
        m=f"{x['year']}-{x['monthNumber']}"
        if x["noMunMinsgUf"].startswith("Mina"): assert m not in C; C[m]=int(x["metricKG"])/1e6
        else: other.append((m,x["noMunMinsgUf"],x["metricKG"]))
T={r["month"]:int(r["kg"])/1e6 for r in csv.DictReader(open("customs.csv",encoding="utf-8"))}
print("  customs months",len(C),"; same as customs.csv:",T==C,"; other towns:",other)
allm=[f"{y}-{m:02d}" for y in range(2014,2027) for m in range(1,13)]; print("  months with no row:",[m for m in allm if m not in C and m<"2026-12"])

Q=[f"{y}Q{k}" for y in range(2012,2027) for k in range(1,5)]; ix={q:i for i,q in enumerate(Q)}
B=lambda q,n:F.get(Q[ix[q]-n])
def mon(q): y,k=int(q[:4]),int(q[5]); return [f"{y}-{m:02d}" for m in range(3*k-2,3*k+1)]
def cu(q): return sum(C.get(m,0) for m in mon(q))
def div(a,b): return a/b if None not in (a,b) and b else None
RIV={"last quarter":lambda q:B(q,1),"year ago":lambda q:B(q,4),
 "year ago x latest growth":lambda q:B(q,4)*B(q,1)/B(q,5),"half and half":lambda q:(B(q,1)+B(q,4))/2,"last four":lambda q:sum(B(q,i) for i in range(1,5))/4,
 "same quarter, two years":lambda q:(B(q,4)+B(q,8))/2}
def go(g,q):
    try: return g(q)
    except (TypeError,ZeroDivisionError): return None
OLD=[q for q in Q if "2015"<=q<"2019"]; NEW=[q for q in Q if q>="2024" and q in F]; CT=OLD+NEW
e=lambda f,q:abs(f/F[q]-1)*100
def line(n,g,S,base=cu):
    S=[q for q in S if go(g,q) is not None]; a=sum(e(base(q),q) for q in S)/len(S); b=sum(e(g(q),q) for q in S)/len(S); w=sum(e(base(q),q)<e(g(q),q)-1e-12 for q in S)
    return len(S),a,b,w
def show(n,g,S):
    k,a,b,w=line(n,g,S); print(f"  {n:46s} n {k:2d}  ours {a:5.2f}%  rival {b:5.2f}%  ours closer {w} of {k}")
def bar(S,riv=None):
    riv=riv or {k:v for k,v in RIV.items() if "two years" not in k}; H=min(riv,key=lambda n:line(n,riv[n],S)[2]); k,a,b,w=line(H,riv[H],S); w8=line(H,riv[H],S[-8:])[3]
    v="too few" if k<12 else "worth building" if w>=.7*k and w8>=5 and a<b else "caution" if a<=.9*b and w>=.5*k else "skip"
    return v,H,k,round(a,2),round(b,2),w,w8
print("\n## 2. Scores from raw files")
for n,S in (("counted",CT),("2015 to 2018",OLD),("2024 on",NEW),("last eight",CT[-8:]),("counted plus early 2019",sorted(CT+["2019Q1"])),("July 2021 to 2023",[q for q in Q if "2021Q3"<=q<"2024"])):
    print(n); [show(k,g,S) for k,g in RIV.items()]
allq=[q for q in Q if q>="2015" and q in F and F[q] and all(go(g,q) is not None for k,g in RIV.items() if "two years" not in k)]
print("all",len(allq),"quarters:"); [show(k,g,allq) for k,g in RIV.items()]
print("  bar, counted:",bar(CT)); print("  bar, with early 2019:",bar(sorted(CT+["2019Q1"]))); print("  bar, all quarters:",bar(allq))
print("  2024 on, by the wording of the bar (11 quarters is under 12, so for information):",bar(NEW))
print("  last eight against the hardest rival of those eight:",bar(CT[-8:]))
from collections import Counter
print("  leave one quarter out:",Counter(bar([x for x in CT if x!=q])[0] for q in CT))
for y in sorted({q[:4] for q in CT}): print("  leave out",y,bar([q for q in CT if q[:4]!=y]))
print("  direction against last quarter:",sum((cu(q)>B(q,1))==(F[q]>B(q,1)) for q in CT),"of",len(CT))
print("  signed gaps since 2024, %:",[(q,round((cu(q)/F[q]-1)*100,1)) for q in NEW])
print("  July to Dec 2018 and Jan to Mar 2019: reported",[F[q] for q in ("2018Q3","2018Q4","2019Q1")],"customs",[round(cu(q),1) for q in ("2018Q3","2018Q4","2019Q1")],"sums",round(sum(F[q] for q in ("2018Q3","2018Q4","2019Q1")),1),round(sum(cu(q) for q in ("2018Q3","2018Q4","2019Q1")),1))

print("\n## 3. Rivals added by the review, AFTER the score")
names=[k for k in RIV]; MIX={}
for a,b in itertools.combinations(names,2): MIX[f"half {a} + half {b}"]=lambda q,a=a,b=b:(RIV[a](q)+RIV[b](q))/2
def med(q): v=sorted(RIV[n](q) for n in names[:5]); return v[2]
MIX["middle of the five rivals"]=med; MIX["average of the five rivals"]=lambda q:sum(RIV[n](q) for n in names[:5])/5
MIX["year ago x growth of last four quarters"]=lambda q:B(q,4)*sum(B(q,i) for i in range(1,5))/sum(B(q,i) for i in range(5,9))
MIX["last quarter x last year's step"]=lambda q:B(q,1)*B(q,4)/B(q,5)
MIX["last two quarters' average"]=lambda q:(B(q,1)+B(q,2))/2
for n,S in (("counted",CT),("2024 on",NEW),("last eight",CT[-8:])):
    R=sorted(MIX,key=lambda k:line(k,MIX[k],S)[2]); print(n,"- five hardest of",len(R)); [show(k,MIX[k],S) for k in R[:5]]
print("fewest wins for ours, counted:",sorted((line(k,g,CT)[3],k) for k,g in {**RIV,**MIX}.items())[:4])
print("Company plan of 12 March 2025 (45 a quarter, 180 for 2025)")
Y24=sum(F[f"2024Q{k}"] for k in range(1,5)); P25=[f"2025Q{k}" for k in range(1,5)]; P7=P25+["2026Q1","2026Q2","2026Q3"]
def left(q,seasonal):
    k=int(q[5]); r=180-sum(F[f"2025Q{i}"] for i in range(1,k)); return r*F[f"2024Q{k}"]/sum(F[f"2024Q{i}"] for i in range(k,5)) if seasonal else r/(5-k)
PLAN={"45 a quarter":(lambda q:45.,P7),"45 a quarter, 2025 only":(lambda q:45.,P25),"180 less done, spread evenly":(lambda q:left(q,0),P25),
 "180 less done, spread like 2024":(lambda q:left(q,1),P25),"year ago x (180 / 2024 total)":(lambda q:B(q,4)*180/Y24,P25),
 "same, carried into 2026":(lambda q:B(q,4)*180/sum(F[f"{int(q[:4])-1}Q{k}"] for k in range(1,5)),P7)}
for n,(g,S) in PLAN.items(): show(n,g,S)
g=PLAN["year ago x (180 / 2024 total)"][0]; print("  by quarter, plan growth on year ago against ours:",[(q,round(g(q),1),round(cu(q),1),F[q]) for q in P25])
show("same reading without Jan to Mar 2025",g,P25[1:]); show("year ago alone, 2025",RIV["year ago"],P25); show("half year ago, half 45, 2025",lambda q:(B(q,4)+45)/2,P25)
for tot in (170,175,180,185,190): show(f"year ago x ({tot} / 2024 total)",lambda q:B(q,4)*tot/Y24,P25)
show("mine capacity, 300 a year / 4 (Q4 2014 release)",lambda q:75.,CT)
print("  June 2026 pace (7.524, 15.093, 14.764 printed 11 August 2026) for July to Sept 2026: 3 x May-June average =",round(1.5*(15.093+14.764),1),"reported 46.2, ours",round(cu("2026Q3"),1))

print("\n## 4. Timing and revised data")
D={q:dt.date.fromisoformat(r["release_date"]) for q,r in G.items() if r["release_date"]}
L=[]
for q in CT:
    y,k=int(q[:4]),int(q[5]); f=dt.date(y+(k==4),1 if k==4 else 3*k+1,8)
    if D[Q[ix[q]-1]]>=f: print("  base printed after the 8th:",q,D[Q[ix[q]-1]]); f=D[Q[ix[q]-1]]+dt.timedelta(1)
    L.append(((D[q]-f).days,q))
print("  lead: shortest",min(L),"middle",sorted(L)[len(L)//2],"longest",max(L))
random.seed(1)
for sd in (2,5,10,15):
    v=Counter(); m=[]
    for _ in range(2000):
        n={q:cu(q)*random.gauss(1,sd/100) for q in CT}; H=RIV["half and half"]; a=sum(e(n[q],q) for q in CT)/27; b=sum(e(H(q),q) for q in CT)/27; w=sum(e(n[q],q)<e(H(q),q) for q in CT); v["caution or better" if a<=.9*b and w>=14 else "skip"]+=1; m.append(a)
    print(f"  customs quarter off by a random {sd}% : our miss {sum(m)/2000:.1f}%, caution or better in {v['caution or better']/20:.0f}% of tries")
print("  first prints too low by the same share every quarter:",[(p,round(sum(e(cu(q)*(1-p/100),q) for q in CT)/27,1),sum(e(cu(q)*(1-p/100),q)<e(RIV['half and half'](q),q) for q in CT)) for p in (0,2,5,10)])
print("  third month missing, first two x 1.5: our miss",round(sum(e(1.5*sum(C[m] for m in mon(q)[:2]),q) for q in CT)/27,1),"%")

print("\n## 5. Does revenue follow the tonnes, and is the segment big enough?")
# R$ million: chrysotile revenue and group net revenue in the quarter's own release; 2015 to 2018 export revenue only
# (some 2017 and 2018 quarters are the printed running total less the one before; Jan to Mar 2018 is the year before plus the printed 31.2%)
EXP={"2015Q1":(50.6,252.719),"2015Q2":(52.2,236.422),"2015Q3":(48.7,244.986),"2015Q4":(43.6,240.745),"2016Q1":(39.6,228.922),"2016Q2":(35.2,203.708),"2016Q3":(31.4,204.309),"2016Q4":(28.0,190.336),
 "2017Q1":(27.8,167.699),"2017Q2":(39.6,163.468),"2017Q3":(33.3,169.760),"2017Q4":(38.7,164.763),"2018Q1":(36.5,129.227),"2018Q2":(30.0,118.115),"2018Q3":(35.4,141.681),"2018Q4":(43.7,147.882),
 "2024Q1":(78.025,266.666),"2024Q2":(90.370,276.460),"2024Q3":(119.458,331.992),"2024Q4":(96.907,286.634),"2025Q1":(69.774,283.416),"2025Q2":(108.968,280.122),"2025Q3":(111.276,319.320),"2025Q4":(82.954,276.602),"2026Q1":(49.416,262.011),"2026Q2":(76.036,293.551),"2026Q3":(95.548,322.588)}
sh={q:a/b*100 for q,(a,b) in EXP.items()}
for y in sorted({q[:4] for q in EXP}): S=[q for q in EXP if q[:4]==y]; print(f"  {y}: share of group revenue {sum(EXP[q][0] for q in S)/sum(EXP[q][1] for q in S)*100:.1f}%  revenue per tonne R$ {sum(EXP[q][0] for q in S)/sum(F[q] for q in S)*1000:.0f}")
print("  quarters under 15%:",[(q,round(v,1)) for q,v in sh.items() if v<15])
def corr(x,y): mx,my=sum(x)/len(x),sum(y)/len(y); return sum((a-mx)*(b-my) for a,b in zip(x,y))/(sum((a-mx)**2 for a in x)*sum((b-my)**2 for b in y))**.5
for n,S in (("2015 to 2018",OLD[1:]),("2024 on",NEW[1:])):
    x=[F[q]/B(q,1)-1 for q in S]; y=[EXP[q][0]/EXP[Q[ix[q]-1]][0]-1 for q in S]
    print(f"  {n}: change on the quarter, tonnes against revenue: correlation {corr(x,y):.2f}, same direction {sum(a*b>0 for a,b in zip(x,y))} of {len(S)}")

print("\n## 6. Next forecast"); a,b,d=C["2026-10"],C["2026-11"],C["2025-12"]; q="2026Q4"
print("  Oct + Nov",round(a+b,2),"| plus last December",round(a+b+d,1),"| plus the average of the two",round(1.5*(a+b),1)); print("  rivals",{k:round(go(g,q),1) for k,g in RIV.items()})
for n,h in (("x 1.5",lambda q:1.5*sum(C[m] for m in mon(q)[:2])),("+ last year's third month",lambda q:sum(C[m] for m in mon(q)[:2])+C.get(mon(Q[ix[q]-4])[2],0))): print("  two-month forecast",n,"miss since 2024",round(sum(e(h(q),q) for q in NEW)/11,1))
