"""KB Home, from the SEC data files (data.sec.gov): quarterly revenue and homes under construction, first filed values;
date of each results release (8-K item 2.02). Writes kbh.csv."""
import json, csv, datetime as dt
g=json.load(open("data/sec/facts_kbh.json",encoding="utf8"))["facts"]["us-gaap"]
D=dt.date.fromisoformat
def flows(tag):
    q,y={},{}
    for r in g[tag]["units"]["USD"]:
        if "start" not in r: continue
        n=(D(r["end"])-D(r["start"])).days
        key=(r["start"],r["end"]); b=q if n<100 else y
        if key not in b or r["filed"]<b[key][1]: b[key]=(r["val"],r["filed"],n)
    return q,y
out={}
for tag in ("RevenueFromContractWithCustomerExcludingAssessedTax","HomeBuildingRevenue","Revenues"):
    q,y=flows(tag)
    res={e:(v,f) for (s,e),(v,f,n) in q.items()}
    for (s,e),(v,f,n) in y.items():           # November quarter = year less the first nine months
        if n>350 and e not in res:
            nine=[w for (s2,e2),(w,f2,n2) in y.items() if s2==s and 260<n2<290]
            if nine: res[e]=(v-nine[0],f)
    out[tag]=res
wip={}
for r in g["InventoryHomesUnderConstruction"]["units"]["USD"]:
    if r["end"] not in wip or r["filed"]<wip[r["end"]][1]: wip[r["end"]]=(r["val"],r["filed"])
s=json.load(open("data/sec/sub_kbh.json",encoding="utf8"))["filings"]["recent"]
rel=sorted(d for f,d,i in zip(s["form"],s["filingDate"],s["items"]) if f=="8-K" and "2.02" in i)
rows=[]
for e in sorted(set(wip)|set(out["Revenues"])|set(out["HomeBuildingRevenue"])):
    if e<"2011-11": continue
    first=next((d for d in rel if 0<(D(d)-D(e)).days<75),"")
    a=[out[t].get(e,("",""))for t in out]
    rows.append([e,first,a[1][0],a[0][0],a[2][0],wip.get(e,("",""))[0],wip.get(e,("",""))[1]])
w=csv.writer(open("kbh.csv","w",newline="",encoding="utf8"))
w.writerow("quarter_end,results_8k,homebuilding_revenue,revenue_from_contracts,revenues_total,homes_under_construction,construction_first_filed".split(",")); w.writerows(rows)
for r in rows: print(r)
