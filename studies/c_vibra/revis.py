"""Signal against signal only: (1) did the file of 20 Feb 2022 already hold January 2022 for this company; (2) how much did
early figures change afterwards. Old copy: liquids file saved by the Internet Archive on 3 March 2022."""
import zipfile, pandas as pd, sys
sys.stdout.reconfigure(encoding="utf-8")
def rd(z,n):
    zf=zipfile.ZipFile(z); raw=zf.open(n).read(4); enc="utf-8-sig" if raw[:3]==b"\xef\xbb\xbf" else "latin1"
    d=pd.read_csv(zf.open(n),sep=";",encoding=enc,dtype=str); d.columns=[c.strip() for c in d.columns]
    q=[c for c in d.columns if c.startswith("Quant")][0]
    d["q"]=d[q].str.replace(",",".",regex=False).astype(float); d["m"]=d.Ano.astype(int)*100+d["Mês"].astype(int)
    d=d[d["Agente Regulado"].str.contains("VIBRA ENERGIA|PETROBRAS DISTRIB",na=False)]
    return d.groupby(["m","Nome do Produto"]).q.sum().unstack()
L="data/liquidos/liquidos.zip"; O="data/liq2022/liquidos_20220303.zip"
new=rd(L,"Liquidos_Vendas_Historico_2018_a_2023.csv")
old=pd.concat([rd(O,"Liquidos_Vendas_Historico.csv"),rd(O,"Liquidos_Vendas_Atual.csv")])
print("old copy ends",old.index.max(), "duplicates",old.index.duplicated().sum()); old=old[~old.index.duplicated()]
i=[m for m in old.index if m>=201801]
r=(new.loc[i].sum(axis=1)/old.loc[i].sum(axis=1)-1)*100
print("total, today's file against the copy, % :"); print(r.round(2).to_string())
print("last rows by product, %"); print(((new.loc[i]/old.loc[i]-1)*100).tail(4).round(2).to_string())
