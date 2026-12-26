"""Looked at after the first score; decides nothing."""
import score as s, statistics as st
C=[p for p in s.PERIODS if s.main(p) is not None and not s.odd(p)]; b=lambda p:s.base(p)
for nm,P in (("all counted",C),("without Q1 2014",[p for p in C if p!="2014Q1"]),("Q1 only without 2014",[p for p in C if p[-1]=="1" and p!="2014Q1"]),("Q4 only",[p for p in C if p[-1]=="4"]),("2024 on",[p for p in C if p>"2024"]),("before 2020",[p for p in C if p<"2020"])):
    h=s.R["outlook high, last-year share, added back"]
    print(nm,len(P),"main",round(s.avg(s.main,P),2),"plain middle",round(s.avg(b,P),2),"won",s.wins(s.main,b,P),"| hardest",round(s.avg(h,P),2),"won",s.wins(s.main,h,P),"| corr",round(st.correlation([s.snow(p) for p in P],[s.gap(p)/b(p) for p in P]),2))
print("snow correction, middle size % of base",round(st.median(abs(s.main(p)/b(p)-1)*100 for p in C),1))
print("nearness of wins and losses v hardest:",sorted((round(s.miss(s.main,p)-s.miss(s.R['outlook high, last-year share, added back'],p),1),p) for p in C))
for q in "41":
    d=[(s.dt.date.fromisoformat(s.REL[p])-s.cut(p)).days for p in C if p[-1]==q]; print("days from cut-off to results, quarter",q,min(d),st.median(d),max(d))
print("half-width of the November outlook against the quarter implied, %:",[(p,round((s.OUT[p][1]-s.OUT[p][0])/2/s.base(p)*100)) for p in C if p[-1]=="4"])
p="2026Q4"; print("Q4 2026: outlook implies",s.base(p,0),b(p),s.base(p,1),"B",s.learn(p,s.snow,s.gap))
