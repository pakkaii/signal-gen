import glob, pandas as pd
d=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob("data/ex_*.parquet"))]); d["y"]=d.date.str[6:10]; d=d[d.land=="NOR"]
x=d[(d.y=="2014")&(d.use=="1")&(d.lag=="8")]
P="R150 SF104 SF189 SF72 N1036 N830 M314 T212 R79 H50 SF225 T274 HBRB NBRB SFBRB TBRB MBRB".split()
t=x.groupby("plant").rw.sum(); 
for p in P:
    a=x[x.plant==p].groupby("buyer").rw.sum(); print(p,(100*a/a.sum()).round(0).sort_values(ascending=False).head(4).to_dict())
b=x.groupby("buyer").rw.sum(); print("2014 buyers, % of food weight",(100*b/b.sum()).round(1).sort_values(ascending=False).head(14).to_dict())
main=x[x.plant.isin(["R150","SF104","T212","N830"])].buyer.unique()
y=x[x.buyer.isin(b[b>0].index)]
for i in b.sort_values(ascending=False).head(14).index:
    a=x[x.buyer==i].groupby("plant").rw.sum(); print(i,(100*a/a.sum()).round(0).sort_values(ascending=False).head(12).to_dict())
print(d[(d.lag=="8")&(d.use=="1")].groupby(["y","typ"]).rw.sum().unstack().pipe(lambda s:(100*s.div(s.sum(axis=1),axis=0)).round(2)))
z=d[(d.lag!="8")&(d.use=="1")]; print("food weight of pelagic species outside the herring body, share of all", (100*z.groupby("y").rw.sum()/d[d.use=="1"].groupby("y").rw.sum()).round(2).to_dict())
print(d.vno.value_counts().head(8))
