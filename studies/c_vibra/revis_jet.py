"""Added after the first score, signal against signal only: does the aviation file change after its first appearance?"""
import zipfile, pandas as pd
def rd(z, n):
    zf = zipfile.ZipFile(z); raw = zf.open(n).read(4)
    d = pd.read_csv(zf.open(n), sep=";", encoding="utf-8-sig" if raw[:3] == b"\xef\xbb\xbf" else "latin1", dtype=str); d.columns = [c.strip() for c in d.columns]
    q = [c for c in d.columns if c.startswith("Quant")][0]; d["m"] = d.Ano.astype(int) * 100 + d["Mês"].astype(int)
    d = d[d["Agente Regulado"].str.contains("VIBRA ENERGIA|PETROBRAS DISTRIB", na=False)]
    return d[q].str.replace(",", ".", regex=False).astype(float).groupby(d.m).sum()
def both(z): a, b = rd(z, "Aviacao_Vendas_Historico.csv"), rd(z, "Aviacao_Vendas_Atual.csv"); return pd.concat([a, b[~b.index.isin(a.index)]])
new = both("data/aviacao/aviacao.zip")
for z in ("data/avi2022/aviacao_20220303.zip", "data/avi2026/aviacao_20260810.zip"):
    o = both(z); o = o[o.index >= 201801]; r = (new.reindex(o.index) / o - 1) * 100
    print(z.split("/")[-1], "| last month", o.index.max(), "| largest change %.2f%% in %d" % (r.abs().max(), r.abs().idxmax()), "| last three months", r.tail(3).round(2).to_dict())
