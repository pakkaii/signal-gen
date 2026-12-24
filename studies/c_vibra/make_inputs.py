"""volumes.csv (Vibra and whole market, thousand m3 per month and product) and prices.csv (R$/litre per month)."""
import zipfile, warnings, pandas as pd, sys
warnings.filterwarnings("ignore")
NAME = {"Gasolina C": "petrol", "Etanol Hidratado": "ethanol", "Diesel B": "diesel", "Óleo Comb.": "fuel_oil", "QAV": "jet", "GAV": "jet"}
def rd(z, n):
    zf = zipfile.ZipFile(z); raw = zf.open(n).read(4)
    d = pd.read_csv(zf.open(n), sep=";", encoding="utf-8-sig" if raw[:3] == b"\xef\xbb\xbf" else "latin1", dtype=str)
    d.columns = [c.strip() for c in d.columns]
    q = [c for c in d.columns if c.startswith("Quant")][0]
    d["q"] = d[q].str.replace(",", ".", regex=False).astype(float)
    d["month"] = d.Ano.astype(int) * 100 + d["Mês"].astype(int)
    d["product"] = d["Nome do Produto"].map(NAME)
    assert d["product"].notna().all(), d[d["product"].isna()]["Nome do Produto"].unique()
    d["own"] = d["Agente Regulado"].str.contains("VIBRA ENERGIA|PETROBRAS DISTRIB", na=False)
    return d[["month", "product", "own", "q"]]
def table(files):
    d = pd.concat([rd(z, n) for z, n in files]); d = d[d.month >= 201701]
    own = d[d.own].groupby(["month", "product"]).q.sum(); mk = d.groupby(["month", "product"]).q.sum()
    return pd.DataFrame({"vibra": own, "market": mk}).fillna(0).round(3).reset_index()
L, A, O = "data/liquidos/liquidos.zip", "data/aviacao/aviacao.zip", "data/liq2022/liquidos_20220303.zip"
v = table([(L, "Liquidos_Vendas_Historico_2018_a_2023.csv"), (L, "Liquidos_Vendas_Atual.csv"), (A, "Aviacao_Vendas_Historico.csv"), (A, "Aviacao_Vendas_Atual.csv")])
v = v[v.month >= 201801]; v.to_csv("volumes.csv", index=False)
o = table([(O, "Liquidos_Vendas_Historico.csv"), (O, "Liquidos_Vendas_Atual.csv")]); o[o.month >= 201801].to_csv("volumes_copy2022.csv", index=False)
x = pd.read_excel("data/mensal_brasil.xlsx", header=None)
h = [i for i in x.index if str(x.loc[i, 1]).strip() == "PRODUTO"][0]
col = [c for c in x.columns if str(x.loc[h, c]).strip() == "PREÇO MÉDIO REVENDA"][0]
x = x.loc[h + 1:]; x = x[x[1].notna()]; x["month"] = pd.to_datetime(x[0]).dt.strftime("%Y%m").astype(int)
p = x.assign(v=x[col].astype(float)).pivot(index="month", columns=1, values="v")
out = pd.DataFrame({"petrol": p["GASOLINA COMUM"], "ethanol": p["ETANOL HIDRATADO"], "diesel": (p["OLEO DIESEL"] + p["OLEO DIESEL S10"]) / 2})
y = pd.read_excel("data/precos_produtor_2013.xls", header=None).iloc[9:]
for key, name in [("Querosene de Aviação - QAV", "jet"), ("Óleo Combustível A1", "fuel_oil")]:
    s = y[y[0].astype(str).str.startswith(key)]
    m = (pd.to_datetime(s[1]) + pd.Timedelta(days=3)).dt.strftime("%Y%m").astype(int)
    out[name] = pd.to_numeric(s[8], errors="coerce").groupby(m).mean()
out = out[out.index >= 201801].round(4); out.to_csv("prices.csv")
print("volumes", v.month.min(), v.month.max(), "rows", len(v), "| months with a missing price:", out.index[out.isna().any(axis=1)].tolist())
print("months in prices", out.index.min(), out.index.max(), len(out))
