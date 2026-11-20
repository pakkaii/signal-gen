"""Study 4: does the rig count lead oil and gas output?

Reads data/ (filled by get_data.py) and prints every number used in results.md.

Core test, for a monthly series of rigs R and production P:
  x(t)   = % change in rigs over the 3 months to t        = R(t)/R(t-3) - 1
  y(t,h) = % change in production from t to h months later = P(t+h)/P(t) - 1
  fit y = a + b*x for h = 3, 6, 9, 12.
  b  = slope: % change in output per 1% change in rigs.
  R2 = share of the ups and downs in y that x accounts for (0 to 1).
  t  = slope / Newey-West standard error (allows for the overlap between
       neighbouring months' windows); |t| above about 2 means "not chance".
A window belongs to a period only if all its months (t-3 to t+h) lie inside it.
"""
import os
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
HORIZONS = [3, 6, 9, 12]
BACK = 3  # rig-change window, months
DPR_PROD_END = "2023-12-01"  # drop the newest DPR months, which are model estimates
CRISIS = ("2020-01-01", "2023-12-01")

# main product per DPR region: oil for oil basins, gas for gas basins
# (Anadarko is gas-heavier in energy terms: 6.5 Bcf/d vs 0.38 Mb/d in 2024)
MAIN = {"Permian": "oil", "Bakken": "oil", "Eagle Ford": "oil", "Niobrara": "oil",
        "Anadarko": "gas", "Appalachia": "gas", "Haynesville": "gas"}


# ---------------------------------------------------------------- loading
def load_dpr():
    path = os.path.join(DATA, "dpr-data.xlsx")
    out = {}
    for sheet in pd.ExcelFile(path).sheet_names:
        if not sheet.endswith("Region"):
            continue
        d = pd.read_excel(path, sheet, header=None, skiprows=2)
        d = d.iloc[:, [0, 1, 2, 4, 5, 7]]
        d.columns = ["month", "rigs", "oil_per_rig", "oil", "gas_per_rig", "gas"]
        d["month"] = pd.to_datetime(d["month"], errors="coerce")
        d = d.dropna(subset=["month"]).set_index("month").astype(float)
        out[sheet.replace(" Region", "")] = d
    return out


def load_hist(name):
    d = pd.read_excel(os.path.join(DATA, name), "Data 1", header=None, skiprows=3)
    d.columns = ["month", "v"]
    d["month"] = pd.to_datetime(d["month"]).dt.to_period("M").dt.to_timestamp()
    return d.set_index("month")["v"].astype(float)


# ---------------------------------------------------------------- stats
def nw_ols(x, y, lags):
    """OLS y = a + b x with Newey-West standard error on b."""
    X = np.column_stack([np.ones(len(x)), x])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ beta
    n = len(y)
    XtX_inv = np.linalg.inv(X.T @ X)
    S = (X * e[:, None]).T @ (X * e[:, None])
    for L in range(1, lags + 1):
        w = 1 - L / (lags + 1)
        G = (X[L:] * e[L:, None]).T @ (X[:-L] * e[:-L, None])
        S += w * (G + G.T)
    V = XtX_inv @ S @ XtX_inv
    se = np.sqrt(V[1, 1])
    r2 = 1 - (e @ e) / ((y - y.mean()) @ (y - y.mean()))
    return beta[1], beta[1] / se, r2, n


def windows(rigs, prod, h, start, end, drop_crisis=False):
    """x, y pairs for horizon h whose full window lies in [start, end]."""
    df = pd.DataFrame({"R": rigs, "P": prod}).dropna()
    idx = df.index
    rows = []
    for t in idx:
        t0 = t - pd.DateOffset(months=BACK)
        t1 = t + pd.DateOffset(months=h)
        if t0 < pd.Timestamp(start) or t1 > pd.Timestamp(end):
            continue
        if t0 not in idx or t1 not in idx:
            continue
        if drop_crisis and t1 >= pd.Timestamp(CRISIS[0]) and t0 <= pd.Timestamp(CRISIS[1]):
            continue
        x = df.at[t, "R"] / df.at[t0, "R"] - 1
        y = df.at[t1, "P"] / df.at[t, "P"] - 1
        ypast = df.at[t, "P"] / df.at[t0, "P"] - 1
        rows.append((t, x, y, ypast))
    return pd.DataFrame(rows, columns=["t", "x", "y", "ypast"])


def fit_table(label, rigs, prod, periods):
    print(f"\n### {label}")
    print(f"{'period':<26}{'h':>3}{'n':>5}{'slope':>8}{'t':>7}{'R2':>7}")
    for pname, (s, e, drop) in periods.items():
        for h in HORIZONS:
            w = windows(rigs, prod, h, s, e, drop)
            if len(w) < 12:
                print(f"{pname:<26}{h:>3}{len(w):>5}   too few windows")
                continue
            b, t, r2, n = nw_ols(w.x.values, w.y.values, h + BACK)
            print(f"{pname:<26}{h:>3}{n:>5}{b:>8.2f}{t:>7.1f}{r2:>7.2f}")


def lead_profile(label, rigs, prod, s, e, drop=False):
    """Correlation of 3-month rig change at t with 3-month output change ending t+L."""
    df = pd.DataFrame({"R": rigs, "P": prod}).dropna()
    df = df[(df.index >= s) & (df.index <= e)]
    if drop:
        df.loc[(df.index >= CRISIS[0]) & (df.index <= CRISIS[1])] = np.nan
    rx = df.R.pct_change(3, fill_method=None)
    py = df.P.pct_change(3, fill_method=None)
    cors = {L: rx.corr(py.shift(-L)) for L in range(0, 16)}
    best = max(cors, key=lambda k: cors[k])
    txt = " ".join(f"{L}:{c:.2f}" for L, c in cors.items() if L % 3 == 0)
    print(f"{label:<44} peak lead {best:>2} mo (corr {cors[best]:.2f}) | {txt}")


def momentum_check(label, rigs, prod, s, e, drop=False):
    """Does rig change add to production's own past 3-month change?"""
    print(f"\n### Momentum check: {label}  (R2 of past output change alone -> with rig change added)")
    for h in HORIZONS:
        w = windows(rigs, prod, h, s, e, drop)
        if len(w) < 12:
            continue
        y = w.y.values
        def r2(cols):
            X = np.column_stack([np.ones(len(y))] + cols)
            b, *_ = np.linalg.lstsq(X, y, rcond=None)
            res = y - X @ b
            return 1 - res @ res / ((y - y.mean()) @ (y - y.mean()))
        print(f"h={h:>2}  n={len(w):>3}  past output only R2={r2([w.ypast.values]):.2f}"
              f"  + rigs R2={r2([w.ypast.values, w.x.values]):.2f}")


# ---------------------------------------------------------------- main
dpr = load_dpr()
perm = dpr["Permian"]
rig_end = perm["rigs"].last_valid_index()
print("DPR file: months", perm.index.min().date(), "to", perm.index.max().date(),
      "| rigs last month", rig_end.date(), "| production used to", DPR_PROD_END[:7])

periods_dpr = {
    "2012-2018": ("2012-01-01", "2018-12-01", False),
    "2019-2023": ("2019-01-01", DPR_PROD_END, False),
    "2012-2023 all": ("2012-01-01", DPR_PROD_END, False),
    "2012-2023 ex 2020-23": ("2012-01-01", DPR_PROD_END, True),
}

print("\n======== ONE-DAY TEST: PERMIAN (DPR rigs vs DPR oil output) ========")
pr = perm["rigs"]
po = perm["oil"][perm.index <= DPR_PROD_END]
fit_table("Permian oil", pr, po, periods_dpr)
fit_table("Permian gas (check)", pr, perm["gas"][perm.index <= DPR_PROD_END], periods_dpr)
print()
lead_profile("Permian oil 2012-2018", pr, po, "2012-01-01", "2018-12-01")
lead_profile("Permian oil 2019-2023", pr, po, "2019-01-01", DPR_PROD_END)
momentum_check("Permian oil 2012-2018", pr, po, "2012-01-01", "2018-12-01")
momentum_check("Permian oil 2019-2023", pr, po, "2019-01-01", DPR_PROD_END)

print("\nPermian productivity (DPR: new-well oil output per rig, bbl/d; average rigs)")
for yr in [2012, 2015, 2018, 2021, 2023]:
    s = perm[perm.index.year == yr]
    print(f"  {yr}: oil per rig {s.oil_per_rig.mean():7.0f}  rigs {s.rigs.mean():5.0f}  "
          f"oil output {s.oil.mean()/1e6:5.2f} Mb/d")

print("\n======== ALL SEVEN DPR REGIONS ========")
for reg, d in dpr.items():
    prod = d[MAIN[reg]][d.index <= DPR_PROD_END]
    fit_table(f"{reg} ({MAIN[reg]})", d["rigs"], prod, periods_dpr)

print("\n### Pooled, all seven regions (each region's own average removed per period)")
print(f"{'period':<26}{'h':>3}{'n':>5}{'slope':>8}{'R2':>7}  regions with t>2")
for pname, (s, e, drop) in periods_dpr.items():
    for h in HORIZONS:
        parts, sig = [], 0
        for reg, d in dpr.items():
            prod = d[MAIN[reg]][d.index <= DPR_PROD_END]
            w = windows(d["rigs"], prod, h, s, e, drop)
            if len(w) < 12:
                continue
            b, t, r2, n = nw_ols(w.x.values, w.y.values, h + BACK)
            sig += int(t > 2)
            w["x"] -= w.x.mean()
            w["y"] -= w.y.mean()
            parts.append(w)
        if not parts:
            print(f"{pname:<26}{h:>3}  too few windows")
            continue
        p = pd.concat(parts)
        b = (p.x @ p.y) / (p.x @ p.x)
        r2 = 1 - ((p.y - b * p.x) ** 2).sum() / (p.y ** 2).sum()
        print(f"{pname:<26}{h:>3}{len(p):>5}{b:>8.2f}{r2:>7.2f}  {sig}/{len(parts)}")

print("\n### Lead profiles, each region")
for reg, d in dpr.items():
    prod = d[MAIN[reg]][d.index <= DPR_PROD_END]
    lead_profile(f"{reg} 2012-2018", d["rigs"], prod, "2012-01-01", "2018-12-01")
    lead_profile(f"{reg} 2019-2023", d["rigs"], prod, "2019-01-01", DPR_PROD_END)

print("\n======== NATIONAL EXTENSION TO 2026 (EIA-published Baker Hughes rigs) ========")
oil_rigs = load_hist("E_ERTRRO_XR0_NUS_Cm.xls")
gas_rigs = load_hist("E_ERTRRG_XR0_NUS_Cm.xls")
crude = load_hist("MCRFPUS2m.xls")
gas = load_hist("N9070US2m.xls")
gas = gas / gas.index.days_in_month  # MMcf per day
end_nat = min(crude.last_valid_index(), oil_rigs.last_valid_index())
print("US oil rigs to", oil_rigs.last_valid_index().date(), "| US crude to",
      crude.last_valid_index().date(), "| US dry gas to", gas.last_valid_index().date())

# sanity: DPR seven-region oil vs national crude, yearly change
dpr_oil = sum(d["oil"] for d in dpr.values())
for yr in [2014, 2016, 2019, 2021, 2023]:
    print(f"  {yr} avg: DPR 7-region oil {dpr_oil[dpr_oil.index.year==yr].mean()/1e3:6.0f} kb/d"
          f" | US crude {crude[crude.index.year==yr].mean():6.0f} kb/d")

periods_nat = {
    "2012-2018": ("2012-01-01", "2018-12-01", False),
    "2019-2026 all": ("2019-01-01", str(end_nat.date()), False),
    "2019-2026 ex 2020-23": ("2019-01-01", str(end_nat.date()), True),
    "2012-2026 ex 2020-23": ("2012-01-01", str(end_nat.date()), True),
}
fit_table("US oil rigs -> US crude output", oil_rigs, crude, periods_nat)
fit_table("US gas rigs -> US dry gas output", gas_rigs, gas, periods_nat)
print()
lead_profile("US crude 2012-2018", oil_rigs, crude, "2012-01-01", "2018-12-01")
lead_profile("US crude 2019-2026 all", oil_rigs, crude, "2019-01-01", str(end_nat.date()))
lead_profile("US crude 2019-2026 ex 2020-23", oil_rigs, crude, "2019-01-01",
             str(end_nat.date()), drop=True)
momentum_check("US crude 2012-2018", oil_rigs, crude, "2012-01-01", "2018-12-01")
momentum_check("US crude 2019-2026 all", oil_rigs, crude, "2019-01-01", str(end_nat.date()))
momentum_check("US crude 2019-2026 ex 2020-23", oil_rigs, crude, "2019-01-01",
               str(end_nat.date()), drop=True)

print("\nUS oil rigs and crude output, yearly averages")
for yr in [2014, 2016, 2019, 2020, 2022, 2024, 2025, 2026]:
    print(f"  {yr}: oil rigs {oil_rigs[oil_rigs.index.year==yr].mean():5.0f}"
          f"  crude {crude[crude.index.year==yr].mean():6.0f} kb/d")
