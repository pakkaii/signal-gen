"""data/landings.csv: 1,000 tonnes landed by quarter: Pelagia's plants, the nation, by species, with the last days left out. Prints no totals."""
import glob, json
import pandas as pd
F = json.load(open("frozen_choices.json", encoding="utf8"))["plants"]
d = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob("data/ex_*.parquet"))])
d["t"] = pd.to_datetime(d.date, format="%d.%m.%Y", errors="coerce")
d["v"] = pd.to_datetime(d.ver, format="%d.%m.%Y", errors="coerce")
print("rows without landing date:", int(d.t.isna().sum()))
d = d[d.t.notna() & (d.t.dt.year >= 2014) & (d.use == "1")]
d["w"] = d.rw / 1e6
P = d.t.dt.to_period("Q"); d["q"] = P.astype(str); d["left"] = (P.dt.end_time.dt.normalize() - d.t).dt.days
y = d.t.dt.year
own = d.plant.isin(F["all years"])
for p, r in F.items():
    if p != "all years": own |= (d.plant == p) & y.between(*r)
nor = d.land == "NOR"; own &= nor
n = d.spn.fillna("").str.lower()
mac, nvg = n == "makrell", n == "norsk vårgytende sild"
main = mac | n.str.contains("sild") & ~n.str.contains("strømsild|vassild") | n.str.contains("lodde")
late = d.v > P.dt.end_time.dt.normalize() + pd.Timedelta(days=10)
s = lambda m: d[m].groupby("q").w.sum()
o = pd.DataFrame({"own": s(own), "own3": s(own & (d.left >= 3)), "own10": s(own & (d.left >= 10)), "nat": s(nor), "natmain": s(nor & main), "natall": s(d.w > -1),
                  "natmac": s(nor & mac), "natnvg": s(nor & nvg), "ownlate": s(own & late), "ownslip1": s(own & (d.typ == "1"))}).fillna(0).round(4)
o.index.name = "quarter"; o.to_csv("data/landings.csv", lineterminator="\n"); print(len(o), "quarters", o.index[0], o.index[-1])
