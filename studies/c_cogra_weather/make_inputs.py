"""revenue.csv, degree_days.csv, prices.csv. Prints coverage only, never revenue beside weather."""
import csv, glob, gzip, io, json, math, calendar, collections, sys
import pandas as pd
W = lambda f, h, rows: csv.writer(open(f, "w", newline="", encoding="utf-8")).writerows([h] + rows)
# ---- revenue
A = "echanges.dila.gouv.fr/OPENDATA/AMF/"
P = {"170410": A + "122/2017/04/FC122166760_20170410.pdf", "190108": A + "122/2019/01/FC122266653_20190108.pdf", "190403": A + "122/2019/04/FC122274061_20190403.pdf",
     "190704": A + "122/2019/07/FC122292381_20190704.pdf", "231010": A + "EQS/2023/10/FCEQS005158_20231010.pdf", "240109": A + "EQS/2024/01/FCEQS005448_20240109.pdf",
     "240408": A + "EQS/2024/04/FCEQS005802_20240408.pdf", "240708": A + "EQS/2024/07/FCEQS006145_20240708.pdf", "241008": A + "EQS/2024/10/FCEQS006407_20241008.pdf",
     "250408": A + "ECO/2025/04/FCECO078099_20250408.pdf", "250708": A + "ECO/2025/07/FCECO079046_20250708.pdf", "260106": A + "ECO/2026/01/FCECO080589_20260106.pdf",
     "260408": A + "ECO/2026/04/FCECO081534_20260408.pdf", "260708": A + "ECO/2026/07/FCECO082566_20260708.pdf"}
R = """2015Q3 2.95 base - 170410
2015Q4 4.52 base - 170410
2016Q1 3.18 base - 170410
2016Q2 1.76 base - search
2016Q3 3.35 wide - 170410
2016Q4 6.63 wide - 170410
2017Q1 5.73 strict 2017-04-11 170410
2017Q2 2.54 base - search
2017Q3 3.99 wide - 190108
2017Q4 7.88 wide - 190108
2018Q1 7.10 wide - 190403
2018Q2 2.97 base - 190704
2018Q3 4.94 wide - 190108
2018Q4 8.84 strict 2019-01-08 190108
2019Q1 6.54 strict 2019-04-03 190403
2019Q2 4.01 strict 2019-07-04 190704
2019Q3 5.80 base - search
2019Q4 9.87 base - search
2022Q3 8.8 base - 231010
2022Q4 16.7 base - 240109
2023Q1 17.0 base - 240408
2023Q2 8.8 base - 240708
2023Q3 13.1 apart 2023-10-10 231010
2023Q4 13.6 apart 2024-01-09 240109
2024Q1 7.7 strict 2024-04-08 240408
2024Q2 4.6 strict 2024-07-08 240708
2024Q3 8.5 strict 2024-10-08 241008
2024Q4 10.3 wide - 250408
2025Q1 11.5 strict 2025-04-08 250408
2025Q2 4.1 strict 2025-07-08 250708
2025Q3 9.9 wide - 260106
2025Q4 12.7 strict 2026-01-06 260106
2026Q1 13.6 strict 2026-04-08 260408
2026Q2 6.2 strict 2026-07-08 260708"""
W("revenue.csv", ["q", "eur_m", "view", "day_of_own_notice", "document"], [[*r.split()[:4], P.get(r.split()[4], "search extract only, unverified; used only inside simple forecasts")] for r in R.splitlines()])
# ---- degree days
G = {f["properties"]["Id"]: (f["properties"]["Nom"], f["properties"]["Altitude"], f["geometry"]["coordinates"]) for f in json.load(open("data/postes_synop.geojson", encoding="utf-8"))["features"]}
if "--look" in sys.argv:
    for y in (2012, 2025, 2026):
        d = pd.read_csv(f"data/synop/synop_{y}.csv.gz", sep=";", dtype=str, nrows=3); print(y, list(d.columns)[:12], d.iloc[0, :4].tolist())
    print(len(G), [(k, *v[:2]) for k, v in G.items() if k.startswith("07")]); sys.exit()
import math
OUT = {"07100", "07203", "07207", "07314", "07316", "07678"}                    # sea islands
parts = []
for y in range(2010, 2027):
    d = pd.read_csv(f"data/synop/synop_{y}.csv.gz", sep=";", dtype=str, usecols=["lat", "lon", "geo_id_wmo", "validity_time", "t"])
    d = d[d.geo_id_wmo.str.match(r"07[0-7]\d\d$", na=False) & d.validity_time.str[11:16].isin(["%02d:00" % h for h in range(0, 24, 3)]) & d.t.notna()]
    d = d[(d.validity_time.str[:4] == str(y)) & (d.validity_time.str[:10] <= "2026-09-30")]
    d = d[~d.geo_id_wmo.isin(OUT) & ~((d.geo_id_wmo >= "07750") & (d.geo_id_wmo <= "07799"))].drop_duplicates(["geo_id_wmo", "validity_time"])
    d["day"] = d.validity_time.str[:10]; d["t"] = d.t.astype(float) - 273.15
    bad = ~d.t.between(-40, 48); print(f'impossible readings dropped in {y}: {bad.sum()} at stations {sorted(d.geo_id_wmo[bad].unique())}' if bad.any() else '', end=''); d = d[~bad]
    g = d.groupby(["geo_id_wmo", "day"]).agg(t=("t", "mean"), n=("t", "size"), lat=("lat", "first"), lon=("lon", "first")).reset_index()
    parts.append(g[g.n >= 5]); print(y, "stations", g.geo_id_wmo.nunique(), "days", g.day.nunique(), flush=True)
X = pd.concat(parts); X["hdd"] = (17 - X.t).clip(lower=0)
dt_ = pd.to_datetime(X.day); X["q"] = dt_.dt.year.astype(str) + "Q" + dt_.dt.quarter.astype(str)
X["left"] = (dt_.dt.to_period("Q").dt.end_time.dt.normalize() - dt_).dt.days          # days after this one to the quarter's end
QS = sorted(X.q.unique())
ndays = {q: (pd.Period(q, "Q").end_time.normalize() - pd.Period(q, "Q").start_time).days + 1 for q in QS}
cnt = X.groupby(["geo_id_wmo", "q"]).size().unstack(fill_value=0).reindex(columns=QS, fill_value=0)
keep = [s for s in cnt.index if all(cnt.loc[s, q] >= .9 * ndays[q] for q in QS) and G.get(s, ("", 0, 0))[1] < 1000]
pos = X.drop_duplicates("geo_id_wmo").set_index("geo_id_wmo")
def km(s): a, b = float(pos.lat[s]), float(pos.lon[s]); return math.hypot((a - 44.52) * 111, (b - 3.50) * 79)
near = sorted(keep, key=km)[:3]
print("quarters", len(QS), QS[0], QS[-1], "| stations kept", len(keep), "| nearest to Mende:", [(s, G[s][0], round(km(s))) for s in near])
W("stations.csv", ["wmo_number", "name", "altitude_m", "near_mende"], [[s, *G.get(s, ("not in list", ""))[:2], int(s in near)] for s in keep])
rows = []
for nm, S in (("all", keep), ("near", near)):
    x = X[X.geo_id_wmo.isin(S)]
    full = x.groupby(["q", "geo_id_wmo"]).hdd.mean().groupby("q").mean(); c = x[x.left >= 10]; part = c.groupby(["q", "geo_id_wmo"]).hdd.mean().groupby("q").mean()
    rows += [[nm, q, round(full[q] * ndays[q], 1), round(part[q] * (ndays[q] - 10), 1)] for q in QS]
W("degree_days.csv", ["set", "q", "full", "cut10"], rows)
# ---- prices, already on disk in other studies
E_ = collections.defaultdict(dict)
for r in csv.DictReader(open("../idea_scout/notes/round15/files/73_work/es_fr.csv", encoding="utf-8")):
    if r["product"] == "440131": m = r["TIME_PERIOD"]; E_[f"{m[:4]}Q{(int(m[5:]) + 2) // 3}", m][r["indicators"]] = float(r["OBS_VALUE"])
v, k = collections.Counter(), collections.Counter(); n = collections.Counter()
for (q, m), o in E_.items(): v[q] += o["VALUE_IN_EUROS"]; k[q] += o["QUANTITY_IN_100KG"]; n[q] += 1
b = pd.read_excel("../c_cathay_associates/data/CMO-Historical-Data-Monthly.xlsx", sheet_name="Monthly Prices", header=None)
col = [c for c in b.columns if any(str(x).startswith("Natural gas, Europe") for x in b[c][:8])][0]
gas = collections.defaultdict(list)
for m, p in zip(b[0], b[col]):
    if isinstance(m, str) and len(m) == 7 and m[4] == "M": gas[f"{m[:4]}Q{(int(m[5:]) + 2) // 3}"].append(float(p))
Q = [q for q in QS if q >= "2012Q1"]
W("prices.csv", ["q", "pellet_eur_t", "gas_eu"], [[q, round(v[q] / k[q] * 10, 2) if n[q] == 3 else "", round(sum(gas[q]) / len(gas[q]), 3) if len(gas[q]) == 3 else ""] for q in Q])
print("price quarters complete:", sum(n[q] == 3 for q in Q), sum(len(gas[q]) == 3 for q in Q), "of", len(Q), "| gas months of 2026Q3:", len(gas["2026Q3"]))
