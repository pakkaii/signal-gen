"""Independent rescoring, written from the words of frozen_choices.json; score.py and fragility.py are not imported.
Inputs: revenue.csv, volumes.csv, prices.csv, volumes_copy2022.csv (all committed). out_first.txt and out_fragility.txt are read only for the comparison.
If the raw files are in data/, volumes.csv and prices.csv are rebuilt too and the files' fingerprints printed."""
import datetime as dt, hashlib, os, re, zipfile
import numpy as np, pandas as pd
F = ["petrol", "ethanol", "diesel", "fuel_oil", "jet"]
rv = pd.read_csv("revenue.csv"); rv["p"] = pd.PeriodIndex(rv.period, freq="Q"); rv = rv.set_index("p"); R = rv.value.astype(float)
def monthly(d, idx="month"): d = d.copy(); d.index = pd.PeriodIndex(d.index.astype(str).str[:4] + "-" + d.index.astype(str).str[4:], freq="M"); return d
V = pd.read_csv("volumes.csv"); O = monthly(V.pivot(index="month", columns="product", values="vibra"))[F]; M = monthly(V.pivot(index="month", columns="product", values="market"))[F]
P = monthly(pd.read_csv("prices.csv", index_col=0))[F]
qk = lambda d: d.index.asfreq("Q")
P = P.reindex(pd.period_range(P.index[0], P.index[-1], freq="M"))      # September 2020 has no row at all
P = P.fillna(P.groupby(qk(P)).transform("mean"))                      # frozen: a missing month takes the mean of the months present
def B(v, p=P, cols=F, months=3):
    x = (v[cols] * p[cols]).dropna(how="any").sum(axis=1); g = x.groupby(qk(x)); return g.apply(lambda s: s.iloc[:months].sum() if len(s) == 3 else np.nan).dropna()
Qv = lambda v: v.groupby(qk(v)).sum().where(v.groupby(qk(v)).count() == 3)
b = B(O); own, mkt, pq = Qv(O), Qv(M), P.groupby(qk(P)).mean(); L = R.shift(1); r1 = lambda s: (s / s.shift(1)).reindex(R.index)
T = pd.DataFrame({"FORMULA": L * r1(b), "last_quarter": L, "year_ago": R.shift(4), "year_ago_growth": R.shift(4) * L / R.shift(5), "diesel_price": L * r1(pq.diesel),
  "last_volume_new_price": L * ((own.shift(1) * pq).sum(axis=1, min_count=5) / (own.shift(1) * pq.shift(1)).sum(axis=1, min_count=5)).reindex(R.index),
  "a_volume_only": L * r1(own.sum(axis=1, min_count=5)), "c_whole_market": L * r1(B(M)),
  "b_year_ago_ratio": R.shift(4) * (b / b.shift(4)).reindex(R.index) * (L / R.shift(5)) / (b.shift(1) / b.shift(5)).reindex(R.index)})
# rivals the study did not name (added by the review, for information)
mv = mkt.sum(axis=1, min_count=5)
T["x_diesel_price_x_market_litres"] = L * r1(pq.diesel) * r1(mv); T["x_diesel_price_x_market_diesel"] = L * r1(pq.diesel) * r1(mkt.diesel)
T["x_market_litres_only"] = L * r1(mv); T["x_two_year_average"] = (R.shift(4) + R.shift(8)) / 2
T["x_market_year_ago"] = R.shift(4) * (B(M) / B(M).shift(4)).reindex(R.index)
T["x_mean_last_and_new_price"] = (T.last_quarter + T.last_volume_new_price) / 2
E = 100 * (T.div(R, axis=0) - 1); per = lambda a, z: [str(x) for x in pd.period_range(a, z, freq="Q")]
E.index = E.index.astype(str); A, S19, C = per("2024Q1", "2026Q3"), per("2019Q1", "2019Q4"), per("2020Q1", "2023Q4"); RIV = ["last_quarter", "year_ago", "year_ago_growth", "diesel_price", "last_volume_new_price"]
def show(n, qs, h=None, who="FORMULA", X=None):
    x = (E if X is None else X).loc[qs].abs(); h = h or x[RIV].mean().idxmin(); w = int((x[who] < x[h]).sum()); print(f"{n}: {who} v {h}: won {w} of {len(qs)}, miss {x[who].mean():.2f} v {x[h].mean():.2f}"); return w, len(qs), round(x[who].mean(), 2), round(x[h].mean(), 2)
if __name__ == "__main__":
    print("== 1. Against out_first.txt"); txt = open("out_first.txt", encoding="utf-8").read(); bad = n = 0
    col = ["FORMULA"] + RIV + ["a_volume_only", "b_year_ago_ratio", "c_whole_market"]
    for ln in re.findall(r"^20\d\dQ\d .*$", txt, re.M):
        w = ln.split(); q = w[0]; d = dt.date.fromisoformat(w[2]); e = pd.Period(q).end_time.date(); lead = (d - (e + dt.timedelta(days=25))).days; bad += float(w[1]) != R[q] or d.isoformat() != rv.release_date[q] or lead != int(w[3]); n += 3
        for c, x in zip(col, w[4:]):
            if x != "-": n += 1; k = not abs(float(x) - E.loc[q, c]) <= .0051; bad += k; k and print("DIFFERS", q, c, x, E.loc[q, c])
    for nm, qs, h in [("A counted", A, None), ("last 8", A[-8:], None), ("B 2019", S19, None), ("A+B outside", S19 + A, None), ("C 2020-2023", C, None), ("all", S19 + C + A, None), ("last 8 against the rival", A[-8:], "last_volume_new_price")]:
        got = show(nm, qs, h); m = re.search(re.escape(nm) + r".*?won (\d+) of (\d+).*?miss ([\d.]+) v ([\d.]+)", txt); n += 4; k = tuple(map(float, m.groups())) != tuple(map(float, got)); bad += k; k and print("DIFFERS", nm, m.groups(), got)
    print(n, "numbers compared; differences:", bad)
    print("== 2. Against out_fragility.txt"); H = "last_volume_new_price"
    def alt(n, qs, bb): X = E.copy(); f = 100 * (L * r1(bb) / R - 1); f.index = f.index.astype(str); X["FORMULA"] = f; r = show(n, qs, H, X=X); print("     worst", round(X.loc[qs, "FORMULA"].abs().max(), 2)); return X
    X2 = alt("last month left out of both quarters", A, B(O, months=2)); alt("fuel oil and jet left out", A, B(O, cols=F[:3])); PC = P.copy(); PC[F[:3]] -= .6; alt("pump prices less R$0.60", A, B(O, PC))
    c = pd.read_csv("volumes_copy2022.csv"); c = monthly(c.pivot(index="month", columns="product", values="vibra")); c["jet"] = O.jet; alt("2019 with the copy of 2022", S19, B(c[F]))
    for q in A: show("  without " + q, [z for z in A if z != q])
    print("== 3. Seen before the rules were fixed (13 figures listed)"); seen = "2023Q4 2024Q1 2024Q4 2025Q1 2025Q3 2026Q2 2026Q3".split(); s = [q for q in A if q in seen]
    print("counted:", len(s), "of 11", s, "| last 8:", sum(q in seen for q in A[-8:]), "of 8"); u = [q for q in A if q not in seen]; show("not seen " + " ".join(u), u); show("not seen, same rival", u, H); show("seen", s, H)
    print("== 4. Timing. Days before results: assumed (25th) and shown by a dated page or paper")
    # (date shown, what shows it): F = update date of the by-distributor files in a saved copy; T = date inside the regulator's monthly paper with that month's national litres
    ev = {"2024Q1": ("2024-04-29", "T"), "2024Q4": ("2025-02-04", "T"), "2025Q1": ("2025-04-25", "F"), "2025Q2": ("2025-08-05", "F"), "2025Q3": ("2025-11-04", "F"), "2025Q4": ("2026-02-02", "F"), "2026Q1": ("2026-05-05", "F"), "2026Q2": ("2026-08-03", "F"), "2026Q3": ("2026-11-03", "F")}
    for q in A:
        d = dt.date.fromisoformat(rv.release_date[q]); a = pd.Period(q).end_time.date() + dt.timedelta(days=25); x = ev.get(q); print(f"  {q} results {d} assumed {(d - a).days:3d} | " + (f"shown {x[0]} {x[1]} {(d - dt.date.fromisoformat(x[0])).days:3d}" if x else "nothing dated before results") + f" | miss {E.loc[q, 'FORMULA']:+.2f}, with the last month left out {X2.loc[q, 'FORMULA']:+.2f} v rival {E.loc[q, H]:+.2f}")
    fl = [q for q in ev if ev[q][1] == "F"]; show("by-distributor file dated before results", fl); show("same, hardest on the eleven", fl, H); show("plus the two monthly papers", sorted(ev)); show("the four of 2024", A[:4]); show("2024 with the last month left out", A[:4], H, X=X2); show("last month left out, hardest picked again", A, X=X2)
    print("== 5. Rivals the study did not name, on the eleven"); nw = [c for c in E if c.startswith("x_")] + ["c_whole_market"]
    for c in nw: show("  ", A, c)
    show("  last 8", A[-8:], "c_whole_market"); show("  outside 2020-2023", S19 + A, "c_whole_market")
    print("gap between the two hardest named rivals:", round(E.loc[A, "last_quarter"].abs().mean() - E.loc[A, H].abs().mean(), 3))
    print("== 6. Noise in Vibra's own monthly litres (each month and product, 2,000 draws; middle draw)"); rng = np.random.default_rng(1); y = R[A].values
    for sd in (.01, .03, .05):
        res = []
        for _ in range(2000):
            bb = B(O * (1 + rng.normal(0, sd, O.shape))); f = (L * r1(bb))[A].values; e = 100 * abs(f / y - 1); res.append((e.mean(), (e < E.loc[A, H].abs().values).sum()))
        res = np.array(res); print(f"  {sd:.0%}: miss {np.median(res[:, 0]):.2f}, won {int(np.median(res[:, 1]))}, worst 5% won {int(np.percentile(res[:, 1], 5))}")
    print("same side of the last misses:", " ".join(f"{x:+.1f}" for x in E.loc[A, "FORMULA"]))
    print("== 7. Printed by others against today's file"); z = O.groupby(qk(O)).sum(); g = (100 * (z / z.shift(1) - 1)); g.index = g.index.astype(str)
    co = {"2024Q1": dict(diesel=-9.3, petrol=-8.7, fuel_oil=-9.2, jet=6.1, ethanol=6.8), "2024Q2": dict(diesel=10.1, petrol=1.4, fuel_oil=-18.1, jet=-4.9, ethanol=-2.8), "2024Q3": dict(diesel=10.0, petrol=6.2, fuel_oil=9.8, jet=6.8, ethanol=-8.3)}
    for q, d in co.items(): print("  growth on the quarter, company's release v file:", q, ", ".join(f"{k} {x:+.1f} v {g.loc[q, k]:+.1f}" for k, x in d.items()))
    # yearly share to date by product in the regulator's bulletins 61 to 63 (petrol, ethanol, diesel, fuel oil, jet)
    for nm, a, k, sh in [("Jan-Dec 2018", "2018-01", 12, (24.09, 17.30, 30.87, 84.99, 54.11)), ("Jan-Mar 2019", "2019-01", 3, (23.52, 16.54, 29.55, 82.22, 51.62)), ("Jan-Jun 2019", "2019-01", 6, (23.66, 16.96, 29.78, 83.89, 51.66))]:
        i = pd.period_range(a, periods=k, freq="M"); t = 100 * O.loc[i].sum() / M.loc[i].sum(); print("  Vibra's share, bulletin v file:", nm, ", ".join(f"{p} {x} v {t[p]:.2f}" for p, x in zip(F, sh)))
    for m, d in {"2024-03": (3626.0, 1845.3, 5396.9), "2024-06": (3514.3, 1624.0, 5664.6)}.items(): print("  national litres, monthly paper v file:", m, ", ".join(f"{p} {x} v {M.loc[m, p]:.1f} ({100 * (M.loc[m, p] / x - 1):+.2f}%)" for p, x in zip(("petrol", "ethanol", "diesel"), d)))
    raw = ["data/liquidos/liquidos.zip", "data/aviacao/aviacao.zip", "data/mensal_brasil.xlsx", "data/precos_produtor_2013.xls", "data/liq2022/liquidos_20220303.zip"]
    print("== 8. Raw files"); 
    if not all(map(os.path.exists, raw)): raise SystemExit("raw files not here: volumes.csv and prices.csv taken as committed")
    for f in raw: print("  sha256", hashlib.sha256(open(f, "rb").read()).hexdigest()[:16], os.path.basename(f))
    import csv, collections, io; nm = {"Gasolina C": "petrol", "Etanol Hidratado": "ethanol", "Diesel B": "diesel", "Óleo Comb.": "fuel_oil", "QAV": "jet", "GAV": "jet"}; s_ = collections.Counter(); a_ = collections.Counter(); names = set()
    for z, ns in ((raw[0], ("Liquidos_Vendas_Historico_2018_a_2023.csv", "Liquidos_Vendas_Atual.csv")), (raw[1], ("Aviacao_Vendas_Historico.csv", "Aviacao_Vendas_Atual.csv"))):
        for k in ns:
            t = zipfile.ZipFile(z).open(k).read(); t = t.decode("utf-8-sig") if t[:3] == b"\xef\xbb\xbf" else t.decode("latin1"); rd = csv.reader(io.StringIO(t), delimiter=";"); hd = [h.strip() for h in next(rd)]; ix = [hd.index(h) for h in ("Ano", "Mês", "Agente Regulado", "Nome do Produto")] + [[i for i, h in enumerate(hd) if h.startswith("Quant")][0]]
            for r in rd:
                y_, m_, ag, pr, qt = (r[i] for i in ix); key = (int(y_) * 100 + int(m_), nm[pr]); qt = float(qt.replace(",", ".")); a_[key] += qt
                if "VIBRA" in ag or "PETROBRAS DIST" in ag: s_[key] += qt; names.add(ag)
    df = V.set_index(["month", "product"]); mx = max(max(abs(s_[k] - v.vibra), abs(a_[k] - v.market)) for k, v in df.iterrows()); print("  volumes.csv: rows", len(df), "largest difference from the raw files (thousand m3):", round(mx, 4), "| names:", names)
    x = pd.read_excel(raw[2], header=None); i = x.index[x[1].astype(str).str.strip() == "PRODUTO"][0]; x.columns = [str(v).strip() for v in x.loc[i]]; x = x.loc[i + 1:]; t = pd.to_datetime(x.iloc[:, 0], errors="coerce"); x = x[t.notna()]; ym = t.dropna().dt.strftime("%Y%m").astype(int); pv = x.assign(m=ym.values).pivot(index="m", columns="PRODUTO", values="PREÇO MÉDIO REVENDA").astype(float)
    pc = pd.read_csv("prices.csv", index_col=0); d = pd.concat([pv["GASOLINA COMUM"] - pc.petrol, pv["ETANOL HIDRATADO"] - pc.ethanol, pv[["OLEO DIESEL", "OLEO DIESEL S10"]].mean(axis=1) - pc.diesel], axis=1).reindex(pc.index).abs().max().max(); print("  prices.csv: largest difference at the pump (R$/litre):", round(d, 5))
    y = pd.read_excel(raw[3], header=None); y[0] = y[0].astype(str); big = 0
    for key, c in (("Querosene de Aviação - QAV", "jet"), ("Óleo Combustível A1", "fuel_oil")):
        w = y[y[0].str.startswith(key)]; mid = pd.to_datetime(w[1]) + pd.Timedelta(days=3); m = pd.to_numeric(w[8], errors="coerce").groupby(mid.dt.year * 100 + mid.dt.month).mean(); big = max(big, (m.reindex(pc.index) - pc[c]).abs().max())
    print("  prices.csv: largest difference at the producer:", round(big, 5), "| column used:", y[8].dropna().astype(str).head(3).tolist())
