"""Which company names in the regulator's files could belong to Ipiranga? Prints yearly totals by name (signal only, no reported figure)."""
import zipfile, re, pandas as pd
def num(s):
    s = str(s)
    return float(s.replace(".", "").replace(",", ".")) if ("," in s or s.count(".") > 1) else float(s)
V = "../c_vibra/data/"
F = [(V+"liquidos/liquidos.zip", None), (V+"aviacao/aviacao.zip", None), (V+"liq2022/liquidos_20220303.zip", None), (V+"avi2022/aviacao_20220303.zip", None)]
PAT = r"IPIRANGA|TEXACO|CHEVRON|ALIANCA|ALIAN.A|DNP|ULTRA|ALESAT|\bALE\b|ICONIC|CBPI|DPPI|DISTRIBUIDORA DE PRODUTOS DE PETROLEO|AMAZ|TROPICAL|ABASTECE"
for z, _ in F:
    zf = zipfile.ZipFile(z); print("\n==", z)
    for i in zf.infolist(): print("  ", i.filename, i.file_size, i.date_time)
    for i in zf.infolist():
        if "Vendas" not in i.filename or not i.filename.lower().endswith("csv"): continue
        raw = zf.open(i).read(4)
        d = pd.read_csv(zf.open(i), sep=";", encoding="utf-8-sig" if raw[:3] == b"\xef\xbb\xbf" else "latin1", dtype=str)
        d.columns = [c.strip() for c in d.columns]
        q = [c for c in d.columns if c.startswith("Quant")][0]; d["q"] = d[q].map(num)
        print(" --", i.filename, list(d.columns), d.Ano.min(), d.Ano.max(), len(d))
        s = d[d["Agente Regulado"].str.contains(PAT, na=False)]
        print(s.pivot_table(index="Agente Regulado", columns="Ano", values="q", aggfunc="sum").round(0).to_string())
