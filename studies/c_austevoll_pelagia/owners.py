"""Who owned each plant: share of the herring-body weight at each plant that carries Pelagia's company number, by year. Shares only, no tonnes."""
import glob, re
import pandas as pd
PEL = "989094823"
d = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob("data/ex_*.parquet"))])
d["y"] = d.date.str[6:10]
d = d[(d.lag == "8")]
print("share of weight with a buyer's number, a plant number, by landing year")
g = d.groupby("y")
print(pd.DataFrame({"buyer": g.apply(lambda x: x.rw[x.buyer != ""].sum() / x.rw.sum()), "plant": g.apply(lambda x: x.rw[x.plant != ""].sum() / x.rw.sum()),
                    "plant_if_norway": g.apply(lambda x: x.rw[(x.plant != "") & (x.land == "NOR")].sum() / x.rw[x.land == "NOR"].sum()),
                    "norway": g.apply(lambda x: x.rw[x.land == "NOR"].sum() / x.rw.sum()), "PelagiaId": g.apply(lambda x: x.rw[x.buyer == PEL].sum() / x.rw.sum())}).round(3))
d["pel"] = d.rw * (d.buyer == PEL)
d["fill"] = d.rw * (d.buyer != "")
cand = d.groupby("plant")[["pel"]].sum()
known = set("R150 SF104 SF189 SF72 N1036 N830 M314 T212 R79 R131 F633 SF225 H50 300061 600106 400036 100081 R13 1000857 600049 800078".split())
cand = sorted(set(cand[cand.pel > 0].index) | known)
for use in ("1", "2"):
    x = d[(d.use == use) & d.plant.isin(cand)]
    a = x.groupby(["plant", "y"])[["pel", "fill", "rw"]].sum()
    s = (100 * a.pel / a.fill).round(0).unstack()
    w = (100 * a.rw / d[d.use == use].groupby("y").rw.sum()).round(1).unstack()
    print("use", use, "- Pelagia's part of the weight with a buyer's number, %"); print(s.to_string(na_rep="."))
    print("use", use, "- plant's part of all weight of that use, %"); print(w.to_string(na_rep="."))
print(d[d.plant.isin(cand)].groupby(["plant"]).place.agg(lambda s: s.value_counts().index[:3].tolist()).to_string())
