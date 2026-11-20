"""Study 5: does German truck toll mileage track industrial production?

Run: .venv/Scripts/python -I studies/5_german_truck_toll/analyse.py
Reads only studies/5_german_truck_toll/data/ and prints the results.
"""
import datetime as dt
import json
import pathlib

import numpy as np
import openpyxl
import pandas as pd

DATA = pathlib.Path(__file__).resolve().parent / "data"
START = "2010-01"


# ---------- loaders ----------
def load_toll():
    wb = openpyxl.load_workbook(DATA / "truck_toll_daily.xlsx", read_only=True)
    stand = None
    for row in wb["Titel"].iter_rows(values_only=True):
        if row[0] and str(row[0]).startswith(("Datenstand", "Erschienen")):
            print("  toll file:", row[0])
    ws = [s for s in wb.worksheets if s.title.startswith("csv-")][0]
    rows = list(ws.iter_rows(values_only=True))
    df = pd.DataFrame(rows[1:], columns=rows[0])
    df["Saisonbereinigung"] = df["Saisonbereinigung"].str.strip()
    print("  adjustment types:", sorted(df["Saisonbereinigung"].unique()))
    ksb = df[df["Saisonbereinigung"].str.lower().str.startswith("kalender")].copy()
    ksb["Datum"] = pd.to_datetime(ksb["Datum"])
    ksb["Indexwert"] = pd.to_numeric(ksb["Indexwert"], errors="coerce")
    s = ksb.set_index("Datum")["Indexwert"].sort_index()
    return s, stand


def jsonstat_frame(path):
    d = json.loads((DATA / path).read_text(encoding="utf-8"))
    dims = d["id"]
    sizes = d["size"]
    cats = []
    for k in dims:
        idx = d["dimension"][k]["category"]["index"]
        order = sorted(idx, key=idx.get) if isinstance(idx, dict) else idx
        cats.append(order)
    recs = []
    for flat, val in d["value"].items():
        flat = int(flat)
        coords = []
        for size in reversed(sizes):
            coords.append(flat % size)
            flat //= size
        coords = list(reversed(coords))
        recs.append({k: cats[i][c] for i, (k, c) in enumerate(zip(dims, coords))} | {"value": val})
    return pd.DataFrame(recs), d.get("updated")


def ols(y, X):
    """OLS with HC1 robust standard errors. X without constant; constant added."""
    X = np.column_stack([np.ones(len(y)), X])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    n, k = X.shape
    xtx_inv = np.linalg.inv(X.T @ X)
    meat = X.T @ (X * (resid ** 2)[:, None])
    cov = xtx_inv @ meat @ xtx_inv * n / (n - k)
    se = np.sqrt(np.diag(cov))
    r2 = 1 - resid.var() / y.var()
    adj = 1 - (1 - r2) * (n - 1) / (n - k)
    return beta, se, r2, adj, resid


# ---------- build monthly data ----------
print("Loading data")
toll, _ = load_toll()
print(f"  toll daily KSB: {toll.index.min().date()} to {toll.index.max().date()}, {toll.notna().sum()} days")
cnt = toll.groupby(toll.index.to_period("M")).count()
days_in = pd.Series([p.days_in_month for p in cnt.index], index=cnt.index)
full = cnt[cnt == days_in].index
toll_m = toll.groupby(toll.index.to_period("M")).mean().loc[full]

ipdf, ip_upd = jsonstat_frame("eurostat_ip_de.json")
ip = ipdf.assign(t=pd.PeriodIndex(ipdf["time"], freq="M")).set_index("t")["value"].sort_index()
print(f"  Eurostat IP (B-D, SCA, 2021=100): {ip.index.min()} to {ip.index.max()}, updated {ip_upd}")

bsdf, bs_upd = jsonstat_frame("eurostat_industry_survey_de.json")
bsdf = bsdf[(bsdf["s_adj"] == "SA")]
ici = bsdf[bsdf["indic"] == "BS-ICI"].assign(t=lambda x: pd.PeriodIndex(x["time"], freq="M")).set_index("t")["value"].sort_index()
print(f"  EU industry confidence DE (BS-ICI, SA): {ici.index.min()} to {ici.index.max()}, updated {bs_upd}")
print("  ifo history: not available (ifo site blocks scripted downloads); EU Commission survey used instead")

m = pd.DataFrame({"toll": toll_m, "ip": ip, "ici": ici})
m["d_toll"] = 100 * np.log(m["toll"]).diff()
m["d_ip"] = 100 * np.log(m["ip"]).diff()
m["d_ici"] = m["ici"].diff()
m = m.loc[START:].dropna(subset=["d_toll", "d_ip", "d_ici", "ici"])
print(f"  monthly sample: {m.index.min()} to {m.index.max()} ({len(m)} months)")

crisis = (m.index.year >= 2020) & (m.index.year <= 2023)
samples = {"All months 2010+": m, "Without 2020-2023": m[~crisis]}


# ---------- 1. one-day test: monthly change vs monthly change ----------
print("\n=== 1. One-day test: monthly % change in mileage vs monthly % change in industrial production ===")
print(f"{'sample':22s} {'n':>4s} {'corr':>6s} {'slope':>6s} {'(se)':>6s} {'R2':>5s} {'same sign':>9s}")
for name, s in samples.items():
    b, se, r2, _, _ = ols(s["d_ip"].values, s[["d_toll"]].values)
    c = s["d_ip"].corr(s["d_toll"])
    hit = (np.sign(s["d_ip"]) == np.sign(s["d_toll"])).mean()
    print(f"{name:22s} {len(s):4d} {c:6.2f} {b[1]:6.2f} {se[1]:6.2f} {r2:5.2f} {hit:9.0%}")

# Spearman (rank) correlation, less driven by a few huge months
for name, s in samples.items():
    print(f"  rank correlation, {name}: {s['d_ip'].corr(s['d_toll'], method='spearman'):.2f}")

# biggest months, to see what drives the full-sample fit
top = m.reindex(m["d_toll"].abs().sort_values(ascending=False).index).head(6)
print("  six largest mileage moves (month, mileage %, IP %):")
for t, r in top.iterrows():
    print(f"    {t}  {r['d_toll']:6.1f}  {r['d_ip']:6.1f}")

# timing offsets: does mileage lead or lag production by a month?
print("  correlation with mileage shifted (k>0: mileage k months earlier than IP):")
for name, s in samples.items():
    full_m = m.copy()
    out = []
    for k in (-2, -1, 0, 1, 2):
        x = full_m["d_toll"].shift(k).loc[s.index]
        out.append(f"k={k:+d}: {s['d_ip'].corr(x):5.2f}")
    print(f"    {name:22s} " + "  ".join(out))

# smoother: 3-month average vs previous 3-month average
for name, s in samples.items():
    t3 = 100 * np.log(m["toll"].rolling(3).mean() / m["toll"].rolling(3).mean().shift(3))
    i3 = 100 * np.log(m["ip"].rolling(3).mean() / m["ip"].rolling(3).mean().shift(3))
    print(f"  3-month-on-3-month change correlation, {name}: {i3.loc[s.index].corr(t3.loc[s.index]):.2f}")

# quarterly version (less noise)
q = m[["toll", "ip", "ici"]].copy()
q.index = q.index.to_timestamp()
q = q.resample("QE").agg(lambda x: x.mean() if len(x) == 3 else np.nan)
q["d_toll"] = 100 * np.log(q["toll"]).diff()
q["d_ip"] = 100 * np.log(q["ip"]).diff()
q["d_ici"] = q["ici"].diff()
q = q.dropna()
qc = (q.index.year >= 2020) & (q.index.year <= 2023)
print("  quarterly (3-month average vs previous quarter):")
for name, s in {"All quarters": q, "Without 2020-2023": q[~qc]}.items():
    y = s["d_ip"].values
    _, _, _, adj_a, _ = ols(y, s[["d_ici", "ici"]].values)
    b, se, _, adj_b, _ = ols(y, s[["d_ici", "ici", "d_toll"]].values)
    print(f"    {name:18s} n={len(s):3d} corr={s['d_ip'].corr(s['d_toll']):5.2f}  "
          f"adjR2 survey {adj_a:.2f} -> +toll {adj_b:.2f} (toll t-stat {b[3] / se[3]:.1f})")


# ---------- 2. does mileage add anything once the survey is included? ----------
print("\n=== 2. Survey alone vs survey + mileage (in-sample) ===")
print("Survey model: IP change ~ change in EU industry confidence + its level")
print(f"{'sample':22s} {'adjR2 survey':>12s} {'adjR2 +toll':>11s} {'toll slope':>10s} {'t-stat':>6s}")
for name, s in samples.items():
    y = s["d_ip"].values
    _, _, _, adj_a, _ = ols(y, s[["d_ici", "ici"]].values)
    b, se, _, adj_b, _ = ols(y, s[["d_ici", "ici", "d_toll"]].values)
    print(f"{name:22s} {adj_a:12.3f} {adj_b:11.3f} {b[3]:10.2f} {b[3] / se[3]:6.1f}")

print("\n=== 3. Out-of-sample: forecast each month from 2015 using only earlier months ===")
print("Error = root mean squared error of the IP change forecast, in percentage points (lower is better)")
print(f"{'sample':22s} {'n':>4s} {'average':>9s} {'survey':>7s} {'toll':>6s} {'survey+toll':>11s} {'toll cuts err':>13s}")
for name, s in samples.items():
    errs = {"mean": [], "survey": [], "toll": [], "both": []}
    for i, t in enumerate(s.index):
        if t < pd.Period("2015-01", "M"):
            continue
        tr = s.iloc[:i]
        te = s.iloc[i]
        y = tr["d_ip"].values
        errs["mean"].append(te["d_ip"] - y.mean())
        for key, cols in {"survey": ["d_ici", "ici"], "toll": ["d_toll"], "both": ["d_ici", "ici", "d_toll"]}.items():
            b, *_ = ols(y, tr[cols].values)
            pred = b[0] + te[cols].values.astype(float) @ b[1:]
            errs[key].append(te["d_ip"] - pred)
    r = {k: np.sqrt(np.mean(np.square(v))) for k, v in errs.items()}
    cut = 1 - r["both"] / r["survey"]
    print(f"{name:22s} {len(errs['mean']):4d} {r['mean']:9.2f} {r['survey']:7.2f} {r['toll']:6.2f} {r['both']:11.2f} {cut:13.0%}")


# ---------- 4. timing ----------
print("\n=== 4. Timing: when is the full month of mileage known vs the official production figure? ===")
# Publication rule from the Destatis report: weekly, on Thursday; the current file has data to
# 14 Nov 2026 (a Saturday) and was published Thursday 19 Nov 2026, i.e. 5 days after the data end.
last = toll.index.max().date()
print(f"  latest toll day in file: {last} ({last.strftime('%A')}); file published 2026-11-19 (Thursday)")
PUB_LAG = (dt.date(2026, 11, 19) - last).days


def toll_full_month_known(year, month):
    end = (pd.Period(f"{year}-{month:02d}", "M").end_time).date()
    sat = end + dt.timedelta(days=(5 - end.weekday()) % 7)  # first Saturday on/after month end
    return sat + dt.timedelta(days=PUB_LAG)


# Official first release dates of German production (Destatis press releases, cited in results.md)
# (press releases 124, 158, 192, 237, 279, 316, 355, 389 of 2026 at destatis.de/EN/Press/2026/..)
ip_release = {(2026, 2): dt.date(2026, 4, 9), (2026, 3): dt.date(2026, 5, 8), (2026, 4): dt.date(2026, 6, 9),
              (2026, 5): dt.date(2026, 7, 7), (2026, 6): dt.date(2026, 8, 7), (2026, 7): dt.date(2026, 9, 7),
              (2026, 8): dt.date(2026, 10, 7), (2026, 9): dt.date(2026, 11, 6)}
print(f"  {'month':8s} {'toll known':>11s} {'IP released':>11s} {'days ahead':>10s}")
leads = []
for (y, mo), rel in ip_release.items():
    k = toll_full_month_known(y, mo)
    leads.append((rel - k).days)
    print(f"  {y}-{mo:02d}  {k!s:>11s} {rel!s:>11s} {(rel - k).days:10d}")
print(f"  mileage lead over the official figure: {min(leads)} to {max(leads)} days, mean {np.mean(leads):.0f}")
