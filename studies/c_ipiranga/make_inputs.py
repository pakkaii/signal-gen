"""volumes.csv (Ipiranga, Vibra and whole market, thousand m3 per month and product) and prices.csv (R$/litre per month).
Reads the regulator's raw files already saved in ../c_vibra/data. Same reading rules as ../c_vibra/make_inputs.py."""
import zipfile, warnings, pandas as pd
warnings.filterwarnings("ignore")
D = "../c_vibra/data/"
NAME = {"Gasolina C": "petrol", "Etanol Hidratado": "ethanol", "Diesel B": "diesel", "Óleo Comb.": "fuel_oil", "QAV": "jet", "GAV": "jet"}
def rd(z, n):
    zf = zipfile.ZipFile(z); raw = zf.open(n).read(4)
    d = pd.read_csv(zf.open(n), sep=";", encoding="utf-8-sig" if raw[:3] == b"\xef\xbb\xbf" else "latin1", dtype=str)
    d.columns = [c.strip() for c in d.columns]
    q = [c for c in d.columns if c.startswith("Quant")][0]
    d["q"] = d[q].str.replace(",", ".", regex=False).astype(float)
    d["month"] = d.Ano.astype(int) * 100 + d["Mês"].astype(int)
    d["product"] = d["Nome do Produto"].map(NAME)
    assert d["product"].notna().all()
    a = d["Agente Regulado"]
    d["own"] = a.str.contains("IPIRANGA", na=False); d["vib"] = a.str.contains("VIBRA ENERGIA|PETROBRAS DISTRIB", na=False)
    print(n, "names taken for Ipiranga:", sorted(a[d.own].unique()))
    return d[["month", "product", "own", "vib", "q"]]
def table(files):
    d = pd.concat([rd(z, n) for z, n in files]); d = d[d.month >= 201801]; g = lambda x: x.groupby(["month", "product"]).q.sum()
    return pd.DataFrame({"ipiranga": g(d[d.own]), "vibra": g(d[d.vib]), "market": g(d)}).fillna(0).round(3).reset_index()
L, A, O = D + "liquidos/liquidos.zip", D + "aviacao/aviacao.zip", D + "liq2022/liquidos_20220303.zip"
v = table([(L, "Liquidos_Vendas_Historico_2018_a_2023.csv"), (L, "Liquidos_Vendas_Atual.csv"), (A, "Aviacao_Vendas_Historico.csv"), (A, "Aviacao_Vendas_Atual.csv")])
v.to_csv("volumes.csv", index=False)
o = table([(O, "Liquidos_Vendas_Historico.csv"), (O, "Liquidos_Vendas_Atual.csv")])
m = o.merge(v, on=["month", "product"], suffixes=("_2022", "")); t = m.groupby("month")[["ipiranga_2022", "ipiranga"]].sum()
ch = (100 * (t.ipiranga / t.ipiranga_2022 - 1)).abs(); print("Ipiranga monthly total, today v copy of early 2022: largest change %.3f%% (%d), last month %d %.3f%%" % (ch.max(), ch.idxmax(), ch.index[-1], ch.iloc[-1]))
x = pd.read_excel(D + "mensal_brasil.xlsx", header=None)
h = [i for i in x.index if str(x.loc[i, 1]).strip() == "PRODUTO"][0]
col = [c for c in x.columns if str(x.loc[h, c]).strip() == "PREÇO MÉDIO REVENDA"][0]
x = x.loc[h + 1:]; x = x[x[1].notna()]; x["month"] = pd.to_datetime(x[0]).dt.strftime("%Y%m").astype(int)
p = x.assign(v=x[col].astype(float)).pivot(index="month", columns=1, values="v")
out = pd.DataFrame({"petrol": p["GASOLINA COMUM"], "ethanol": p["ETANOL HIDRATADO"], "diesel": (p["OLEO DIESEL"] + p["OLEO DIESEL S10"]) / 2})
y = pd.read_excel(D + "precos_produtor_2013.xls", header=None).iloc[9:]
for key, name in [("Querosene de Aviação - QAV", "jet"), ("Óleo Combustível A1", "fuel_oil")]:
    s = y[y[0].astype(str).str.startswith(key)]
    mm = (pd.to_datetime(s[1]) + pd.Timedelta(days=3)).dt.strftime("%Y%m").astype(int)
    out[name] = pd.to_numeric(s[8], errors="coerce").groupby(mm).mean()
out = out[out.index >= 201801].round(4); out.to_csv("prices.csv")
z = pd.read_csv("../c_vibra/prices.csv", index_col=0); print("prices equal to the Vibra study's:", z.equals(pd.read_csv("prices.csv", index_col=0)))
w = pd.read_csv("../c_vibra/volumes.csv").merge(v, on=["month", "product"]); print("Vibra and market litres equal to the Vibra study's:", bool(((w.vibra_x - w.vibra_y).abs().max() < 1e-6) and ((w.market_x - w.market_y).abs().max() < 1e-6)), len(w), len(v))
print("months", v.month.min(), v.month.max(), "| Ipiranga jet total", v[v["product"] == "jet"].ipiranga.sum(), "| months without a price", out.index[out.isna().any(axis=1)].tolist())
