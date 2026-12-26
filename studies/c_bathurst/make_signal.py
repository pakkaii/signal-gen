"""make_signal.py: monthly coal weight leaving Lyttelton, thousand tonnes, from data/coal_conf_rows.csv (made by make_customs_rows.py). Rule fixed from customs files alone.
Writes signal.csv: month, coal_code_kt (HS 2701), confidential_kt (code 9809000000, one country in one month above 5,000 t, from July 2025), total_kt, status."""
import csv, collections
g=lambda r:float((r["Total Gross Weight"] or "0").replace(",",""))/1e6
C=collections.Counter(); X=collections.Counter(); S={}
for r in csv.DictReader(open("data/coal_conf_rows.csv",encoding="utf-8")):
    if r["NZ Port"]!="Christchurch Seaport (Lyttelton)": continue
    m,h=r["Month"],r["Harmonised System Code"]
    if h.startswith("2701"): C[m]+=g(r); S[m]=r["Status"]
    elif h=="9809000000":
        S[m]=r["Status"]
        if g(r)>5: assert m>="202507"; X[m]+=g(r)
M=[f"{y}{k:02d}" for y in range(2015,2027) for k in range(1,13) if f"{y}{k:02d}"<="202610"]
with open("signal.csv","w",newline="") as h:
    w=csv.writer(h); w.writerow(["month","coal_code_kt","confidential_kt","total_kt","status"])
    for m in M: w.writerow([m,round(C[m],1),round(X[m],1),round(C[m]+X[m],1),S.get(m,"")])
