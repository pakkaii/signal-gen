"""explore3.py: customs file only. Value per tonne and size of confidential rows at Lyttelton, and coal's value per tonne."""
import csv, collections, statistics as st
R=[r for r in csv.DictReader(open("data/coal_conf_rows.csv",encoding="utf-8")) if "yttelton" in r["NZ Port"]]
g=lambda r,k:float((r[k] or "0").replace(",",""))
t=lambda r:g(r,"Total Gross Weight")/1e6; v=lambda r:g(r,"Total Exports ($NZD fob)")
c=[r for r in R if r["Harmonised System Code"]=="9809000000"]; coal=[r for r in R if r["Harmonised System Code"].startswith("2701")]
old=sorted((t(r) for r in c if r["Month"]<"202507"),reverse=True); print("largest confidential rows before Jul 2025, kt:",[round(x,2) for x in old[:6]])
new=sorted(((t(r),v(r)/t(r)/1e3 if t(r) else 0,r["Month"],r["Country"],r["Status"]) for r in c if r["Month"]>="202507"),reverse=True)
print("confidential rows from Jul 2025 >0.5 kt: kt, NZD/t, month, country")
for x in new:
    if x[0]>.5: print("%7.1f %7.0f %s %s %s"%x)
print("coal rows from 2024: kt, NZD/t")
for r in coal:
    if r["Month"]>="202401" and t(r)>.5: print("%7.1f %7.0f %s %s %s"%(t(r),v(r)/t(r)/1e3,r["Month"],r["Country"],r["Harmonised System Description"][:30]))
print("small coal rows (<5kt) since 2018:",[(r["Month"],round(t(r),2)) for r in coal if t(r)<5 and r["Month"]>"2018"])
# do non-bulk confidential weights at Lyttelton change in July 2025?
s=collections.Counter()
for r in c: s[r["Month"]]+=t(r) if t(r)<5 else 0
print("small confidential total, kt a month:", [(m,round(s[m],2)) for m in sorted(s) if m>="202407"])
